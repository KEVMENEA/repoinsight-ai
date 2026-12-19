# RepoInsight AI

RepoInsight AI is an AI-powered GitHub repository
analysis agent built with Python, FastAPI, and
the OpenAI API.

The application dynamically selects and executes
tools to retrieve repository information and
generate structured software engineering reports.

## Features

- LLM integration using OpenAI Responses API
- Dynamic function calling
- Multi-step AI agent workflow
- GitHub REST API integration
- Repository metadata retrieval
- README analysis
- Directory exploration
- Source code and configuration file reading
- Structured analysis reports
- Execution limits and graceful finalization
- API error handling and application logging
- Automated tests with mocked external dependencies

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.13 | Programming language |
| FastAPI | REST API framework |
| OpenAI SDK | LLM integration |
| HTTPX | External API communication |
| Pydantic | Data and output validation |
| Pytest | Automated testing |
| Uvicorn | ASGI server |

## Architecture

```mermaid
flowchart TD
    A[Client] --> B[FastAPI]
    B --> C[Agent Orchestrator]
    C --> D[OpenAI LLM]
    D --> E{Tool requested?}
    E -->|Yes| F[Tool Executor]
    F --> G[GitHub Tools]
    G --> H[GitHub REST API]
    H --> C
    E -->|No| I[Pydantic Validation]
    I --> J[JSON Report]
```

## Agent Workflow

1. Receive a repository URL and analysis question.
2. Validate the request.
3. Verify repository availability.
4. Send the question and available tools to the LLM.
5. Execute the tool requested by the model.
6. Store the tool result in the agent state.
7. Repeat until the model produces an answer
   or execution limits are reached.
8. Validate and return the structured report.

## Available Tools

| Tool | Responsibility |
|------|----------------|
| get_repository_info | Retrieve repository metadata |
| get_readme | Retrieve project documentation |
| list_repository_files | Explore repository directories |
| read_file | Retrieve specific file contents |

## Project Structure

```text
repoinsight-ai/
├── app/
│   ├── agent/
│   │   ├── orchestrator.py
│   │   ├── prompts.py
│   │   ├── state.py
│   │   └── tool_executor.py
│   ├── api/
│   │   └── analysis.py
│   ├── clients/
│   │   └── github_client.py
│   ├── core/
│   │   └── logging_config.py
│   ├── schemas/
│   │   ├── request.py
│   │   └── response.py
│   ├── tools/
│   │   ├── github_tools.py
│   │   └── tool_definitions.py
│   └── main.py
├── tests/
│   ├── test_api.py
│   └── test_agent.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Copy .env.example to .env and configure:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.1-terra
```

An active OpenAI API account with available credits
and access to the configured model is required.

Never commit the .env file.

### 4. Start the application

```bash
uvicorn app.main:app --reload
```

Swagger documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Service health check |
| POST | /api/v1/analysis | Analyze a GitHub repository |

## Example Request

```json
{
  "repository_url": "https://github.com/spring-projects/spring-petclinic",
  "question": "Analyze the main technologies."
}
```

## Example Response

The following response is illustrative.

```json
{
  "status": "COMPLETED",
  "repository": "spring-projects/spring-petclinic",
  "report": {
    "summary": "A sample Spring Boot application.",
    "technologies": ["Java", "Spring Boot"],
    "strengths": [],
    "findings": [],
    "limitations": [
      "Runtime behavior was not tested."
    ]
  },
  "message": "A sample Spring Boot application.",
  "iterations": 2,
  "tool_calls": 1,
  "tools_used": [
    "get_repository_info"
  ]
}
```

## Reliability

- Maximum eight LLM iterations per analysis
- Maximum seven agent tool calls
- External API request timeouts
- Strict structured output validation
- Explicit registry of permitted tools
- Partial reports when execution limits are reached
- Error handling for external services

## Testing

```bash
python -m pytest -v
```

Automated tests use mocked external services,
avoiding live API calls and associated costs.

## Limitations

- Supports public GitHub repositories.
- Performs bounded, read-only repository analysis.
- Does not execute repository source code.
- Does not perform complete security audits.
- AI-generated findings require human verification.
- Intended for local demonstration, not public
  production deployment.

## Future Improvements

- Asynchronous analysis
- Analysis history and persistence
- Token usage and cost tracking
- Repository language detection improvements
- Agent evaluation framework
- Authentication and request-rate protection

## Author

Menea — Computer Science Student

Built as a practical AI engineering portfolio project.
