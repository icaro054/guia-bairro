import { Link, NavLink, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function AppShell() {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const isChatPage = /^\/chats\/[^/]+$/.test(pathname);

  const navClass = ({ isActive }) =>
    `flex min-w-16 flex-col items-center gap-1 px-3 py-2 text-xs font-semibold ${
      isActive ? "text-teal-700" : "text-slate-500"
    }`;

  return (
    <div className={`min-h-screen bg-slate-50 ${isChatPage ? "" : "pb-20 md:pb-0"}`}>
      {!isChatPage && <header className="hidden border-b border-slate-200 bg-white md:block">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-3">
          <Link to="/feed" className="text-lg font-bold text-teal-800">Guia do Bairro</Link>
          <nav className="flex items-center gap-2">
            <NavLink to="/feed" className={navClass}>Feed</NavLink>
            <NavLink to="/search" className={navClass}>Buscar</NavLink>
            <NavLink to="/chats" className={navClass}>Mensagens</NavLink>
            <NavLink to="/profile" className={navClass}>Perfil</NavLink>
            <button onClick={logout} className="ml-2 rounded-lg px-3 py-2 text-sm font-semibold text-slate-500 hover:bg-slate-100">
              Sair
            </button>
          </nav>
        </div>
      </header>}

      <main className={isChatPage ? "w-full" : "mx-auto w-full max-w-5xl px-4 py-5"}>
        <Outlet />
      </main>

      {!isChatPage && <nav className="fixed inset-x-0 bottom-0 z-20 flex justify-around border-t border-slate-200 bg-white px-2 py-1 md:hidden">
        <NavLink to="/feed" className={navClass}>
          <span aria-hidden="true">⌂</span><span>Feed</span>
        </NavLink>
        <NavLink to="/search" className={navClass}>
          <span aria-hidden="true">⌕</span><span>Buscar</span>
        </NavLink>
        <NavLink to="/chats" className={navClass}>
          <span aria-hidden="true">✉</span><span>Mensagens</span>
        </NavLink>
        <NavLink to="/profile" className={navClass}>
          <span aria-hidden="true">◉</span><span>Perfil</span>
        </NavLink>
        <button onClick={logout} className="flex min-w-16 flex-col items-center gap-1 px-3 py-2 text-xs font-semibold text-slate-500">
          <span aria-hidden="true">↪</span><span>Sair</span>
        </button>
      </nav>}
    </div>
  );
}
