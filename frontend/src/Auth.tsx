import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { api, changeSession } from "./api";
export function Auth({ signup = false }: { signup?: boolean }) {
  const schema = z.object({
    login: signup
      ? z
          .string()
          .regex(
            /^[a-zA-Z0-9_]{3,30}$/,
            "От 3 до 30 латинских букв, цифр или _",
          )
      : z.string().trim().min(1, "Введите логин"),
    email: signup ? z.email("Введите корректную почту") : z.string().optional(),
    password: z
      .string()
      .min(signup ? 8 : 1, signup ? "Не менее 8 символов" : "Введите пароль")
      .max(128, "Не более 128 символов"),
  });
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(schema) });
  const navigate = useNavigate();
  const submit = handleSubmit(async ({ login, email, password }) => {
    let created = false;
    try {
      if (signup) {
        await api("/auth/register", "POST", {
          username: login,
          email,
          password,
        });
        created = true;
      }
      const result = await api<{ access_token: string }>(
        "/auth/login",
        "POST",
        { login, password },
      );
      changeSession(result.access_token);
      navigate("/", { replace: true });
    } catch (error) {
      setError("root", {
        message: created
          ? "Аккаунт создан. Перейдите на страницу входа."
          : (error as Error).message,
      });
    }
  });
  return (
    <form className="panel stack auth" noValidate onSubmit={submit}>
      <h1>{signup ? "Регистрация" : "Вход в Штурвал"}</h1>
      <label>
        {signup ? "Имя пользователя" : "Почта или имя пользователя"}
        <input autoComplete="username" {...register("login")} />
        {errors.login?.message}
      </label>
      {signup && (
        <label>
          Почта
          <input type="email" autoComplete="email" {...register("email")} />
          {errors.email?.message}
        </label>
      )}
      <label>
        Пароль
        <input
          type="password"
          autoComplete={signup ? "new-password" : "current-password"}
          {...register("password")}
        />
        {errors.password?.message}
      </label>
      {errors.root && <div role="alert">{errors.root.message}</div>}
      <button className="primary" disabled={isSubmitting}>
        {signup ? "Создать аккаунт" : "Войти"}
      </button>
      <Link to={signup ? "/login" : "/register"}>
        {signup ? "Уже есть аккаунт? Войти" : "Создать аккаунт"}
      </Link>
    </form>
  );
}
