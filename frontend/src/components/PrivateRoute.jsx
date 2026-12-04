import { Navigate, Outlet } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function PrivateRoute() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50">
        <span className="text-sm font-semibold text-teal-700">Carregando...</span>
      </main>
    );
  }

  return user ? <Outlet /> : <Navigate to="/login" replace />;
}
