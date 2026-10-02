from typing import Optional

from pydantic import BaseModel, Field


class PatientAssessmentUpdate(BaseModel):
    symptoms: list[str] = Field(default_factory=list)
    severity: Optional[int] = Field(default=None, ge=1, le=10)
    location: Optional[str] = None
    duration: Optional[str] = None
    patient_reported_cause: Optional[str] = None
    validation: bool = False