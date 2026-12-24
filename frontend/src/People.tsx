import {
  useNavigate,
  useParams,
  useSearchParams,
  Link,
} from "react-router-dom";
import {
  type Account,
  type Profile,
  type Person,
  type Post,
  useRead,
  useWrite,
} from "./api";
import { Card } from "./Posts";
import { Identity, Failure, List, useMe } from "./shared";
import { Search } from "lucide-react";

function People({ path }: { path: string }) {
  return (
    <List<Person> path={path} empty="Никого не найдено.">
      {(person) => (
        <div className="panel" key={person.id}>
          <Identity user={person} />
        </div>
      )}
    </List>
  );
}
export function Find() {
  const [params, set] = useSearchParams(),
    query = params.get("q")?.trim() || "";
  return (
    <>
      <h1>Поиск людей</h1>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          set({ q: String(new FormData(e.currentTarget).get("q")).trim() });
        }}
      >
        <input
          name="q"
          key={query}
          defaultValue={query}
          maxLength={80}
          aria-label="Поиск"
          placeholder="Имя или никнейм"
        />
        <button className="primary">
          <Search />
          Найти
        </button>
      </form>
      {query ? (
        <People path={"/users/search?q=" + encodeURIComponent(query)} />
      ) : (
        <p>Введите имя или часть имени пользователя.</p>
      )}
    </>
  );
}
export function UserPage() {
  const { id } = useParams(),
    me = useMe(),
    path = "/users/" + id;
  const [params, set] = useSearchParams(),
    tab = params.get("tab") || "posts";
  const { data: user, error, refetch } = useRead<Profile>(path),
    follow = useWrite(path + "/follow");
  if (!user)
    return error ? <Failure error={error} retry={refetch} /> : <p>Загрузка…</p>;
  return (
    <>
      <section className="panel stack">
        <Identity user={user} />
        {user.bio && <p>{user.bio}</p>}
        {me?.id === user.id ? (
          <Link to="/settings">Редактировать профиль</Link>
        ) : !me ? (
          <Link to="/login">Войдите, чтобы подписаться</Link>
        ) : (
          <button
            className={user.is_following ? "" : "primary"}
            disabled={follow.isPending}
            onClick={() =>
              follow.mutate({ method: user.is_following ? "DELETE" : "POST" })
            }
          >
            {user.is_following ? "Отписаться" : "Подписаться"}
          </button>
        )}
        <Failure error={follow.error} />
      </section>
      <div className="row tabs">
        {Object.entries({
          posts: "Посты",
          followers: `Подписчики ${user.followers_count}`,
          following: `Подписки ${user.following_count}`,
        }).map(([key, title]) => (
          <button
            key={key}
            aria-pressed={key === tab}
            onClick={() => set({ tab: key })}
          >
            {title}
          </button>
        ))}
      </div>
      {tab === "followers" || tab === "following" ? (
        <People path={path + "/" + tab} />
      ) : (
        <List<Post> path={path + "/posts"} empty="Нет публикаций.">
          {(entry) => <Card key={entry.id} entry={entry} />}
        </List>
      )}
    </>
  );
}
export function Settings({ me }: { me: Account }) {
  const navigate = useNavigate(),
    save = useWrite("/users/me", () => navigate("/users/" + me.id));
  return (
    <form
      className="panel stack"
      onSubmit={(e) => {
        e.preventDefault();
        const data = new FormData(e.currentTarget);
        save.mutate({
          method: "PATCH",
          data: {
            display_name: data.get("display_name"),
            bio: data.get("bio") || null,
            avatar_url: data.get("avatar_url") || null,
          },
        });
      }}
    >
      <h1>Настройки профиля</h1>
      <label>
        Имя
        <input
          required
          maxLength={80}
          name="display_name"
          defaultValue={me.display_name}
        />
      </label>
      <label>
        О себе
        <textarea name="bio" maxLength={500} defaultValue={me.bio || ""} />
      </label>
      <label>
        Ссылка на аватар
        <input
          name="avatar_url"
          type="url"
          pattern="https?://.*"
          defaultValue={me.avatar_url || ""}
        />
      </label>
      <Failure error={save.error} />
      <button className="primary" disabled={save.isPending}>
        Сохранить
      </button>
    </form>
  );
}
