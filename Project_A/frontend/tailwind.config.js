/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      // Same palette as the Django pages (shop/static/shop/css/site.css)
      colors: {
        shelf: {
          bg: "#edf3ee",
          dark: "#1e3a34",
          primary: "#2f6b5a",
          "primary-dark": "#24594a",
          accent: "#e0b04a",
          border: "#cfdcd3",
        },
      },
    },
  },
  plugins: [],
};
