import base64
import re

from urllib.parse import quote

from app.clients.github_client import GitHubClient


class GitHubTools:
    # limit the file size
    MAX_FILE_CHARS = 12000

    def __init__(self, owner: str, repo: str):

        for value in (owner, repo):
            if (
                not re.fullmatch(r"[A-Za-z0-9_.-]+", value)
                or value in (".", "..")
            ):
                raise ValueError("Invalid repository identifier")

        self.client = GitHubClient()
        self.repository = f"/repos/{owner}/{repo}"

    def get_repository_info(self) -> dict:

        data = self.client.get(self.repository)

        return {
            "name": data["full_name"],
            "description": data["description"],
            "language": data["language"],
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "default_branch": data["default_branch"]
        }

    def get_readme(self) -> str:

        data = self.client.get(
            f"{self.repository}/readme"
        )

        return self._decode_content(data)

    def list_repository_files(
        self, path: str = ""
    ) -> list:

        data = self.client.get(
            self._content_endpoint(path)
        )

        if not isinstance(data, list):
            raise ValueError("Path is not a directory")

        return [
            {
                "name": item["name"],
                "path": item["path"],
                "type": item["type"]
            }
            for item in data[:100]
        ]

    def read_file(self, path: str) -> str:

        data = self.client.get(
            self._content_endpoint(path)
        )

        return self._decode_content(data)

    def _content_endpoint(self, path: str) -> str:

        if ".." in path.split("/") or "\\" in path:
            raise ValueError("Invalid file path")

        return (
            f"{self.repository}/contents/"
            f"{quote(path, safe='/')}"
        )

    def _decode_content(self, data: dict) -> str:

        if (
            not isinstance(data, dict)
            or data.get("encoding") != "base64"
            or "content" not in data
        ):
            raise ValueError("Unsupported file content")

        content = base64.b64decode(data["content"])

        text = content.decode(
            "utf-8",
            errors="replace"
        )

        return text[:self.MAX_FILE_CHARS]