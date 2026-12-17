import { useEffect } from "react";
import { Link } from "react-router-dom";
import api from "../api";
import { useAppStore } from "../store";

export default function BasketPage() {
  const { basket, loadBasket } = useAppStore();

  useEffect(() => {
    loadBasket();
  }, [loadBasket]);

  const remove = async (publicationId: number) => {
    await api.post("/basket/remove/", { publication_id: publicationId });
    await loadBasket();
  };

  const clear = async () => {
    await api.post("/basket/clear/");
    await loadBasket();
  };

  return (
    <section>
      <h1 className="mb-6 text-3xl font-bold">Your basket</h1>
      <div className="card p-0">
        {basket.items.map((item) => (
          <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4 last:border-0" key={item.publication.id}>
            <div>
              <Link className="font-semibold text-shelf-primary" to={`/publications/${item.publication.id}`}>{item.publication.name}</Link>
              <p className="text-sm text-slate-500">{item.quantity} × ${item.price}</p>
            </div>
            <div className="flex items-center gap-4">
              <strong>${item.total}</strong>
              <button className="btn-danger px-3 py-1 text-sm" onClick={() => remove(item.publication.id)}>Remove</button>
            </div>
          </div>
        ))}
        {basket.items.length === 0 && <p className="px-5 py-10 text-center text-slate-500">The basket is empty.</p>}
      </div>

      <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
        <div className="flex gap-2">
          <Link className="btn-outline" to="/">Continue shopping</Link>
          {basket.items.length > 0 && <button className="btn-danger" onClick={clear}>Clear basket</button>}
        </div>
        <div className="flex items-center gap-4">
          <span className="text-xl">Total: <strong>${basket.total}</strong></span>
          {basket.items.length > 0 && <Link className="btn-primary" to="/checkout">Checkout →</Link>}
        </div>
      </div>
    </section>
  );
}
