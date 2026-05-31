from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

RecordType = Literal[
    "consultation",
    "diagnosis",
    "prescription",
    "lab_result",
    "imaging",
    "procedure",
    "discharge_summary",
    "note",
]


class RecordBase(BaseModel):
    patient_id: int
    record_type: RecordType
    title: str = Field(min_length=1, max_length=255)
    diagnosis: str | None = Field(default=None, max_length=2048)
    notes: str | None = Field(default=None, max_length=4096)
    medications: str | None = Field(default=None, max_length=2048)
    attachments_uri: str | None = Field(default=None, max_length=1024)


class RecordCreate(RecordBase):
    pass


class RecordUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    diagnosis: str | None = Field(default=None, max_length=2048)
    notes: str | None = Field(default=None, max_length=4096)
    medications: str | None = Field(default=None, max_length=2048)


class RecordOut(RecordBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by_id: int
    created_at: datetime
    updated_at: datetime
