import { useRef, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  ImagePlus,
  X,
  Heart,
  MessageCircle,
  Pencil,
  Trash2,
  Send,
  RefreshCw,
} from "lucide-react";
import { base, cache, type Entry, type Post, useRead, useWrite } from "./api";
import { Failure, Identity, List, useMe } from "./shared";

function Attachment({ item }: { item: File | string }) {
  const [url, setUrl] = useState("");
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (typeof item === "string") return;
    const preview = URL.createObjectURL(item);
    setUrl(preview);
    return () => URL.revokeObjectURL(preview);
  }, [item]);
  const src =
    typeof item === "string"
      ? base + "/media/" + encodeURIComponent(item)
      : url;
  if (!src) return null;
  if (failed)
    return (
      <a href={src} download>
        Скачать файл для просмотра
      </a>
    );
  const video =
    typeof item === "string"
      ? /\.(mp4|webm)$/.test(item)
      : item.type.startsWith("video/");
  return video ? (
    <video
      controls
      playsInline
      preload="metadata"
      src={src}
      onError={() => setFailed(true)}
    />
  ) : (
    <a href={src} target="_blank" rel="noreferrer">
      <img
        loading="lazy"
        src={src}
        alt="Изображение публикации"
        onError={() => setFailed(true)}
      />
    </a>
  );
}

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
  const input = useRef<HTMLInputElement>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [warning, warn] = useState("");
  function select(selection: FileList | null) {
    const next = [...files, ...Array.from(selection ?? [])];
    if (
      next.length > 4 ||
      next.reduce((size, file) => size + file.size, 0) > 50 * 1024 * 1024
    )
      return warn("До 4 файлов общим размером до 50 МБ");
    if (
      next.some(
        (f) =>
          ![
            "image/jpeg",
            "image/png",
            "image/webp",
            "video/mp4",
            "video/webm",
          ].includes(f.type),
      )
    )
      return warn("Выберите JPEG, PNG, WebP, MP4 или WebM");
    setFiles(next);
    warn("");
  }
  const save = useWrite(files.length ? "/posts/with-media" : path, () => {
    setFiles([]);
    warn("");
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
        if (!text.trim() || save.isPending) return;
        if (files.length) {
          const form = new FormData();
          form.append("content", text.trim());
          files.forEach((file) => form.append("files", file));
          save.mutate({ data: form });
        } else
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
      {files.length > 0 && (
        <div className="attachments">
          {files.map((file, i) => (
            <div className="preview" key={file.name + file.lastModified + i}>
              <Attachment item={file} />
              <button
                type="button"
                disabled={save.isPending}
                aria-label={"Убрать " + file.name}
                onClick={() => {
                  setFiles(files.filter((_, index) => index !== i));
                  warn("");
                }}
              >
                <X />
              </button>
            </div>
          ))}
        </div>
      )}
      {warning && <div role="alert">{warning}</div>}
      {files.length > 0 && !text.trim() && (
        <span>Добавьте подпись к публикации</span>
      )}
      <div className="row">
        {!reply && !cancel && (
          <>
            <input
              hidden
              ref={input}
              type="file"
              multiple
              accept="image/jpeg,image/png,image/webp,video/mp4,video/webm"
              onChange={(e) => {
                select(e.target.files);
                e.target.value = "";
              }}
            />
            <button
              type="button"
              className="attach"
              disabled={files.length >= 4 || save.isPending}
              title="До 4 файлов, всего 50 МБ"
              aria-label="Прикрепить фото или видео"
              onClick={() => input.current?.click()}
            >
              <ImagePlus />
              <span>Фото и видео</span>
            </button>
          </>
        )}
        <small>{text.length} / 10 000</small>
        <span className="space" />
        {cancel && (
          <button type="button" disabled={save.isPending} onClick={cancel}>
            Отмена
          </button>
        )}
        <button className="primary" disabled={!text.trim() || save.isPending}>
          <Send />
          {save.isPending
            ? "Отправка…"
            : cancel
              ? "Сохранить"
              : reply
                ? "Отправить"
                : "Опубликовать"}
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
      {!!post?.media?.length && (
        <div className="attachments">
          {post.media.map((key) => (
            <Attachment item={key} key={key} />
          ))}
        </div>
      )}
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
