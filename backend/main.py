"""Trading Vision FastAPI application entry point."""

from fastapi import FastAPI

app = FastAPI(
    title="Trading Vision Backend",
    version="0.1.0",
)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Return liveness status for the backend service."""
    return {"status": "ok", "service": "trading-vision-backend"}
