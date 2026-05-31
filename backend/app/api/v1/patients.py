from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.core.rbac import Role
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientOut, PatientUpdate
from app.services.audit_service import record_event

router = APIRouter(prefix="/patients", tags=["patients"])

ReadAny = Depends(require_roles(Role.ADMIN, Role.DOCTOR, Role.NURSE))
WriteAccess = Depends(require_roles(Role.ADMIN, Role.DOCTOR))


@router.get("", response_model=list[PatientOut])
def list_patients(
    q: str | None = Query(default=None, max_length=64),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    _: User = ReadAny,
):
    query = db.query(Patient)
    if q:
        query = query.filter(Patient.medical_record_number.ilike(f"%{q}%"))
    return query.order_by(Patient.id.desc()).limit(limit).offset(offset).all()


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current: User = ReadAny,
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    record_event(
        db,
        actor_id=current.id,
        action="patient_viewed",
        resource_type="patient",
        resource_id=str(patient.id),
        request=request,
        status_code=200,
    )
    return patient


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = WriteAccess,
):
    if db.query(Patient).filter(
        Patient.medical_record_number == payload.medical_record_number
    ).first():
        raise HTTPException(status_code=409, detail="MRN already exists")
    patient = Patient(**payload.model_dump(), created_by_id=current.id)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    record_event(
        db,
        actor_id=current.id,
        action="patient_created",
        resource_type="patient",
        resource_id=str(patient.id),
        request=request,
        status_code=201,
    )
    return patient


@router.patch("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = WriteAccess,
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    record_event(
        db,
        actor_id=current.id,
        action="patient_updated",
        resource_type="patient",
        resource_id=str(patient.id),
        request=request,
        status_code=200,
    )
    return patient


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current: User = Depends(require_roles(Role.ADMIN)),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    db.delete(patient)
    db.commit()
    record_event(
        db,
        actor_id=current.id,
        action="patient_deleted",
        resource_type="patient",
        resource_id=str(patient_id),
        request=request,
        status_code=204,
    )
