from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.core.rbac import Role
from app.models.patient import Patient
from app.models.record import HealthcareRecord
from app.models.user import User
from app.schemas.record import RecordCreate, RecordOut, RecordUpdate
from app.services.audit_service import record_event

router = APIRouter(prefix="/records", tags=["records"])

ReadAny = Depends(require_roles(Role.ADMIN, Role.DOCTOR, Role.NURSE))
WriteAccess = Depends(require_roles(Role.ADMIN, Role.DOCTOR))


@router.get("", response_model=list[RecordOut])
def list_records(
    patient_id: int | None = Query(default=None),
    record_type: str | None = Query(default=None, max_length=64),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = ReadAny,
):
    query = db.query(HealthcareRecord)
    if patient_id is not None:
        query = query.filter(HealthcareRecord.patient_id == patient_id)
    if record_type:
        query = query.filter(HealthcareRecord.record_type == record_type)
    return query.order_by(HealthcareRecord.id.desc()).limit(limit).offset(offset).all()


@router.get("/{record_id}", response_model=RecordOut)
def get_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current: User = ReadAny,
):
    record = db.get(HealthcareRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    record_event(
        db,
        actor_id=current.id,
        action="record_viewed",
        resource_type="record",
        resource_id=str(record.id),
        request=request,
        status_code=200,
    )
    return record


@router.post("", response_model=RecordOut, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: RecordCreate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = WriteAccess,
):
    if not db.get(Patient, payload.patient_id):
        raise HTTPException(status_code=404, detail="Patient not found")
    record = HealthcareRecord(**payload.model_dump(), created_by_id=current.id)
    db.add(record)
    db.commit()
    db.refresh(record)
    record_event(
        db,
        actor_id=current.id,
        action="record_created",
        resource_type="record",
        resource_id=str(record.id),
        request=request,
        status_code=201,
    )
    return record


@router.patch("/{record_id}", response_model=RecordOut)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = WriteAccess,
):
    record = db.get(HealthcareRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.add(record)
    db.commit()
    db.refresh(record)
    record_event(
        db,
        actor_id=current.id,
        action="record_updated",
        resource_type="record",
        resource_id=str(record.id),
        request=request,
        status_code=200,
    )
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current: User = WriteAccess,
):
    record = db.get(HealthcareRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
    record_event(
        db,
        actor_id=current.id,
        action="record_deleted",
        resource_type="record",
        resource_id=str(record_id),
        request=request,
        status_code=204,
    )
