import { useEffect, useState, useSyncExternalStore } from "react";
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
import {
  House,
  Search,
  User,
  Settings2,
  LogOut,
  Sun,
  Moon,
} from "lucide-react";
import "@fontsource-variable/manrope";
import "@fontsource/spectral/cyrillic-600.css";
import "@fontsource/spectral/latin-600.css";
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
function ThemeButton() {
  const [dark, setDark] = useState(
    document.documentElement.dataset.theme === "dark",
  );
  function toggle() {
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    setDark(!dark);
    try {
      localStorage.setItem("shturval-theme", next);
    } catch {
      /* Keep the tab preference. */
    }
  }
  return (
    <button
      className="theme"
      onClick={toggle}
      aria-pressed={dark}
      aria-label="Тёмная тема"
      title={dark ? "Включить светлую тему" : "Включить тёмную тему"}
    >
      {dark ? <Sun /> : <Moon />}
    </button>
  );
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
            <img src="/wheel.svg" width="44" height="44" alt="" />
            Штурвал
          </Link>
          <span className="space" />
          <ThemeButton />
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
          <img className="sea" alt="" src="/cape.svg" />
          {me ? (
            <h2>Здесь может быть ваша реклама!</h2>
          ) : (
            <>
              <h2>Добро пожаловать в «Штурвал»</h2>
              <p>
                Читайте обсуждения, делитесь мыслями и знакомьтесь с людьми.
              </p>
              <Link className="primary" to="/register">
                Создать аккаунт
              </Link>
            </>
          )}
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
