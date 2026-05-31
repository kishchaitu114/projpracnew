from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    NURSE = "nurse"


# Capability matrix referenced by routes / UI for HIPAA-aligned least-privilege.
PERMISSIONS: dict[Role, set[str]] = {
    Role.ADMIN: {
        "users:read", "users:write",
        "patients:read", "patients:write",
        "records:read", "records:write",
        "audit:read",
    },
    Role.DOCTOR: {
        "patients:read", "patients:write",
        "records:read", "records:write",
    },
    Role.NURSE: {
        "patients:read",
        "records:read",
    },
}


def has_permission(role: Role, permission: str) -> bool:
    return permission in PERMISSIONS.get(role, set())
