import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AnalysisRequest(BaseModel):

    repository_url: str = Field(
        max_length=300,
        description="Public GitHub repository URL"
    )

    question: str = Field(
        min_length=5,
        max_length=2000
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    @field_validator("repository_url")
    @classmethod
    def validate_repository_url(cls, value: str) -> str:

        match = re.fullmatch(
            r"https://github\.com/([A-Za-z0-9-]+)/"
            r"([A-Za-z0-9_.-]+)/?",
            value
        )

        if not match or match.group(2) in (".", ".."):

            raise ValueError(
                "A valid GitHub repository URL is required"
            )

        owner, repo = match.groups()

        return f"https://github.com/{owner}/{repo}"