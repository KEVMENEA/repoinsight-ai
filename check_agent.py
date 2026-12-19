import json

from dotenv import load_dotenv

from app.agent.orchestrator import AgentOrchestrator


load_dotenv(override=True)

agent = AgentOrchestrator(
    owner="spring-projects",
    repo="spring-petclinic"
)

result = agent.run(
    question=(
        "Analyze this repository. Identify its purpose, "
        "programming language, main dependencies, "
        "project structure and potential improvements. "
        "Use repository evidence for your findings."
    )
)

print("\n===== FINAL AGENT RESULT =====")

print(json.dumps(result, indent=2))