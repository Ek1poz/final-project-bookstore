import { create } from "zustand";
import api from "./api";
import type { Basket, Publication } from "./types";

type AppStore = {
  username: string;
  publications: Publication[];
  basket: Basket;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  loadPublications: (search?: string) => Promise<void>;
  loadBasket: () => Promise<void>;
  addToBasket: (publicationId: number, quantity: number) => Promise<void>;
};

export const useAppStore = create<AppStore>((set) => ({
  username: localStorage.getItem("username") ?? "",
  publications: [],
  basket: { items: [], total: "0.00" },

  login: async (username, password) => {
    const response = await api.post("/auth/token/", { username, password });
    localStorage.setItem("access_token", response.data.access);
    localStorage.setItem("refresh_token", response.data.refresh);
    localStorage.setItem("username", username);
    set({ username });
  },

  logout: () => {
    localStorage.clear();
    set({ username: "" });
  },

  loadPublications: async (search = "") => {
    const response = await api.get("/publications/", { params: { search } });
    set({ publications: response.data.results });
  },

  loadBasket: async () => {
    const response = await api.get("/basket/");
    set({ basket: response.data });
  },

  addToBasket: async (publicationId, quantity) => {
    const response = await api.post("/basket/add/", {
      publication_id: publicationId,
      quantity,
    });
    set({ basket: response.data });
  },
}));
