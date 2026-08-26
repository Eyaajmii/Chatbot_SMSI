import { Navigate, Outlet } from "react-router-dom";

export default function AdminRoute() {
  const raw = localStorage.getItem("user");
  const user = raw ? JSON.parse(raw) : null;

  if (!user || user.role !== "Administrateur") {
    return <Navigate to="/chat" replace />;
  }

  return <Outlet />;
}