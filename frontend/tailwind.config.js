/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          light: '#C4B5FD',
          DEFAULT: '#8B5CF6',
          dark: '#6D28D9',
        },
        accent: '#A78BFA',
        background: '#F3E8FF',
      },
      backgroundImage: {
        'hero-pattern': "url('/banner.jpg')",
      },
    },
  },
  plugins: [],
};
