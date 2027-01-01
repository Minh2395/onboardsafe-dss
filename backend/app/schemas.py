from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class NoteOut(ORM):
    id: int; author_id: int; decision: str; reason: str; created_at: datetime

class CaseOut(ORM):
    id: int; run_id: int; title: str; score: float; status: str

class CaseDetail(CaseOut):
    evidence: dict; notes: list[NoteOut]

class DecisionIn(BaseModel):
    decision: Literal["STANDARD", "EXTRA_CHECK", "MANUAL_REVIEW"]
    reason: str = Field(min_length=5, max_length=2000)

class RunIn(BaseModel):
    session_key: str; model_version: str; params: dict = {}

class RunOut(ORM, RunIn):
    id: int; version: int; created_at: datetime