from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

import logging
logger = logging.getLogger(__name__)
from app.database import Base, engine, get_db, SessionLocal
from app.routes.address import router as address_router
import app.core.middleware as middleware
from app.schemas import HealthResponse
import asyncio
from app.core.config import settings
from app.models import Address


def create_error_response(detail: str, code: str) -> dict:
    return {"detail": detail, "code": code}


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        code_map = {
            400: "bad_request",
            404: "not_found",
            409: "conflict",
            422: "validation_error",
        }
        code = code_map.get(exc.status_code, "http_error")
        logger.warning("HTTP error %s: %s", exc.status_code, exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content=create_error_response(exc.detail, code),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning("Request validation failed: %s", exc.errors())
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=create_error_response("Validation error", "validation_error"),
        )

    @app.exception_handler(Exception)
    async def internal_exception_handler(request: Request, exc: Exception):
        logger.error("Unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=create_error_response("Internal server error", "internal_server_error"),
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema verified on startup")

        # In non-production environments, seed demo data if the table is empty.
        # Run seeding in a background executor so the lifespan startup doesn't
        # block the event loop and so reloads won't produce CancelledError.
        if settings.environment != "production":
            def _seed():
                db = SessionLocal()
                try:
                    count = db.query(Address).count()
                    if count == 0:
                        logger.info("Seeding demo addresses into the database")
                        demo = [
                            Address(
                                street="1600 Amphitheatre Parkway",
                                city="Mountain View",
                                state="CA",
                                country="USA",
                                latitude=37.4221,
                                longitude=-122.0841,
                            ),
                            Address(
                                street="1 Infinite Loop",
                                city="Cupertino",
                                state="CA",
                                country="USA",
                                latitude=37.3318,
                                longitude=-122.0312,
                            ),
                        ]
                        db.add_all(demo)
                        db.commit()
                except Exception:
                    logger.exception("Failed during DB seeding")
                finally:
                    db.close()

            try:
                loop = asyncio.get_running_loop()
                loop.run_in_executor(None, _seed)
            except RuntimeError:
                # No running loop (unlikely during startup) — run synchronously as fallback
                _seed()

        yield

    except asyncio.CancelledError:
        # Uvicorn reload/stop can cancel the lifespan wait — handle gracefully
        logger.info("Lifespan startup was cancelled; exiting cleanly")
        return
    except Exception:
        logger.exception("Unexpected error during application lifespan startup")
        raise
    finally:
        # Place for any shutdown/cleanup logic in future
        pass


def create_app() -> FastAPI:
    app = FastAPI(
        title="Address Book API",
        version="1.0.0",
        description="FastAPI Address Book Application",
        lifespan=lifespan,
        swagger_ui_parameters={
            "defaultModelsExpandDepth": -1,
            "defaultModelExpandDepth": -1,
        },
    )

    register_exception_handlers(app)
    app.middleware("http")(middleware.request_id_middleware_factory())
    app.include_router(address_router, prefix="/api/v1")

    @app.get("/", response_model=dict)
    def root() -> dict:
        logger.info("Root endpoint called")
        return {"message": "Address Book API is running"}

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health_check(db: Session = Depends(get_db)) -> HealthResponse:
        logger.info("Health check requested")
        try:
            db.execute(text("SELECT 1"))
            return HealthResponse(status="ok", db="connected")
        except SQLAlchemyError as exc:
            logger.error("Health check failed", exc_info=exc)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database is not available",
            )

    return app


app = create_app()