import type { CSSProperties } from "react";

// The cover colour depends on the book id, like on the Django pages.
export function coverStyle(id: number): CSSProperties {
  return { background: `linear-gradient(135deg, hsl(${id * 67}, 35%, 50%), #1e3a34)` };
}
