import httpx


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(self):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10"
        }

    def get(self, endpoint: str):
        response = httpx.get(
            url=f"{self.BASE_URL}{endpoint}",
            headers=self.headers,
            timeout=15.0
        )

        response.raise_for_status()

        return response.json()