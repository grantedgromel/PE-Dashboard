/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          50: '#f0f3ff',
          100: '#e0e7ff',
          200: '#c7d2fe',
          600: '#1e3a5f',
          700: '#152d4a',
          800: '#0f2035',
          900: '#0a1628',
        },
      },
    },
  },
  plugins: [],
}
