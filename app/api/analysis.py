import logging

import httpx
import openai

from fastapi import APIRouter, HTTPException

from app.agent.orchestrator import AgentOrchestrator
from app.schemas.request import AnalysisRequest
from app.schemas.response import AnalysisResponse
from app.tools.github_tools import GitHubTools


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1",
    tags=["Repository Analysis"]
)


@router.post(
    "/analysis",
    response_model=AnalysisResponse
)
def analyze_repository(request: AnalysisRequest):

    owner, repo = request.repository_url.split("/")[-2:]

    logger.info(
        "Starting repository analysis: %s/%s",
        owner,
        repo
    )

    try:

        # 1. Verify repository availability

        github_tools = GitHubTools(
            owner=owner,
            repo=repo
        )

        github_tools.get_repository_info()

        # 2. Initialize agent

        agent = AgentOrchestrator(
            owner=owner,
            repo=repo
        )

        # 3. Execute analysis

        result = agent.run(
            question=request.question
        )

        logger.info(
            "Analysis finished: status=%s, iterations=%s",
            result["status"],
            result["iterations"]
        )

        # 4. Return structured response

        return AnalysisResponse(
            status=result["status"],
            repository=f"{owner}/{repo}",
            report=result["report"],
            message=result["answer"],
            iterations=result["iterations"],
            tool_calls=result["tool_calls"],
            tools_used=result["tools_used"]
        )

    # GitHub HTTP errors

    except httpx.HTTPStatusError as exc:

        status = exc.response.status_code

        logger.warning("GitHub API status: %s", status)

        if status == 404:

            raise HTTPException(
                status_code=404,
                detail={
                    "code": "REPOSITORY_NOT_FOUND",
                    "message": (
                        "The public GitHub repository "
                        "was not found or is inaccessible."
                    )
                }
            ) from exc

        if status in (403, 429):

            raise HTTPException(
                status_code=503,
                detail={
                    "code": "GITHUB_UNAVAILABLE",
                    "message": (
                        "GitHub access is temporarily "
                        "restricted or unavailable."
                    )
                }
            ) from exc

        raise HTTPException(
            status_code=502,
            detail={
                "code": "UPSTREAM_ERROR",
                "message": "GitHub API request failed."
            }
        ) from exc

    # External API timeout

    except (httpx.TimeoutException, openai.APITimeoutError) as exc:

        logger.warning("External API timeout")

        raise HTTPException(
            status_code=504,
            detail={
                "code": "UPSTREAM_TIMEOUT",
                "message": "An external API request timed out."
            }
        ) from exc

    # OpenAI rate limit or insufficient credits

    except openai.RateLimitError as exc:

        logger.warning("LLM rate limit or quota issue")

        raise HTTPException(
            status_code=503,
            detail={
                "code": "LLM_RATE_LIMIT",
                "message": (
                    "The AI service has reached its "
                    "rate limit or available quota."
                )
            }
        ) from exc

    # OpenAI authentication error

    except openai.AuthenticationError as exc:

        logger.error("LLM authentication failed")

        raise HTTPException(
            status_code=503,
            detail={
                "code": "LLM_CONFIGURATION_ERROR",
                "message": (
                    "The AI service configuration is unavailable."
                )
            }
        ) from exc

    # Other external API errors

    except (openai.APIError, httpx.RequestError) as exc:

        logger.error(
            "External API failure: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=502,
            detail={
                "code": "UPSTREAM_ERROR",
                "message": "An external service request failed."
            }
        ) from exc