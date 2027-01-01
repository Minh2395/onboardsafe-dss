from fastapi import APIRouter, Depends
from ..core.security import current_user
from ..seed_a03 import generate

router = APIRouter(prefix="/fairness", tags=["fairness"], dependencies=[Depends(current_user)])

@router.get("")
def fairness(threshold: int = 70):
    out = []
    for group in ("Under 50", "50 and over"):
        rows = [(s >= threshold, fraud) for _, s, _, _, g, fraud in generate() if g == group]
        pos = [flag for flag, fraud in rows if fraud]
        neg = [flag for flag, fraud in rows if not fraud]
        out.append({"group": group, "size": len(rows),
                    "recall": sum(pos) / max(len(pos), 1), "fpr": sum(neg) / max(len(neg), 1)})
    return out
