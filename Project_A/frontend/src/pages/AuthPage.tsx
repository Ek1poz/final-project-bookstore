import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api, { errorMessage } from "../api";
import { useAppStore } from "../store";

export default function AuthPage({ mode }: { mode: "login" | "register" }) {
  const navigate = useNavigate();
  const login = useAppStore((state) => state.login);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      if (mode === "register") {
        await api.post("/auth/register-api/", { username, password, email });
      }
      await login(username, password);
      navigate("/profile");
    } catch (caught) {
      setError(errorMessage(caught));
    }
  };

  return (
    <section className="card mx-auto max-w-md">
      <h1 className="mb-4 text-2xl font-bold">{mode === "login" ? "Login" : "Register"}</h1>
      {error && <p className="error">{error}</p>}
      <form onSubmit={submit}>
        <label className="label">Username
          <input className="input mt-1" value={username} onChange={(event) => setUsername(event.target.value)} required />
        </label>
        {mode === "register" && (
          <label className="label">Email
            <input className="input mt-1" type="email" value={email} onChange={(event) => setEmail(event.target.value)} />
          </label>
        )}
        <label className="label">Password
          <input className="input mt-1" type="password" value={password} onChange={(event) => setPassword(event.target.value)} required />
        </label>
        <button className="btn-primary w-full" type="submit">{mode === "login" ? "Login" : "Create account"}</button>
      </form>
    </section>
  );
}
