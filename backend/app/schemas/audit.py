from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: int | None
    action: str
    resource_type: str
    resource_id: str | None
    method: str | None
    path: str | None
    status_code: int | None
    ip_address: str | None
    request_id: str | None
    detail: str | None
    created_at: datetime
