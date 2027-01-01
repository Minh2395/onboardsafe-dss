"""Run once from the dss-base folder: python apply_a03.py"""
from pathlib import Path

def read(p): return Path(p).read_text(encoding="utf-8-sig")
def write(p, s):
    Path(p).write_text(s, encoding="utf-8")
    print("OK  ", p)
def swap(p, old, new):
    s = read(p)
    if new in s: return print("SKIP", p)
    if old not in s: return print("FAIL", p, "-> not found:", old)
    write(p, s.replace(old, new, 1))

write("backend/app/seed_a03.py", '''import random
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
''')

write("backend/app/api/fairness.py", '''from fastapi import APIRouter, Depends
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
''')

swap("backend/app/main.py", "from .api import auth, cases, simulations",
     "from .api import auth, cases, simulations, fairness")
swap("backend/app/main.py", "for r in (auth.router, cases.router, simulations.router):",
     "for r in (auth.router, cases.router, simulations.router, fairness.router):")
swap("backend/app/schemas.py", 'Literal["ACCEPT", "REJECT", "ESCALATE"]',
     'Literal["STANDARD", "EXTRA_CHECK", "MANUAL_REVIEW"]')

write("web/src/Insights.tsx", '''import { useEffect, useState } from "react";
import ReactECharts from "echarts-for-react";
import { api, Case } from "./api";

type Group = { group: string; size: number; recall: number; fpr: number };

export default function Insights() {
  const [cases, setCases] = useState<Case[]>([]);
  const [groups, setGroups] = useState<Group[]>([]);
  const [t1, setT1] = useState(40);
  const [t2, setT2] = useState(70);
  useEffect(() => { api.get("/cases?limit=200").then((r) => setCases(r.data)); }, []);
  useEffect(() => { api.get(`/fairness?threshold=${t2}`).then((r) => setGroups(r.data)); }, [t2]);
  const counts = [cases.filter((c) => c.score < t1).length,
    cases.filter((c) => c.score >= t1 && c.score < t2).length,
    cases.filter((c) => c.score >= t2).length];
  const pct = (v: number) => `${(v * 100).toFixed(1)}%`;
  return (
    <div className="grid gap-4">
      <p>Simulated data. Threshold changes are a what-if preview and are not saved.</p>
      <label>Extra check from score {t1}
        <input className="w-full" type="range" min={10} max={t2 - 5} value={t1} onChange={(e) => setT1(+e.target.value)} /></label>
      <label>Manual review from score {t2}
        <input className="w-full" type="range" min={t1 + 5} max={95} value={t2} onChange={(e) => setT2(+e.target.value)} /></label>
      <ReactECharts option={{ xAxis: { type: "category", data: ["Standard", "Extra check", "Manual review"] },
        yAxis: { name: "Applications" }, series: [{ type: "bar", data: counts, label: { show: true, position: "top" } }] }} />
      <h2 className="font-semibold">Fairness at manual review threshold</h2>
      <table className="w-full text-left">
        <thead><tr><th>Age group</th><th>Sample size</th><th>Recall</th><th>False positive rate</th></tr></thead>
        <tbody>{groups.map((g) => <tr key={g.group} className="border-t">
          <td>{g.group}</td><td>{g.size}</td><td>{pct(g.recall)}</td><td>{pct(g.fpr)}</td></tr>)}</tbody>
      </table>
    </div>
  );
}
''')

swap("web/src/router.tsx", 'import Layout from "./Layout";',
     'import Layout from "./Layout";\nimport Insights from "./Insights";')
swap("web/src/router.tsx", '{ path: "/cases", element: <Cases /> },',
     '{ path: "/cases", element: <Cases /> },\n    { path: "/insights", element: <Insights /> },')
swap("web/src/Layout.tsx", '<NavLink to="/cases" className={link}>Cases Queue</NavLink>',
     '<NavLink to="/cases" className={link}>Review Queue</NavLink>\n        <NavLink to="/insights" className={link}>Thresholds &amp; Fairness</NavLink>')
swap("web/src/Layout.tsx", "DSS Console", "OnboardSafe")
swap("web/src/pages.tsx", '["ACCEPT", "REJECT", "ESCALATE"]', '["STANDARD", "EXTRA_CHECK", "MANUAL_REVIEW"]')

api = "mobile/lib/api.dart"
if "postJson" not in read(api):
    write(api, read(api) + '''
Future<void> postJson(String path, Map<String, dynamic> body) async {
  final token = await storage.read(key: 'token');
  final res = await http.post(Uri.parse('$baseUrl$path'),
      headers: {'Authorization': 'Bearer $token', 'Content-Type': 'application/json'},
      body: jsonEncode(body)).timeout(const Duration(seconds: 10));
  if (res.statusCode != 200) throw Exception('Request failed (${res.statusCode})');
}
''')

detail = '''class DetailScreen extends StatefulWidget {
  final int id;
  const DetailScreen({super.key, required this.id});
  @override
  State<DetailScreen> createState() => _DetailState();
}

class _DetailState extends State<DetailScreen> {
  final reason = TextEditingController();
  int version = 0;
  String message = '';

  Future<void> decide(String decision) async {
    if (reason.text.trim().length < 5) {
      setState(() => message = 'Reason needs at least 5 characters');
      return;
    }
    try {
      await postJson('/cases/${widget.id}/decisions', {'decision': decision, 'reason': reason.text.trim()});
      if (mounted) setState(() { version++; message = 'Sent for approval'; });
    } catch (e) {
      if (mounted) setState(() => message = '$e');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Application Review')),
        body: Loader(
          key: ValueKey(version),
          path: '/cases/${widget.id}',
          builder: (c) => ListView(padding: const EdgeInsets.all(16), children: [
            Text('${c['title']}', style: const TextStyle(fontSize: 22)),
            Text('Risk score ${c['score']}/100, ${c['status']} (simulated)'),
            const Divider(),
            for (final e in ((c['evidence']['score_points'] ?? {}) as Map).entries)
              ListTile(title: Text('${e.key}'), trailing: Text('+${e.value}')),
            for (final n in c['notes']) Text('${n['decision']}: ${n['reason']}'),
            if (c['status'] == 'OPEN') ...[
              TextField(controller: reason, decoration: const InputDecoration(labelText: 'Reason')),
              for (final d in ['STANDARD', 'EXTRA_CHECK', 'MANUAL_REVIEW'])
                OutlinedButton(onPressed: () => decide(d), child: Text(d)),
            ],
            Text(message),
          ]),
        ),
      );
}

'''
screens = "mobile/lib/screens.dart"
s = read(screens)
a, b = s.find("class DetailScreen"), s.find("class Replay extends")
if 0 <= a < b:
    write(screens, s[:a] + detail + s[b:])
else:
    print("FAIL", screens, "-> DetailScreen or Replay class not found")
print("Done. Check that no line starts with FAIL.")