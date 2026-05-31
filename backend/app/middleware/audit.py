import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.db.session import SessionLocal
from app.services.audit_service import record_request_audit

logger = logging.getLogger(__name__)

MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
EXEMPT_PATHS = {"/health", "/metrics"}


class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        if (
            request.method in MUTATING_METHODS
            and not any(request.url.path.startswith(p) for p in EXEMPT_PATHS)
        ):
            try:
                db = SessionLocal()
                try:
                    record_request_audit(db, request, response)
                finally:
                    db.close()
            except Exception:  # noqa: BLE001 — audit must never break request flow
                logger.exception("Failed to write audit log")
        return response
