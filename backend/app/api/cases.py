from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user, require_roles
from ..models import AuditLog, DecisionNote, RiskCase, User
from ..schemas import CaseDetail, CaseOut, DecisionIn

router = APIRouter(prefix="/cases", tags=["cases"], dependencies=[Depends(current_user)])

def find(db: Session, case_id: int, lock=False) -> RiskCase:
    case = db.get(RiskCase, case_id, with_for_update=lock)
    if not case:
        raise HTTPException(404, "Case not found")
    return case

@router.get("", response_model=list[CaseOut])
def list_cases(status: str | None = None, limit: int = 50, db: Session = Depends(get_db)):
    q = select(RiskCase).order_by(RiskCase.score.desc()).limit(min(limit, 200))
    return db.scalars(q.where(RiskCase.status == status) if status else q).all()

@router.get("/{case_id}", response_model=CaseDetail)
def detail(case_id: int, db: Session = Depends(get_db)):
    return find(db, case_id)

@router.post("/{case_id}/decisions", response_model=CaseDetail)
def decide(case_id: int, body: DecisionIn, db: Session = Depends(get_db),
           user: User = Depends(require_roles("analyst", "admin"))):
    case = find(db, case_id, lock=True)
    if case.status != "OPEN":
        raise HTTPException(409, "Case already decided")
    case.notes.append(DecisionNote(author_id=user.id, **body.model_dump()))
    case.status = "PENDING_APPROVAL"
    db.add(AuditLog(actor_id=user.id, action=body.decision, target=f"case:{case.id}"))
    db.commit()
    return case

@router.post("/{case_id}/approve", response_model=CaseOut)
def approve(case_id: int, db: Session = Depends(get_db),
            user: User = Depends(require_roles("admin"))):
    case = find(db, case_id, lock=True)
    if case.status != "PENDING_APPROVAL":
        raise HTTPException(409, "Case is not pending approval")
    if case.notes[-1].author_id == user.id:
        raise HTTPException(403, "Cannot approve your own decision")
    case.status = "APPROVED"
    db.add(AuditLog(actor_id=user.id, action="APPROVE", target=f"case:{case.id}"))
    db.commit()
    return case