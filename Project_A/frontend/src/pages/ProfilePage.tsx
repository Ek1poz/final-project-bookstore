import { useEffect, useState } from "react";
import api from "../api";
import type { Purchase } from "../types";

type Profile = {
  username: string;
  email: string;
  purchases: Purchase[];
};

export default function ProfilePage() {
  const [profile, setProfile] = useState<Profile>();

  useEffect(() => {
    api.get("/auth/profile/").then((response) => setProfile(response.data));
  }, []);

  if (!profile) return <p>Loading profile...</p>;

  return (
    <section>
      <h1 className="mb-6 text-3xl font-bold">Personal account</h1>
      <article className="card mb-8">
        <p><strong>Username:</strong> {profile.username}</p>
        <p><strong>Email:</strong> {profile.email || "Not provided"}</p>
      </article>
      <h2 className="mb-4 text-2xl font-bold">Purchases</h2>
      {profile.purchases.map((purchase) => (
        <article className="card mb-3" key={purchase.id}>
          <p><strong>{purchase.reference}</strong></p>
          <p>State: {purchase.state}</p>
          <p>Created: {new Date(purchase.created).toLocaleString()}</p>
        </article>
      ))}
      {profile.purchases.length === 0 && <p className="text-slate-500">No purchases yet.</p>}
    </section>
  );
}
