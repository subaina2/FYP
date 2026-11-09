import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';
import { IconMoon, IconSun } from '../common/Icons';

export const TopHeader = ({ breadcrumb = 'Dashboard' }) => {
  const { user } = useAuth();
  const { isDark, toggleTheme, theme } = useTheme();

  return (
    <header style={{
      height: '60px',
      backgroundColor: theme.headerBg,
      borderBottom: `1px solid ${theme.headerBorder}`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 2rem',
      position: 'sticky',
      top: 0,
      zIndex: 50,
      transition: 'background-color 0.2s ease, border-color 0.2s ease'
    }}>
      {/* Left Breadcrumb: Sentra > [Page] */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
        <span style={{ color: theme.textMuted }}>Sentra</span>
        <span style={{ color: theme.textMuted }}>&gt;</span>
        <span style={{ color: theme.textPrimary, fontWeight: '600' }}>{breadcrumb}</span>
      </div>

      {/* Right Tools & Status */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
        {/* Systems Operational Indicator */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.45rem',
          fontSize: '0.75rem',
          color: theme.textSecondary,
          fontWeight: '500'
        }}>
          <span style={{
            width: '6px',
            height: '6px',
            borderRadius: '50%',
            background: '#10b981',
            boxShadow: '0 0 6px #10b981'
          }} />
          Systems operational
        </div>

        {/* Theme Toggle Button (Moon in light mode, Sun in dark mode) */}
        <button
          onClick={toggleTheme}
          style={{
            background: isDark ? '#1e293b' : '#f1f5f9',
            border: `1px solid ${theme.border}`,
            color: isDark ? '#f59e0b' : '#64748b',
            cursor: 'pointer',
            padding: '0.4rem',
            borderRadius: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transition: 'all 0.15s ease'
          }}
          title={isDark ? "Switch to light theme" : "Switch to dark theme"}
        >
          {isDark ? <IconSun size={16} color="#f59e0b" /> : <IconMoon size={16} color="#64748b" />}
        </button>

        {/* User Avatar Circle */}
        <div style={{
          width: '32px',
          height: '32px',
          borderRadius: '8px',
          background: isDark ? '#1e293b' : '#0f172a',
          border: isDark ? '1px solid #334155' : 'none',
          color: '#ffffff',
          fontSize: '0.75rem',
          fontWeight: '700',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          {user?.initials || 'AN'}
        </div>
      </div>
    </header>
  );
};
