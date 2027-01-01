from datetime import datetime
from sqlalchemy import JSON, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column as col, relationship
from .core.db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = col(primary_key=True)
    email: Mapped[str] = col(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str]  # admin | analyst

class SimulationRun(Base):
    __tablename__ = "simulation_runs"
    __table_args__ = (UniqueConstraint("session_key", "version"),)
    id: Mapped[int] = col(primary_key=True)
    session_key: Mapped[str] = col(index=True)
    version: Mapped[int]
    model_version: Mapped[str]
    params: Mapped[dict] = col(JSON, default=dict)
    created_at: Mapped[datetime] = col(server_default=func.now())

class RiskCase(Base):
    __tablename__ = "risk_cases"
    id: Mapped[int] = col(primary_key=True)
    run_id: Mapped[int] = col(ForeignKey("simulation_runs.id"), index=True)
    title: Mapped[str]
    score: Mapped[float] = col(index=True)
    status: Mapped[str] = col(default="OPEN")  # OPEN, PENDING_APPROVAL, APPROVED
    evidence: Mapped[dict] = col(JSON, default=dict)
    notes: Mapped[list["DecisionNote"]] = relationship(order_by="DecisionNote.id")

class DecisionNote(Base):
    __tablename__ = "decision_notes"
    id: Mapped[int] = col(primary_key=True)
    case_id: Mapped[int] = col(ForeignKey("risk_cases.id"), index=True)
    author_id: Mapped[int] = col(ForeignKey("users.id"))
    decision: Mapped[str]
    reason: Mapped[str]
    created_at: Mapped[datetime] = col(server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = col(primary_key=True)
    actor_id: Mapped[int] = col(ForeignKey("users.id"))
    action: Mapped[str]
    target: Mapped[str]
    created_at: Mapped[datetime] = col(server_default=func.now())