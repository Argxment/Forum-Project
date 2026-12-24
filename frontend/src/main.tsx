import { useEffect, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Link,
  NavLink,
  Navigate,
  Routes,
  Route,
  useLocation,
  useNavigate,
} from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import { House, Search, User, Settings2, LogOut, Orbit } from "lucide-react";
import "@fontsource-variable/manrope";
import "./style.css";
import { type Account, cache, changeSession, useRead } from "./api";
import { Failure, Identity, Session } from "./shared";
import { Auth } from "./Auth";
import { Feed, Thread } from "./Posts";
import { Find, Settings, UserPage } from "./People";

function subscribe(update: () => void) {
  window.addEventListener("session", update);
  return () => window.removeEventListener("session", update);
}
function App() {
  const token = useSyncExternalStore(subscribe, () =>
    sessionStorage.getItem("access"),
  );
  const location = useLocation(),
    navigate = useNavigate();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);
  const account = useRead<Account>("/auth/me", !!token);
  const me = token ? account.data : null;
  if (token && !me)
    return (
      <main>
        {account.error ? (
          <>
            <Failure error={account.error} retry={account.refetch} />
            <button onClick={() => changeSession()}>Выйти</button>
          </>
        ) : (
          <p>Загрузка профиля…</p>
        )}
      </main>
    );
  return (
    <Session.Provider value={me || null}>
      <header>
        <div className="wrap row">
          <Link className="logo" to="/">
            <Orbit />
            Круг
          </Link>
          <span className="space" />
          {me ? (
            <>
              <Identity user={me} />
              <button
                className="quiet"
                aria-label="Выйти"
                onClick={() => {
                  changeSession();
                  navigate("/");
                }}
              >
                <LogOut />
              </button>
            </>
          ) : (
            <>
              <Link to="/login">Войти</Link>
              <Link className="primary" to="/register">
                Регистрация
              </Link>
            </>
          )}
        </div>
      </header>
      <div className="wrap layout">
        <nav>
          <NavLink to="/">
            <House />
            Лента
          </NavLink>
          <NavLink to="/search">
            <Search />
            Поиск
          </NavLink>
          {me && (
            <>
              <NavLink to={"/users/" + me.id}>
                <User />
                Профиль
              </NavLink>
              <NavLink to="/settings">
                <Settings2 />
                Настройки
              </NavLink>
            </>
          )}
        </nav>
        <main className="stack" key={`${me?.id}-${location.pathname}`}>
          <Routes>
            <Route path="/" element={<Feed />} />
            <Route path="/posts/:id" element={<Thread />} />
            <Route path="/users/:id" element={<UserPage />} />
            <Route path="/search" element={<Find />} />
            <Route
              path="/settings"
              element={
                me ? <Settings me={me} /> : <Navigate replace to="/login" />
              }
            />
            <Route
              path="/login"
              element={me ? <Navigate replace to="/" /> : <Auth />}
            />
            <Route
              path="/register"
              element={me ? <Navigate replace to="/" /> : <Auth signup />}
            />
            <Route
              path="*"
              element={
                <Link to="/">Страница не найдена. Вернуться в ленту</Link>
              }
            />
          </Routes>
        </main>
        <aside className="panel stack">
          <div className="art">
            <i />
            <i />
            <i />
          </div>
          <h2>{me ? "Найти своих" : "Добро пожаловать в Круг"}</h2>
          <p>
            {me
              ? "Ищите людей по имени и подписывайтесь на их профили."
              : "Читайте обсуждения, делитесь мыслями и знакомьтесь с людьми."}
          </p>
          <Link className="primary" to={me ? "/search" : "/register"}>
            {me ? "Поиск людей" : "Создать аккаунт"}
          </Link>
        </aside>
      </div>
    </Session.Provider>
  );
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={cache}>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </QueryClientProvider>,
);
