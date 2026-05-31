from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.encryption import EncryptedString
from app.db.session import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    medical_record_number: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )
    first_name: Mapped[str] = mapped_column(EncryptedString(512), nullable=False)
    last_name: Mapped[str] = mapped_column(EncryptedString(512), nullable=False)
    date_of_birth: Mapped[str] = mapped_column(EncryptedString(512), nullable=False)
    gender: Mapped[str] = mapped_column(String(16), nullable=False)
    ssn: Mapped[str | None] = mapped_column(EncryptedString(512), nullable=True)
    phone: Mapped[str | None] = mapped_column(EncryptedString(512), nullable=True)
    email: Mapped[str | None] = mapped_column(EncryptedString(512), nullable=True)
    address: Mapped[str | None] = mapped_column(EncryptedString(1024), nullable=True)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    records = relationship(
        "HealthcareRecord", back_populates="patient", cascade="all, delete-orphan"
    )
