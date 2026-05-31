from starlette.requests import Request
from starlette.responses import Response
from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def _client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


def record_event(
    db: Session,
    *,
    actor_id: int | None,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    request: Request | None = None,
    status_code: int | None = None,
    detail: str | None = None,
) -> None:
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        method=request.method if request else None,
        path=request.url.path if request else None,
        status_code=status_code,
        ip_address=_client_ip(request) if request else None,
        user_agent=(request.headers.get("user-agent") if request else None),
        request_id=getattr(request.state, "request_id", None) if request else None,
        detail=detail,
    )
    db.add(entry)
    db.commit()


def record_request_audit(db: Session, request: Request, response: Response) -> None:
    actor_id = getattr(request.state, "user_id", None)
    record_event(
        db,
        actor_id=actor_id,
        action=request.method.lower(),
        resource_type=_resource_from_path(request.url.path),
        request=request,
        status_code=response.status_code,
    )


def _resource_from_path(path: str) -> str:
    parts = [p for p in path.split("/") if p]
    if len(parts) >= 3 and parts[0] == "api":
        return parts[2]
    return parts[-1] if parts else "root"
