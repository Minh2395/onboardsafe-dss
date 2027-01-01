import { createBrowserRouter, Navigate, Outlet } from "react-router-dom";
import { token } from "./api";
import Layout from "./Layout";
import { Login, Dashboard, Cases } from "./pages";

const Guard = () => (token() ? <Outlet /> : <Navigate to="/login" replace />);

export const router = createBrowserRouter([
  { path: "/login", element: <Login /> },
  {
    element: <Guard />,
    children: [
      {
        element: <Layout />,
        children: [
          { path: "/", element: <Dashboard /> },
          { path: "/cases", element: <Cases /> },
        ],
      },
    ],
  },
]);
