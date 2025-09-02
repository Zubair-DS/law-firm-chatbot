/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ['class'],
  content: [
    './pages/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './app/**/*.{ts,tsx}',
    './src/**/*.{ts,tsx}',
  ],
  theme: {
    container: {
      center: true,
      padding: '2rem',
      screens: { '2xl': '1400px' },
    },
    extend: {
      colors: {
        'legal-primary': '#1e40af',
        'legal-primary-dark': '#1e3a8a',
        'legal-primary-light': '#3b82f6',
        'legal-secondary': '#1e3a8a',
        'legal-secondary-light': '#3730a3',
        'legal-accent': '#d97706',
        'legal-accent-light': '#f59e0b',
        'legal-accent-dark': '#b45309',
        'legal-success': '#059669',
        'legal-warning': '#d97706',
        'legal-error': '#dc2626',
        'legal-bg-primary': '#ffffff',
        'legal-bg-secondary': '#f8fafc',
        'legal-bg-tertiary': '#f1f5f9',
        'legal-text-primary': '#1f2937',
        'legal-text-secondary': '#6b7280',
        'legal-text-light': '#9ca3af',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui'],
        serif: ['Playfair Display', 'ui-serif', 'Georgia'],
      },
      keyframes: {
        recording: {
          '0%': { transform: 'scale(1)', opacity: '1' },
          '50%': { transform: 'scale(1.1)', opacity: '0.7' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
      },
      animation: {
        recording: 'recording 1.5s ease-in-out infinite',
      },
    },
  },
  plugins: [],
};
