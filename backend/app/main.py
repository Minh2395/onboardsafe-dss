from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from .api import auth, cases, simulations, fairness
from .core.config import settings
from .core.db import Base, SessionLocal, engine
from .core.security import hash_password
from .models import RiskCase, SimulationRun, User

def seed():
    with SessionLocal() as db:
        if not settings.seed_password or db.scalar(select(User.id).limit(1)):
            return
        for role in ("admin", "analyst"):
            db.add(User(email=f"{role}@example.com", role=role,
                        password_hash=hash_password(settings.seed_password)))
        run = SimulationRun(session_key="DEMO", version=1, model_version="mock-1")
        db.add(run); db.flush()
        for i, score in enumerate((91, 74, 48), 1):
            db.add(RiskCase(run_id=run.id, title=f"Sample alert {i}", score=score,
                            evidence={"signal": "mock", "value": score}))
        db.commit()

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)  # switch to Alembic before production
    seed()
    yield

app = FastAPI(title="DSS API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                   allow_methods=["*"], allow_headers=["*"])
for r in (auth.router, cases.router, simulations.router, fairness.router):
    app.include_router(r, prefix="/api/v1")