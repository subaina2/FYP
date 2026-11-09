import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const ThemeProvider = ({ children }) => {
  // Default to true (Dark Theme per user requirement)
  const [isDark, setIsDark] = useState(() => {
    const saved = localStorage.getItem('sentra_theme');
    if (saved !== null) {
      return saved === 'dark';
    }
    return true; // Default dark theme
  });

  useEffect(() => {
    localStorage.setItem('sentra_theme', isDark ? 'dark' : 'light');
    if (isDark) {
      document.body.style.backgroundColor = '#080c16';
      document.body.style.color = '#f8fafc';
    } else {
      document.body.style.backgroundColor = '#f8fafc';
      document.body.style.color = '#0f172a';
    }
  }, [isDark]);

  const toggleTheme = () => {
    setIsDark((prev) => !prev);
  };

  const theme = {
    isDark,
    bg: isDark ? '#080c16' : '#f8fafc',
    cardBg: isDark ? '#0d1527' : '#ffffff',
    cardInner: isDark ? '#090e1a' : '#fafbfc',
    border: isDark ? '#1e293b' : '#e2e8f0',
    borderDashed: isDark ? '#334155' : '#cbd5e1',
    textPrimary: isDark ? '#f8fafc' : '#0f172a',
    textSecondary: isDark ? '#94a3b8' : '#64748b',
    textMuted: isDark ? '#64748b' : '#94a3b8',
    headerBg: isDark ? '#080c16' : '#f8fafc',
    headerBorder: isDark ? '#1e293b' : '#e2e8f0',
    accent: '#2563EB',
    accentHover: '#1d4ed8'
  };

  return (
    <ThemeContext.Provider value={{ isDark, toggleTheme, theme }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => useContext(ThemeContext);

