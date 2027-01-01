import { useEffect, useRef, useState } from "react";
import ReactECharts from "echarts-for-react";
import { api, BASE, token } from "./api";

export default function Replay() {
  const [points, setPoints] = useState<[number, number][]>([]);
  const [speed, setSpeed] = useState(1);
  const [status, setStatus] = useState("Idle");
  const abort = useRef<AbortController>();
  useEffect(() => () => abort.current?.abort(), []);

  // fetch streaming (not EventSource) so the JWT stays in a header
  async function start() {
    abort.current?.abort();
    const ctl = (abort.current = new AbortController());
    setPoints([]);
    setStatus("Streaming");
    try {
      const run = (await api.get("/simulations")).data[0];
      if (!run) return setStatus("No runs");
      const res = await fetch(
        `${BASE}/simulations/${run.id}/stream?speed=${speed}`,
        { headers: { Authorization: `Bearer ${token()}` }, signal: ctl.signal },
      );
      if (!res.ok) throw new Error();
      const reader = res.body!.pipeThrough(new TextDecoderStream()).getReader();
      let buf = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        const parts = (buf + value).split("\n\n");
        buf = parts.pop()!;
        const next = parts.map((p) => JSON.parse(p.slice(6)));
        setPoints((old) => [
          ...old,
          ...next.map((d): [number, number] => [d.step, d.score]),
        ]);
      }
      setStatus("Completed");
    } catch {
      if (!ctl.signal.aborted) setStatus("Stream failed");
    }
  }

  return (
    <section className="rounded border bg-white p-4">
      <div className="flex items-center gap-3">
        <h2 className="mr-auto font-semibold">Live Replay</h2>
        <span>{status}</span>
        <select
          aria-label="Speed"
          value={speed}
          onChange={(e) => setSpeed(+e.target.value)}
        >
          {[1, 2, 4].map((s) => (
            <option key={s} value={s}>
              {s}x
            </option>
          ))}
        </select>
        <button onClick={start}>Play</button>
        <button
          onClick={() => {
            abort.current?.abort();
            setStatus("Stopped");
          }}
        >
          Stop
        </button>
      </div>
      <ReactECharts
        option={{
          xAxis: { type: "value", name: "Step" },
          yAxis: { name: "Score" },
          series: [{ type: "line", data: points }],
        }}
      />
    </section>
  );
}
