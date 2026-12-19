from dotenv import load_dotenv
from fastapi import FastAPI

from app.api.analysis import router as analysis_router
from app.core.logging_config import configure_logging


load_dotenv(override=True)

configure_logging()


app = FastAPI(
    title="RepoInsight AI",
    description="AI-powered GitHub repository analysis agent",
    version="1.0.0"
)

app.include_router(analysis_router)


@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "UP",
        "service": "repoinsight-ai"
    }