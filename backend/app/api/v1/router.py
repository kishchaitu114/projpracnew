from fastapi import APIRouter

from app.api.v1 import audit, auth, dashboard, patients, records, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(patients.router)
api_router.include_router(records.router)
api_router.include_router(audit.router)
api_router.include_router(dashboard.router)
