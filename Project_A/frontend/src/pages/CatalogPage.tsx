import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { coverStyle } from "../cover";
import { useAppStore } from "../store";

export default function CatalogPage() {
  const { publications, loadPublications } = useAppStore();
  const [search, setSearch] = useState("");

  useEffect(() => {
    loadPublications();
  }, [loadPublications]);

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    loadPublications(search);
  };

  return (
    <section>
      <div className="mb-8 rounded-xl bg-gradient-to-r from-shelf-dark to-shelf-primary p-8 text-white shadow md:p-12">
        <h1 className="text-4xl font-bold">Catalog</h1>
        <p className="mb-6 mt-2 text-lg text-white/90">Find a book and order it in a few clicks.</p>
        <form className="flex max-w-xl gap-2" onSubmit={submit}>
          <input className="input text-slate-900" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search by title" />
          <button className="btn-accent" type="submit">Search</button>
        </form>
      </div>

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {publications.map((publication) => (
          <Link
            className="card block p-4 transition hover:-translate-y-1 hover:border-shelf-primary hover:shadow-lg"
            key={publication.id}
            to={`/publications/${publication.id}`}
          >
            <div className="cover h-40 text-5xl" style={coverStyle(publication.id)}>
              {publication.name[0]}
            </div>
            {publication.category && <span className="badge mt-4">{publication.category.title}</span>}
            <h2 className="mt-2 text-lg font-semibold">{publication.name}</h2>
            <p className="text-sm text-slate-500">{publication.writer}</p>
            <div className="mt-4 flex items-center justify-between">
              <span className="text-lg font-semibold">${publication.cost}</span>
              <span className="btn-primary px-3 py-1 text-sm">Details</span>
            </div>
          </Link>
        ))}
      </div>
      {publications.length === 0 && <p className="text-slate-500">No books found.</p>}
    </section>
  );
}
