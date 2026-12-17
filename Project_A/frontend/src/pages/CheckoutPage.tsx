import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api, { errorMessage } from "../api";
import { useAppStore } from "../store";

export default function CheckoutPage() {
  const { basket, loadBasket } = useAppStore();
  const navigate = useNavigate();
  const [recipient, setRecipient] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setError("");
    const items = basket.items.map((item) => ({
      publication: item.publication.id,
      copies: item.quantity,
    }));
    try {
      await api.post("/purchases/", { recipient, email, items });
      await api.post("/basket/clear/");
      await loadBasket();
      navigate("/profile");
    } catch (caught) {
      setError(errorMessage(caught));
    }
  };

  return (
    <section className="card mx-auto max-w-lg">
      <h1 className="mb-4 text-2xl font-bold">Checkout</h1>
      <p className="mb-4 text-slate-500">Basket total: <strong>${basket.total}</strong></p>
      {error && <p className="error">{error}</p>}
      <form onSubmit={submit}>
        <label className="label">Recipient
          <input className="input mt-1" value={recipient} onChange={(event) => setRecipient(event.target.value)} required />
        </label>
        <label className="label">Email
          <input className="input mt-1" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required />
        </label>
        <div className="flex gap-2">
          <button className="btn-primary" type="submit">Place purchase</button>
          <Link className="btn-outline" to="/basket">Back to basket</Link>
        </div>
      </form>
    </section>
  );
}
