/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        'inter': ['Inter', 'sans-serif'],
        'code': ['Fira Code', 'monospace'],
      },
      colors: {
        primary: {
          midnight: '#0a0e1a',
          dark: '#0f172a',
          navy: '#1e293b',
          slate: '#334155',
        },
        accent: {
          electric: '#00d4ff',
          blue: '#0ea5e9',
          purple: '#8b5cf6',
          neon: '#39ff14',
        },
        tech: {
          gray: '#64748b',
          silver: '#94a3b8',
          light: '#f1f5f9',
        }
      },
      animation: {
        'fade-in-up': 'fadeInUp 0.6s ease-out',
        'floating': 'floating 3s ease-in-out infinite',
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'gradient': 'gradient 8s linear infinite',
      },
      keyframes: {
        fadeInUp: {
          '0%': { opacity: '0', transform: 'translateY(30px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        floating: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        },
        gradient: {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        }
      },
      backdropBlur: {
        xs: '2px',
      },
      boxShadow: {
        'glow': '0 0 20px rgba(0, 212, 255, 0.3)',
        'glow-lg': '0 0 40px rgba(0, 212, 255, 0.4)',
        'purple-glow': '0 0 20px rgba(139, 92, 246, 0.3)',
      }
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
  ],
}