import { useEffect, useState } from "react";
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
