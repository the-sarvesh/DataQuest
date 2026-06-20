from fastapi import FastAPI

from app.config import get_settings
from app.database import ping_oracle
from app.routers import pods


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Governed Oracle-backed analytics reasoning engine.",
)

app.include_router(pods.router)


@app.get("/health")
def health() -> dict[str, object]:
    oracle = ping_oracle(settings)
    return {
        "app": settings.app_name,
        "environment": settings.app_env,
        "status": "ok",
        "oracle": oracle,
        "llm": {
            "provider": settings.llm_provider,
            "openai_configured": settings.openai_configured,
            "fast_model": settings.openai_fast_model,
            "strong_model": settings.openai_strong_model,
        },
    }
