GITHUB_TOOLS = [
    {
        "type": "function",
        "name": "get_repository_info",
        "description": (
            "Get repository metadata, including "
            "language, description, stars and forks."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "get_readme",
        "description": (
            "Read the repository README to understand "
            "the project purpose and documentation."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "list_repository_files",
        "description": (
            "List files and directories at a repository path."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": (
                        "Directory path. Use an empty string "
                        "for the repository root."
                    )
                }
            },
            "required": ["path"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "read_file",
        "description": (
            "Read a specific source or configuration file "
            "from the repository."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Repository-relative file path"
                }
            },
            "required": ["path"],
            "additionalProperties": False
        },
        "strict": True
    }
]