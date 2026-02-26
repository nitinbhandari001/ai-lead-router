"""Health check endpoint."""
from fastapi import APIRouter, Request
from src.models import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(request: Request):
    svc = request.app.state.container
    return HealthResponse(
        status="ok",
        version="0.1.0",
        leads_processed=await svc.store.count(),
    )
