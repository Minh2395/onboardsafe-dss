import { NavLink, Outlet, useNavigate } from "react-router-dom";

export default function Layout() {
  const nav = useNavigate();
  const link = ({ isActive }: { isActive: boolean }) =>
    `rounded px-3 py-2 ${isActive ? "bg-teal-700 text-white" : "hover:bg-slate-200"}`;
  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <aside className="flex w-48 flex-col gap-1 border-r p-3">
        <strong className="mb-3">DSS Console</strong>
        <NavLink to="/" end className={link}>
          Dashboard
        </NavLink>
        <NavLink to="/cases" className={link}>
          Cases Queue
        </NavLink>
        <button
          className="mt-auto text-left"
          onClick={() => {
            sessionStorage.clear();
            nav("/login");
          }}
        >
          Sign out
        </button>
      </aside>
      <main className="min-w-0 flex-1">
        <header className="border-b px-4 py-2 text-sm">
          Workspace: Demo session
        </header>
        <div className="p-4">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
