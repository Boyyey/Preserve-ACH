import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        achomi: {
          sand: "#f5efe3",
          clay: "#c4703f",
          ocean: "#2e6f8e",
          ink: "#1f2933",
        },
      },
    },
  },
  plugins: [],
};
export default config;
