from app.tools.github_tools import GitHubTools


class ToolExecutor:

    def __init__(self, github_tools: GitHubTools):

        self.registry = {
            "get_repository_info": github_tools.get_repository_info,
            "get_readme": github_tools.get_readme,
            "list_repository_files": github_tools.list_repository_files,
            "read_file": github_tools.read_file
        }

    def execute(self, name: str, arguments: dict):

        if name not in self.registry:
            raise ValueError(f"Unknown tool: {name}")

        tool = self.registry[name]

        return tool(**arguments)