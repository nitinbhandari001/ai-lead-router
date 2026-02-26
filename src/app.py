"""FastAPI application factory."""
from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.config import get_settings, configure_logging
from src.exceptions import LeadRouterError
from src.services import ServiceContainer


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.container = ServiceContainer(settings)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="AI Lead Router",
        version="0.1.0",
        description="AI-powered lead scoring and routing pipeline",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(LeadRouterError)
    async def lead_router_error_handler(request: Request, exc: LeadRouterError):
        return JSONResponse(status_code=400, content={"detail": str(exc), "type": type(exc).__name__})

    from src.routes.health import router as health_router
    from src.routes.leads import router as leads_router
    app.include_router(health_router)
    app.include_router(leads_router)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run("src.app:app", host=settings.app_host, port=settings.app_port, reload=True)
