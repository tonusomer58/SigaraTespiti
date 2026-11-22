/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        soc: {
          bg: "#080d1a",
          header: "#0b1326",
          panel: "#0f172a",
          card: "#131e36",
          border: "#1e3358",
          cyan: "#00e5ff",
        },
      },
    },
  },
  plugins: [],
};
