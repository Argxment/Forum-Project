import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  Heart,
  MessageCircle,
  Pencil,
  Trash2,
  Send,
  RefreshCw,
} from "lucide-react";
import { cache, type Entry, type Post, useRead, useWrite } from "./api";
import { Failure, Identity, List, useMe } from "./shared";

function Editor({
  path,
  initial = "",
  cancel,
}: {
  path: string;
  initial?: string;
  cancel?: () => void;
}) {
  const [text, set] = useState(initial);
  const save = useWrite(path, () => {
    set("");
    cancel?.();
  });
  const reply = path.endsWith("comments");
  const label = reply ? "Напишите комментарий" : "Чем хотите поделиться?";
  return (
    <form
      className="panel stack editor"
      onSubmit={(e) => {
        e.preventDefault();
        if (text.trim())
          save.mutate({
            method: cancel ? "PATCH" : "POST",
            data: { content: text.trim() },
          });
      }}
    >
      <textarea
        aria-label={label}
        disabled={save.isPending}
        rows={3}
        placeholder={label}
        maxLength={10000}
        value={text}
        onChange={(e) => set(e.target.value)}
      />
      <div className="row">
        <small>{text.length} / 10 000</small>
        <span className="space" />
        {cancel && (
          <button type="button" disabled={save.isPending} onClick={cancel}>
            Отмена
          </button>
        )}
        <button className="primary" disabled={!text.trim() || save.isPending}>
          <Send />
          {cancel ? "Сохранить" : reply ? "Отправить" : "Опубликовать"}
        </button>
      </div>
      <Failure error={save.error} />
    </form>
  );
}
export function Feed() {
  const me = useMe();
  return (
    <>
      <div className="row">
        <h1>Лента</h1>
        <button
          className="quiet"
          aria-label="Обновить ленту"
          onClick={() => cache.invalidateQueries({ queryKey: ["/posts"] })}
        >
          <RefreshCw />
        </button>
      </div>
      {me && <Editor path="/posts" />}
      <List<Post> path="/posts" empty="Публикаций пока нет.">
        {(item) => <Card key={item.id} entry={item} />}
      </List>
    </>
  );
}

export function Card({
  entry,
  detail = false,
}: {
  entry: Post | Entry;
  detail?: boolean;
}) {
  const me = useMe(),
    navigate = useNavigate();
  const [editing, edit] = useState(false);
  const post = "is_liked" in entry ? entry : null;
  const path = `/${post ? "posts" : "comments"}/${entry.id}`;
  const remove = useWrite(path, () => {
    if (detail) navigate("/", { replace: true });
  });
  const like = useWrite(path + "/like");
  const date = new Date(entry.created_at);
  if (editing)
    return (
      <Editor path={path} initial={entry.content} cancel={() => edit(false)} />
    );
  return (
    <article className="panel stack">
      <div className="row">
        <Identity user={entry.author} />
        <span className="space" />
        {me?.id === entry.author.id && (
          <>
            {post && (
              <button
                className="quiet"
                aria-label="Редактировать"
                onClick={() => edit(true)}
              >
                <Pencil />
              </button>
            )}
            <button
              className="quiet"
              aria-label="Удалить"
              disabled={remove.isPending}
              onClick={() => {
                if (
                  confirm(post ? "Удалить публикацию?" : "Удалить комментарий?")
                )
                  remove.mutate({ method: "DELETE" });
              }}
            >
              <Trash2 />
            </button>
          </>
        )}
      </div>
      <p>{entry.content}</p>
      <div className="row">
        <small>
          {date.toLocaleString("ru", {
            day: "numeric",
            month: "short",
            hour: "2-digit",
            minute: "2-digit",
            ...(date.getFullYear() !== new Date().getFullYear()
              ? { year: "numeric" }
              : {}),
          })}
        </small>
        <span className="space" />
        {post && (
          <>
            <button
              className={post.is_liked ? "liked" : "quiet"}
              aria-label={post.is_liked ? "Снять лайк" : "Нравится"}
              disabled={like.isPending}
              onClick={() =>
                me
                  ? like.mutate({ method: post.is_liked ? "DELETE" : "POST" })
                  : navigate("/login")
              }
            >
              <Heart fill={post.is_liked ? "currentColor" : "none"} />
              {post.likes_count}
            </button>
            <Link className="quiet" aria-label="Комментарии" to={path}>
              <MessageCircle />
              {post.comments_count}
            </Link>
          </>
        )}
      </div>
      <Failure error={like.error || remove.error} />
    </article>
  );
}
export function Thread() {
  const { id } = useParams(),
    me = useMe(),
    path = "/posts/" + id;
  const post = useRead<Post>(path);
  if (!post.data)
    return post.error ? (
      <Failure error={post.error} retry={post.refetch} />
    ) : (
      <p>Загрузка…</p>
    );
  return (
    <>
      <h1>Публикация</h1>
      <Card entry={post.data} detail />
      <h2>Комментарии · {post.data.comments_count}</h2>
      {me ? (
        <Editor path={path + "/comments"} />
      ) : (
        <Link to="/login">Войдите, чтобы ответить</Link>
      )}
      <List<Entry>
        path={path + "/comments"}
        empty="Здесь пока нет комментариев."
      >
        {(entry) => <Card key={entry.id} entry={entry} />}
      </List>
    </>
  );
}
