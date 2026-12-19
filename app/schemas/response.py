from typing import Literal

from pydantic import BaseModel, ConfigDict


class Finding(BaseModel):

    model_config = ConfigDict(extra="forbid")

    severity: Literal["LOW", "MEDIUM", "HIGH"]

    title: str

    evidence: list[str]

    recommendation: str


class AnalysisReport(BaseModel):

    model_config = ConfigDict(extra="forbid")

    summary: str

    technologies: list[str]

    strengths: list[str]

    findings: list[Finding]

    limitations: list[str]


class AnalysisResponse(BaseModel):

    status: Literal["COMPLETED", "INCOMPLETE"]

    repository: str

    report: AnalysisReport | None

    message: str

    iterations: int

    tool_calls: int

    tools_used: list[str]