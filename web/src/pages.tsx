import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, Case } from "./api";
import Replay from "./Replay";

export function Login() {
  const nav = useNavigate();
  const [error, setError] = useState("");
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    try {
      const body = new URLSearchParams(new FormData(e.currentTarget) as any);
      sessionStorage.setItem(
        "token",
        (await api.post("/auth/login", body)).data.access_token,
      );
      nav("/");
    } catch {
      setError("Sign in failed. Check your email and password.");
    }
  }
  return (
    <form onSubmit={submit} className="mx-auto mt-24 flex w-72 flex-col gap-3">
      <h1 className="text-xl font-semibold">Sign in to DSS</h1>
      <input
        className="border p-2"
        name="username"
        type="email"
        placeholder="Email"
        required
      />
      <input
        className="border p-2"
        name="password"
        type="password"
        placeholder="Password"
        required
      />
      <button className="bg-teal-700 p-2 text-white">Sign in</button>
      <p role="alert" className="text-red-700">
        {error}
      </p>
    </form>
  );
}

function useCases() {
  const [cases, setCases] = useState<Case[]>([]);
  const [error, setError] = useState("");
  const load = () =>
    api
      .get("/cases")
      .then((r) => setCases(r.data))
      .catch(() => setError("Could not load cases"));
  useEffect(() => {
    load();
  }, []);
  return { cases, error, load };
}

export function Dashboard() {
  const { cases, error } = useCases();
  const stats = [
    ["Total cases", cases.length],
    ["Open", cases.filter((c) => c.status === "OPEN").length],
    ["High risk", cases.filter((c) => c.score >= 70).length],
  ];
  return (
    <div className="grid gap-4">
      <p role="alert">{error}</p>
      <div className="grid gap-4 md:grid-cols-3">
        {stats.map(([k, v]) => (
          <div key={k} className="rounded border bg-white p-4">
            {k}
            <div className="text-3xl">{v}</div>
          </div>
        ))}
      </div>
      <Replay />
    </div>
  );
}

export function Cases() {
  const { cases, error, load } = useCases();
  const [open, setOpen] = useState<Case>();
  const [reason, setReason] = useState("");
  const [msg, setMsg] = useState("");
  const show = async (id: number) => {
    setMsg("");
    setReason("");
    setOpen((await api.get(`/cases/${id}`)).data);
  };
  async function act(path: string, body?: object) {
    try {
      await api.post(`/cases/${open!.id}/${path}`, body);
      await show(open!.id);
      load();
    } catch (e: any) {
      const d = e.response?.data?.detail;
      setMsg(
        typeof d === "string"
          ? d
          : "Request failed. Reason needs at least 5 characters.",
      );
    }
  }
  return (
    <>
      <p role="alert">{error}</p>
      <table className="w-full text-left">
        <thead>
          <tr>
            <th>Case</th>
            <th>Score</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {cases.map((c) => (
            <tr key={c.id} className="border-t">
              <td>
                <button className="py-2 underline" onClick={() => show(c.id)}>
                  {c.title}
                </button>
              </td>
              <td>{c.score}</td>
              <td>{c.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {open && (
        <aside className="fixed inset-y-0 right-0 flex w-96 max-w-full flex-col gap-3 overflow-auto border-l bg-white p-4 shadow-xl">
          <button className="self-end" onClick={() => setOpen(undefined)}>
            Close
          </button>
          <h2 className="text-lg font-semibold">{open.title}</h2>
          <p>
            Score {open.score}, status {open.status}
          </p>
          <h3>Evidence</h3>
          <pre className="bg-slate-100 p-2">
            {JSON.stringify(open.evidence, null, 2)}
          </pre>
          <h3>Decision notes</h3>
          {open.notes?.map((n) => (
            <p key={n.id}>
              {n.decision}: {n.reason}
            </p>
          ))}
          {open.status === "OPEN" && (
            <>
              <textarea
                className="border p-2"
                placeholder="Reason"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
              />
              <div className="flex gap-3">
                {["STANDARD", "EXTRA_CHECK", "MANUAL_REVIEW"].map((d) => (
                  <button
                    key={d}
                    className="border px-2 py-1"
                    onClick={() => act("decisions", { decision: d, reason })}
                  >
                    {d}
                  </button>
                ))}
              </div>
            </>
          )}
          {open.status === "PENDING_APPROVAL" && (
            <button className="border p-2" onClick={() => act("approve")}>
              Approve (Admin)
            </button>
          )}
          <p role="alert">{msg}</p>
        </aside>
      )}
    </>
  );
}
