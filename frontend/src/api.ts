import {
  QueryClient,
  useInfiniteQuery,
  useMutation,
  useQuery,
} from "@tanstack/react-query";
export type Person = {
  id: number;
  username: string;
  display_name: string;
  avatar_url: string | null;
};
export type Account = Person & { bio: string | null; email: string };
export type Profile = Person & {
  bio: string | null;
  followers_count: number;
  following_count: number;
  is_following: boolean;
};
export type Entry = {
  id: number;
  author: Person;
  content: string;
  created_at: string;
  updated_at: string;
};
export type Post = Entry & {
  media?: string[] | null;
  likes_count: number;
  comments_count: number;
  is_liked: boolean;
};
export const cache = new QueryClient({
  defaultOptions: { queries: { retry: false, staleTime: 15000 } },
});
export const base = (
  import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1"
).replace(/\/$/, "");
const errors: Record<number, string> = {
  413: "Превышен лимит 50 МБ или 25 мегапикселей на фото",
  415: "Не удалось прочитать файл. Выберите JPEG, PNG, WebP, MP4 или WebM.",
  400: "Проверьте данные",
  401: "Войдите снова",
  403: "Недостаточно прав",
  404: "Страница не найдена",
  409: "Имя пользователя или почта уже заняты",
  422: "Проверьте заполненные поля",
};
export function changeSession(token?: string) {
  if (token) sessionStorage.setItem("access", token);
  else sessionStorage.removeItem("access");
  cache.clear();
  window.dispatchEvent(new Event("session"));
}
export async function api<T>(
  path: string,
  method = "GET",
  data?: unknown,
  signal?: AbortSignal,
): Promise<T> {
  const token = sessionStorage.getItem("access");
  const headers = new Headers();
  if (data && !(data instanceof FormData))
    headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(base + path, {
    method,
    headers,
    body: data instanceof FormData ? data : JSON.stringify(data),
    signal,
  }).catch(() => {
    throw new Error("Нет связи с сервером. Проверьте подключение.");
  });
  if (res.status === 401 && path === "/auth/login")
    throw new Error("Неверный логин или пароль");
  if (res.status === 401 && token && token === sessionStorage.getItem("access"))
    changeSession();
  if (!res.ok)
    throw new Error(errors[res.status] || "Не удалось выполнить запрос");
  if (res.status === 204) return undefined as T;
  return res.json();
}
export function useRead<T>(path: string, enabled = true) {
  return useQuery({
    queryKey: [path],
    enabled,
    queryFn: ({ signal }) => api<T>(path, "GET", undefined, signal),
  });
}
export function useList<T>(path: string) {
  return useInfiniteQuery({
    queryKey: [path, "list"],
    initialPageParam: 0,
    queryFn: ({ pageParam, signal }) =>
      api<T[]>(
        `${path}${path.includes("?") ? "&" : "?"}limit=20&offset=${pageParam}`,
        "GET",
        undefined,
        signal,
      ),
    getNextPageParam: (last, _, offset) =>
      last.length === 20 ? offset + 20 : undefined,
  });
}
export function useWrite(path: string, done?: () => void) {
  return useMutation({
    mutationFn: ({
      method = "POST",
      data,
    }: {
      method?: string;
      data?: unknown;
    }) => api(path, method, data),
    onSuccess: () => {
      done?.();
      void cache.invalidateQueries();
    },
  });
}
