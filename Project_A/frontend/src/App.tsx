import { Link, Navigate, Route, Routes } from "react-router-dom";
import { useAppStore } from "./store";
import CatalogPage from "./pages/CatalogPage";
import DetailPage from "./pages/DetailPage";
import BasketPage from "./pages/BasketPage";
import CheckoutPage from "./pages/CheckoutPage";
import AuthPage from "./pages/AuthPage";
import ProfilePage from "./pages/ProfilePage";

// Pages only for logged-in users.
function Protected({ children }: { children: React.ReactNode }) {
  const username = useAppStore((state) => state.username);
  return username ? children : <Navigate to="/login" />;
}

export default function App() {
  const { username, logout } = useAppStore();

  return (
    <div className="flex min-h-screen flex-col bg-shelf-bg text-slate-900">
      <nav className="bg-shelf-dark shadow">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <Link className="text-xl font-semibold text-white" to="/">📖 Shelf Exchange</Link>
          <div className="flex items-center gap-3 text-sm">
            <Link className="btn-accent py-1.5" to="/basket">🛒 Basket</Link>
            {username ? (
              <>
                <Link className="text-white/80 hover:text-white" to="/profile">{username}</Link>
                <button className="btn-nav" onClick={logout}>Logout</button>
              </>
            ) : (
              <>
                <Link className="btn-nav" to="/login">Login</Link>
                <Link className="btn-nav" to="/register">Register</Link>
              </>
            )}
          </div>
        </div>
      </nav>

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
        <Routes>
          <Route path="/" element={<CatalogPage />} />
          <Route path="/publications/:id" element={<DetailPage />} />
          <Route path="/basket" element={<BasketPage />} />
          <Route path="/checkout" element={<Protected><CheckoutPage /></Protected>} />
          <Route path="/login" element={<AuthPage mode="login" />} />
          <Route path="/register" element={<AuthPage mode="register" />} />
          <Route path="/profile" element={<Protected><ProfilePage /></Protected>} />
        </Routes>
      </main>

      <footer className="border-t border-shelf-border py-4 text-center text-sm text-slate-500">
        Shelf Exchange · React SPA · <a className="underline" href="/api/docs/">API</a>
      </footer>
    </div>
  );
}
