from dataclasses import dataclass, field


@dataclass
class AgentState:

    messages: list = field(default_factory=list)

    tools_used: list[str] = field(default_factory=list)

    iterations: int = 0

    tool_calls: int = 0

    final_answer: str = ""