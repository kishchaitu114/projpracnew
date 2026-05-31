import logging

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.rbac import Role
from app.core.security import hash_password
from app.models.user import User

logger = logging.getLogger(__name__)


def seed_first_admin(db: Session) -> None:
    existing = db.query(User).filter(User.email == settings.FIRST_ADMIN_EMAIL).first()
    if existing:
        return
    admin = User(
        email=settings.FIRST_ADMIN_EMAIL,
        full_name=settings.FIRST_ADMIN_NAME,
        hashed_password=hash_password(settings.FIRST_ADMIN_PASSWORD),
        role=Role.ADMIN.value,
        is_active=True,
    )
    db.add(admin)
    db.commit()
    logger.info("Seeded first admin user", extra={"user_id": admin.id})
