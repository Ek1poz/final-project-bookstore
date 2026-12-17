export type Publication = {
  id: number;
  name: string;
  writer: string;
  cost: string;
  synopsis: string;
  stock_hint: number;
  category?: { id: number; title: string; slug: string };
};

export type BasketItem = {
  publication: Publication;
  quantity: number;
  price: string;
  total: string;
};

export type Basket = {
  items: BasketItem[];
  total: string;
};

export type Purchase = {
  id: number;
  recipient: string;
  email: string;
  state: string;
  reference: string;
  payment_reference: string;
  created: string;
};
