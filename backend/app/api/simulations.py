import asyncio, json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.security import current_user
from ..models import AuditLog, SimulationRun, User
from ..schemas import RunIn, RunOut

router = APIRouter(prefix="/simulations", tags=["simulations"], dependencies=[Depends(current_user)])

@router.get("", response_model=list[RunOut])
def runs(db: Session = Depends(get_db)):
    return db.scalars(select(SimulationRun).order_by(SimulationRun.id.desc()).limit(50)).all()

@router.post("", response_model=RunOut, status_code=201)
def create_run(body: RunIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    last = db.scalar(select(func.max(SimulationRun.version))
                     .where(SimulationRun.session_key == body.session_key))
    run = SimulationRun(**body.model_dump(), version=(last or 0) + 1)
    db.add(run); db.flush()
    db.add(AuditLog(actor_id=user.id, action="CREATE_RUN", target=f"run:{run.id}"))
    db.commit()
    return run

@router.get("/{run_id}/stream")
def stream(run_id: int, speed: float = 1, db: Session = Depends(get_db)):
    if not db.get(SimulationRun, run_id):
        raise HTTPException(404, "Run not found")
    async def events():  # mock data: replace with stored run events
        for step in range(1, 31):
            data = {"step": step, "score": round(50 + 30 * ((step % 7) / 7), 1)}
            yield f"data: {json.dumps(data)}\n\n"
            await asyncio.sleep(1 / max(0.25, min(speed, 8)))
    return StreamingResponse(events(), media_type="text/event-stream")