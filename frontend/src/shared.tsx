import { createContext, useContext, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { type Account, type Person, useList } from "./api";
export const Session = createContext<Account | null>(null);
export const useMe = () => useContext(Session);
export function Avatar({ user }: { user: Person }) {
  const [broken, setBroken] = useState("");
  return user.avatar_url && user.avatar_url !== broken ? (
    <img
      className="avatar"
      alt=""
      src={user.avatar_url}
      referrerPolicy="no-referrer"
      onError={() => setBroken(user.avatar_url!)}
    />
  ) : (
    <span
      className="avatar"
      style={{ background: `hsl(${(user.id * 137 + 105) % 360} 80% 88%)` }}
    >
      {Array.from(user.display_name)[0]?.toUpperCase()}
    </span>
  );
}
export function Identity({ user }: { user: Person }) {
  return (
    <Link className="identity" to={`/users/${user.id}`}>
      <Avatar user={user} />
      <span>
        <strong>{user.display_name}</strong>
        <small>@{user.username}</small>
      </span>
    </Link>
  );
}
export function Failure({
  error,
  retry,
}: {
  error: Error | null;
  retry?: () => void;
}) {
  return error ? (
    <div role="alert">
      {error.message} {retry && <button onClick={retry}>Повторить</button>}
    </div>
  ) : null;
}
export function List<T extends { id: number }>({
  path,
  empty,
  children,
}: {
  path: string;
  empty: string;
  children: (item: T) => ReactNode;
}) {
  const result = useList<T>(path);
  const items = new Map(
    result.data?.pages.flat().map((item) => [item.id, item]),
  );
  return (
    <div className="stack">
      {result.isPending ? (
        <p role="status">Загрузка…</p>
      ) : !result.error && !items.size ? (
        <div className="panel muted">{empty}</div>
      ) : (
        Array.from(items.values(), children)
      )}
      <Failure
        error={result.error}
        retry={() =>
          result.isFetchNextPageError
            ? result.fetchNextPage()
            : result.refetch()
        }
      />
      {result.hasNextPage && !result.error && (
        <button
          disabled={result.isFetching}
          onClick={() => result.fetchNextPage()}
        >
          Показать ещё
        </button>
      )}
    </div>
  );
}
