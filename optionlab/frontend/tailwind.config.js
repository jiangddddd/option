/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: "#080b12",
        panel: "#0d1320",
        border: "#1f2937",
        accent: "#22d3ee"
      }
    }
  },
  plugins: []
};
