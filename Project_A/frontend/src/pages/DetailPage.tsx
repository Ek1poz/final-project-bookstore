import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../api";
import { coverStyle } from "../cover";
import { useAppStore } from "../store";
import type { Publication } from "../types";

export default function DetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const addToBasket = useAppStore((state) => state.addToBasket);
  const [publication, setPublication] = useState<Publication>();
  const [quantity, setQuantity] = useState(1);

  useEffect(() => {
    api.get(`/publications/${id}/`).then((response) => setPublication(response.data));
  }, [id]);

  if (!publication) return <p>Loading...</p>;

  const add = async () => {
    await addToBasket(publication.id, quantity);
    navigate("/basket");
  };

  return (
    <>
      <Link className="mb-4 inline-block text-shelf-primary underline" to="/">← Back to catalog</Link>
      <article className="card grid gap-8 md:grid-cols-3">
        <div className="cover h-80 text-8xl" style={coverStyle(publication.id)}>
          {publication.name[0]}
        </div>
        <div className="md:col-span-2">
          {publication.category && <span className="badge">{publication.category.title}</span>}
          <h1 className="mt-2 text-4xl font-bold">{publication.name}</h1>
          <p className="mt-2 text-slate-500">{publication.writer}</p>
          <p className="mt-4">{publication.synopsis}</p>
          <p className="mt-6 text-4xl font-semibold">${publication.cost}</p>
          <div className="mt-6 flex gap-2">
            <input className="input w-24" type="number" min="1" value={quantity} onChange={(event) => setQuantity(Number(event.target.value))} />
            <button className="btn-primary" onClick={add}>Add to basket</button>
          </div>
        </div>
      </article>
    </>
  );
}
