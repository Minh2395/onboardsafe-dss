import random
from sqlalchemy import delete, func, select
from .core.db import SessionLocal
from .models import DecisionNote, RiskCase, SimulationRun

def generate(n=2000, seed=42):
    r = random.Random(seed)
    rows = []
    for i in range(1, n + 1):
        age = r.choices([20, 30, 40, 50, 60], [22, 30, 25, 15, 8])[0]
        f = {"source": r.choices(["INTERNET", "TELEAPP"], [95, 5])[0],
             "income": r.randint(1, 9) / 10,
             "name_email_similarity": round(r.random(), 2),
             "current_address_months_count": r.randint(1, 300),
             "velocity_6h": r.randint(800, 12000),
             "device_distinct_emails_8w": r.choices([1, 2], [93, 7])[0],
             "foreign_request": int(r.random() < 0.03),
             "email_is_free": int(r.random() < 0.5),
             "phone_mobile_valid": int(r.random() < 0.88)}
        reasons = {"Short time at address": 16 if f["current_address_months_count"] < 24 else 0,
                   "Low name-email similarity": 14 if f["name_email_similarity"] < 0.3 else 0,
                   "High application velocity (6h)": 12 if f["velocity_6h"] > 8000 else 0,
                   "Several emails on device": 25 if f["device_distinct_emails_8w"] > 1 else 0,
                   "Foreign request": 15 if f["foreign_request"] else 0,
                   "Free email provider": 8 if f["email_is_free"] else 0,
                   "Mobile phone not verified": 18 if not f["phone_mobile_valid"] else 0}
        age = "50 and over" if age >= 50 else "Under 50"
        score = max(1, min(99, 12 + sum(reasons.values()) + r.randint(-8, 8)))
        fraud = r.random() < (score / 100) ** 3
        rows.append((f"APP-{i:06d}", score, f, {k: v for k, v in reasons.items() if v}, age, fraud))
    return rows

def main():
    with SessionLocal() as db:
        db.execute(delete(DecisionNote))
        db.execute(delete(RiskCase))
        last = db.scalar(select(func.max(SimulationRun.version))
                         .where(SimulationRun.session_key == "A03-DEMO")) or 0
        run = SimulationRun(session_key="A03-DEMO", version=last + 1, model_version="demo-rules-v1")
        db.add(run); db.flush()
        for code, score, features, reasons, _, _ in generate()[:60]:
            db.add(RiskCase(run_id=run.id, title=code, score=score, evidence={
                "application": features, "score_points": reasons,
                "model_version": "demo-rules-v1", "data": "SIMULATED"}))
        db.commit()
    print("Seeded 60 simulated applications")

if __name__ == "__main__":
    main()
