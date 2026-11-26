export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "monospace"],
      },
      colors: {
        forest: {
          50: "#ECFDF5",
          100: "#D1FAE5",
          600: "#166534",
          700: "#14532D",
          800: "#113D27",
          900: "#0F291E",
          950: "#091A13",
        },
      },
      boxShadow: {
        card: "0 1px 3px 0 rgba(15, 41, 30, 0.06), 0 1px 2px -1px rgba(15, 41, 30, 0.04)",
        elevated: "0 10px 25px -5px rgba(15, 41, 30, 0.08), 0 4px 10px -6px rgba(15, 41, 30, 0.04)",
      },
    },
  },
  plugins: [],
};
