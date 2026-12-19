import os
import json
import logging

import httpx

from openai import OpenAI
from pydantic import ValidationError

from app.agent.state import AgentState
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tool_executor import ToolExecutor
from app.tools.github_tools import GitHubTools
from app.tools.tool_definitions import GITHUB_TOOLS
from app.schemas.response import AnalysisReport


logger = logging.getLogger(__name__)


class AgentOrchestrator:

    # Limit LLM requests
    MAX_ITERATIONS = 8

    # Limit tool executions
    MAX_TOOL_CALLS = 7

    def __init__(self, owner: str, repo: str):

        self.model = os.environ["OPENAI_MODEL"]

        self.client = OpenAI(
            timeout=30.0,
            max_retries=0
        )

        github_tools = GitHubTools(
            owner=owner,
            repo=repo
        )

        self.executor = ToolExecutor(github_tools)

    def run(self, question: str) -> dict:

        # ==========================================
        # 1. INITIALIZE AGENT STATE
        # ==========================================

        state = AgentState()

        state.messages.append({
            "role": "user",
            "content": question
        })

        logger.info("Starting agent execution")

        # ==========================================
        # 2. START AGENT LOOP
        # ==========================================

        while state.iterations < self.MAX_ITERATIONS:

            state.iterations += 1

            logger.info(
                "Agent iteration: %s",
                state.iterations
            )

            # Reserve final iteration for report

            force_final = (
                state.iterations >= self.MAX_ITERATIONS
                or state.tool_calls >= self.MAX_TOOL_CALLS
            )

            instructions = SYSTEM_PROMPT

            if force_final:

                instructions += (
                    "\nThe execution budget has been reached. "
                    "Generate the best possible report using "
                    "the evidence already collected. "
                    "Clearly mention missing information and "
                    "analysis limitations."
                )

                logger.warning(
                    "Execution budget reached. "
                    "Generating final report."
                )

            # ======================================
            # 3. REQUEST THE NEXT LLM ACTION
            # ======================================

            response = self.client.responses.create(
                model=self.model,
                instructions=instructions,
                input=state.messages,
                tools=GITHUB_TOOLS,
                tool_choice="none" if force_final else "auto",
                parallel_tool_calls=False,
                max_output_tokens=4000,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "repository_analysis",
                        "schema": AnalysisReport.model_json_schema(),
                        "strict": True
                    }
                }
            )

            # Preserve model response

            state.messages.extend(response.output)

            # Check response status

            if response.status != "completed":

                logger.warning(
                    "Incomplete LLM response: %s",
                    response.status
                )

                return self._build_result(
                    state,
                    "INCOMPLETE",
                    "The model did not complete its response."
                )

            # ======================================
            # 4. DETECT FUNCTION CALLS
            # ======================================

            tool_calls = [
                item
                for item in response.output
                if item.type == "function_call"
            ]

            # ======================================
            # 5. RETURN FINAL ANSWER
            # ======================================

            if not tool_calls:

                state.final_answer = response.output_text

                if not state.final_answer:

                    logger.warning(
                        "The model returned no final answer"
                    )

                    return self._build_result(
                        state,
                        "INCOMPLETE",
                        "No final answer was generated."
                    )

                try:

                    report = AnalysisReport.model_validate_json(
                        state.final_answer
                    )

                except ValidationError:

                    logger.error(
                        "Structured output validation failed"
                    )

                    return self._build_result(
                        state,
                        "INCOMPLETE",
                        "The model returned an invalid analysis report."
                    )

                status = (
                    "INCOMPLETE"
                    if force_final
                    else "COMPLETED"
                )

                logger.info(
                    "Agent finished: status=%s, "
                    "iterations=%s, tool_calls=%s",
                    status,
                    state.iterations,
                    state.tool_calls
                )

                return self._build_result(
                    state,
                    status,
                    report.summary,
                    report
                )

            # ======================================
            # 6. EXECUTE REQUESTED TOOLS
            # ======================================

            for tool_call in tool_calls:

                if state.tool_calls >= self.MAX_TOOL_CALLS:

                    logger.warning(
                        "Maximum tool calls reached"
                    )

                    return self._build_result(
                        state,
                        "INCOMPLETE",
                        "Maximum tool calls reached."
                    )

                state.tool_calls += 1

                tool_name = tool_call.name

                state.tools_used.append(tool_name)

                logger.info(
                    "Selected tool: %s",
                    tool_name
                )

                try:

                    # Parse tool arguments

                    arguments = json.loads(
                        tool_call.arguments
                    )

                    if not isinstance(arguments, dict):

                        raise ValueError(
                            "Tool arguments must be a dictionary"
                        )

                    # Execute requested tool

                    result = self.executor.execute(
                        name=tool_name,
                        arguments=arguments
                    )

                except (
                    ValueError,
                    TypeError,
                    httpx.HTTPError
                ) as exc:

                    logger.warning(
                        "Tool %s failed with %s",
                        tool_name,
                        type(exc).__name__
                    )

                    result = {
                        "error": (
                            "Tool execution failed. "
                            "Check the requested path or repository."
                        )
                    }

                # ==================================
                # 7. UPDATE AGENT STATE
                # ==================================

                state.messages.append({
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": json.dumps(result)
                })

        # ==========================================
        # 8. HANDLE ITERATION LIMIT
        # ==========================================

        logger.warning(
            "Maximum agent iterations reached"
        )

        return self._build_result(
            state,
            "INCOMPLETE",
            "Maximum agent iterations reached."
        )

    # ==============================================
    # 9. BUILD FINAL RESULT
    # ==============================================

    def _build_result(
        self,
        state: AgentState,
        status: str,
        answer: str,
        report: AnalysisReport | None = None
    ) -> dict:

        return {
            "status": status,
            "answer": answer,
            "report": (
                report.model_dump()
                if report is not None
                else None
            ),
            "iterations": state.iterations,
            "tool_calls": state.tool_calls,
            "tools_used": state.tools_used
        }