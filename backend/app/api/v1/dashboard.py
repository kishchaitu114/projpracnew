from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.audit import AuditLog
from app.models.patient import Patient
from app.models.record import HealthcareRecord
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def stats(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    return {
        "patients": db.query(Patient).count(),
        "records": db.query(HealthcareRecord).count(),
        "users": db.query(User).count(),
        "recent_logins": db.query(AuditLog)
        .filter(AuditLog.action == "login_success")
        .order_by(AuditLog.id.desc())
        .limit(5)
        .count(),
        "current_user_role": current.role,
    }
