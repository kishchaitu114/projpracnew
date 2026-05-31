from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.core.rbac import Role
from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.audit_service import record_event

router = APIRouter(prefix="/users", tags=["users"])

AdminOnly = Depends(require_roles(Role.ADMIN))


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _: User = AdminOnly):
    return db.query(User).order_by(User.id).all()


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = AdminOnly,
):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        role=payload.role.value,
        hashed_password=hash_password(payload.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    record_event(
        db,
        actor_id=current.id,
        action="user_created",
        resource_type="user",
        resource_id=str(user.id),
        request=request,
        status_code=201,
    )
    return user


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current: User = AdminOnly,
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.role is not None:
        user.role = payload.role.value
    if payload.is_active is not None:
        user.is_active = payload.is_active
    db.add(user)
    db.commit()
    db.refresh(user)
    record_event(
        db,
        actor_id=current.id,
        action="user_updated",
        resource_type="user",
        resource_id=str(user.id),
        request=request,
        status_code=200,
    )
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current: User = AdminOnly,
):
    if user_id == current.id:
        raise HTTPException(status_code=400, detail="Cannot delete self")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    record_event(
        db,
        actor_id=current.id,
        action="user_deleted",
        resource_type="user",
        resource_id=str(user_id),
        request=request,
        status_code=204,
    )
