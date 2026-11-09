import React from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import {
  IconUploadTray,
  IconDatabase,
  IconPulse,
  IconIncidentTriangle,
  IconClock,
  IconTrash
} from '../components/common/Icons';

export const DashboardPage = ({ dashboardData, onNavigateToUpload, onResetDataset }) => {
  const { user } = useAuth();
  const { theme, isDark } = useTheme();

  const userName = user?.name
    ? user.name.split(' ')[0]
    : user?.email
      ? user.email.split('@')[0].replace(/[._-]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
      : 'Analyst';

  const hasData = dashboardData && dashboardData.events_ingested > 0;

  const stats = [
    {
      title: 'Events ingested',
      value: hasData ? dashboardData.events_ingested_display : '0',
      subtext: hasData ? '+12.4% from baseline' : '0% from baseline',
      subtextColor: hasData ? '#10b981' : theme.textMuted,
      icon: IconDatabase,
      iconBg: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
      iconColor: '#3b82f6'
    },
    {
      title: 'Anomalies flagged',
      value: hasData ? dashboardData.anomalies_flagged.toLocaleString() : '0',
      subtext: hasData ? `${dashboardData.anomaly_percentage}% of events` : '0.00% of events',
      subtextColor: hasData ? '#ef4444' : theme.textMuted,
      icon: IconPulse,
      iconBg: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
      iconColor: '#3b82f6'
    },
    {
      title: 'Open incidents',
      value: hasData ? String(dashboardData.open_incidents) : '0',
      subtext: hasData ? `${dashboardData.critical_incidents} critical` : '0 critical',
      subtextColor: hasData ? '#ef4444' : theme.textMuted,
      icon: IconIncidentTriangle,
      iconBg: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
      iconColor: '#3b82f6'
    },
    {
      title: 'Awaiting approval',
      value: hasData ? String(dashboardData.awaiting_approval) : '0',
      subtext: hasData ? `${dashboardData.awaiting_approval} action required` : '0 actions required',
      subtextColor: hasData ? '#f59e0b' : theme.textMuted,
      icon: IconClock,
      iconBg: isDark ? 'rgba(245, 158, 11, 0.2)' : '#fffbeb',
      iconColor: '#f59e0b'
    }
  ];

  const attackCategories = hasData
    ? dashboardData.attack_categories
    : [
        { name: 'Brute force', count: 0, percentage: 0 },
        { name: 'Port scan', count: 0, percentage: 0 },
        { name: 'Web attack', count: 0, percentage: 0 },
        { name: 'DoS / DDoS', count: 0, percentage: 0 },
        { name: 'Botnet', count: 0, percentage: 0 },
        { name: 'Other', count: 0, percentage: 0 }
      ];

  const posture = hasData ? dashboardData.security_posture : {
    score: 100,
    status: 'System ready',
    subtext: 'No active critical threats detected.',
    critical: 0,
    high: 0,
    medium: 0
  };

  const postureScore = posture.score || 0;
  const postureColor = postureScore >= 80 ? '#10b981' : postureScore >= 50 ? '#f59e0b' : '#ef4444';

  return (
    <div style={{
      maxWidth: '1280px',
      margin: '0 auto',
      padding: '2rem',
      backgroundColor: theme.bg,
      minHeight: 'calc(100vh - 60px)',
      position: 'relative',
      transition: 'background-color 0.2s ease'
    }}>
      {/* 1. Header Overview (Matches Image 3) */}
      <div style={{
        display: 'flex',
        alignItems: 'flex-start',
        justifyContent: 'space-between',
        marginBottom: '2rem'
      }}>
        <div>
          <div style={{
            fontSize: '0.72rem',
            fontWeight: '700',
            color: theme.accent,
            letterSpacing: '0.08em',
            textTransform: 'uppercase',
            marginBottom: '0.4rem'
          }}>
            OVERVIEW
          </div>
          <h1 style={{
            fontSize: '2rem',
            fontWeight: '800',
            color: theme.textPrimary,
            margin: 0,
            letterSpacing: '-0.02em'
          }}>
            Good morning, {userName}.
          </h1>
          <p style={{ fontSize: '0.92rem', color: theme.textSecondary, margin: '0.35rem 0 0' }}>
            Here's what's happening across your network today.
          </p>
        </div>

        {/* Action Buttons: Upload Logs + Remove Dataset (if loaded) */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          {hasData && (
            <button
              onClick={onResetDataset}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.45rem',
                padding: '0.65rem 1rem',
                borderRadius: '8px',
                border: `1px solid ${isDark ? '#334155' : '#cbd5e1'}`,
                background: isDark ? '#1e293b' : '#ffffff',
                color: isDark ? '#f87171' : '#b91c1c',
                fontSize: '0.85rem',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.15s ease'
              }}
              title="Remove current dataset from dashboard"
            >
              <IconTrash size={15} color={isDark ? '#f87171' : '#b91c1c'} />
              <span>Remove dataset</span>
            </button>
          )}

          <button
            onClick={onNavigateToUpload}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.65rem 1.25rem',
              borderRadius: '8px',
              border: 'none',
              background: '#2563EB',
              color: '#ffffff',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer',
              boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
              transition: 'background-color 0.15s ease'
            }}
          >
            <IconUploadTray size={16} color="#ffffff" />
            <span>{hasData ? 'Upload another' : 'Upload logs'}</span>
          </button>
        </div>
      </div>

      {/* 2. 4 Metric KPI Cards (Matches Image 3) */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gap: '1.25rem',
        marginBottom: '2rem'
      }}>
        {stats.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div
              key={idx}
              style={{
                backgroundColor: theme.cardBg,
                border: `1px solid ${theme.border}`,
                borderRadius: '12px',
                padding: '1.5rem',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
                position: 'relative',
                transition: 'all 0.2s ease'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <span style={{ fontSize: '0.82rem', fontWeight: '500', color: theme.textSecondary }}>
                  {card.title}
                </span>
                <div style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '8px',
                  backgroundColor: card.iconBg,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}>
                  <Icon size={16} color={card.iconColor} />
                </div>
              </div>

              <div style={{ marginTop: '1rem' }}>
                <div style={{
                  fontSize: '2rem',
                  fontWeight: '800',
                  color: theme.textPrimary,
                  lineHeight: 1,
                  letterSpacing: '-0.03em'
                }}>
                  {card.value}
                </div>
                <div style={{
                  fontSize: '0.75rem',
                  color: card.subtextColor,
                  marginTop: '0.5rem',
                  fontWeight: '500'
                }}>
                  {card.subtext}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* 3. Bottom Row: Attacks by category & Security posture (Matches Image 3) */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '2fr 1fr',
        gap: '1.5rem'
      }}>
        {/* Left Card: Attacks by category */}
        <div style={{
          backgroundColor: theme.cardBg,
          border: `1px solid ${theme.border}`,
          borderRadius: '12px',
          padding: '1.75rem',
          boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
          transition: 'all 0.2s ease'
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '1.75rem'
          }}>
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: 0 }}>
                Attacks by category
              </h3>
              <p style={{ fontSize: '0.8rem', color: theme.textSecondary, margin: '0.2rem 0 0' }}>
                {hasData ? `Detected across ${dashboardData.events_ingested_display} network flows` : 'Detected across the latest upload'}
              </p>
            </div>
            <div style={{
              fontSize: '0.78rem',
              color: theme.textSecondary,
              backgroundColor: isDark ? '#1e293b' : '#f1f5f9',
              padding: '0.3rem 0.65rem',
              borderRadius: '6px',
              fontWeight: '500'
            }}>
              Last 7 days ›
            </div>
          </div>

          {/* Horizontal Progress Bars */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {attackCategories.map((cat, idx) => (
              <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                <span style={{ width: '90px', fontSize: '0.8rem', color: theme.textSecondary, fontWeight: '500' }}>
                  {cat.name}
                </span>
                <div style={{
                  flex: 1,
                  height: '6px',
                  backgroundColor: isDark ? '#1e293b' : '#f1f5f9',
                  borderRadius: '3px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${cat.percentage}%`,
                    height: '100%',
                    backgroundColor: '#2563EB',
                    borderRadius: '3px',
                    transition: 'width 0.6s ease'
                  }} />
                </div>
                <span style={{ width: '38px', fontSize: '0.8rem', color: theme.textPrimary, textAlign: 'right', fontWeight: '600' }}>
                  {cat.count}
                </span>
              </div>
            ))}
          </div>

          <div style={{
            marginTop: '1.5rem',
            padding: '0.75rem',
            borderRadius: '6px',
            backgroundColor: hasData ? (isDark ? 'rgba(37, 99, 235, 0.15)' : '#eff6ff') : theme.cardInner,
            border: hasData ? `1px solid ${isDark ? '#1e40af' : '#bfdbfe'}` : `1px dashed ${theme.borderDashed}`,
            textAlign: 'center',
            fontSize: '0.78rem',
            color: hasData ? (isDark ? '#93c5fd' : '#1d4ed8') : theme.textSecondary
          }}>
            {hasData
              ? `Live inference active: ${dashboardData.anomalies_flagged} threats classified via Dual Detection Engine.`
              : 'Awaiting telemetry upload. Ingest network flows to populate classification breakdowns.'
            }
          </div>
        </div>

        {/* Right Card: Security posture */}
        <div style={{
          backgroundColor: theme.cardBg,
          border: `1px solid ${theme.border}`,
          borderRadius: '12px',
          padding: '1.75rem',
          boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          transition: 'all 0.2s ease'
        }}>
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: 0 }}>
              Security posture
            </h3>
            <p style={{ fontSize: '0.8rem', color: theme.textSecondary, margin: '0.2rem 0 0' }}>
              Based on current findings
            </p>
          </div>

          {/* Circular Score Gauge */}
          <div style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '1.5rem 0'
          }}>
            <div style={{
              width: '120px',
              height: '120px',
              borderRadius: '50%',
              border: `10px solid ${isDark ? '#1e293b' : '#f1f5f9'}`,
              borderTopColor: postureColor,
              borderRightColor: postureColor,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              transition: 'border-color 0.4s ease'
            }}>
              <span style={{ fontSize: '1.75rem', fontWeight: '800', color: theme.textPrimary, lineHeight: 1 }}>
                {postureScore}
              </span>
              <span style={{ fontSize: '0.65rem', color: theme.textMuted, fontWeight: '600' }}>
                / 100
              </span>
            </div>

            <div style={{ marginTop: '1rem', textAlign: 'center' }}>
              <div style={{ fontSize: '0.875rem', fontWeight: '700', color: postureColor }}>
                {posture.status}
              </div>
              <div style={{ fontSize: '0.75rem', color: theme.textSecondary, marginTop: '0.2rem' }}>
                {posture.subtext}
              </div>
            </div>
          </div>

          {/* Severity Legend */}
          <div style={{
            display: 'flex',
            justifyContent: 'center',
            gap: '1rem',
            paddingTop: '1rem',
            borderTop: `1px solid ${isDark ? '#1e293b' : '#f1f5f9'}`,
            fontSize: '0.75rem',
            color: theme.textSecondary
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#ef4444' }} />
              Critical {posture.critical}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#f59e0b' }} />
              High {posture.high}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#3b82f6' }} />
              Medium {posture.medium}
            </div>
          </div>
        </div>
      </div>

      {/* Floating Help Button (?) at bottom right (Matches Image 3) */}
      <button
        style={{
          position: 'fixed',
          bottom: '1.5rem',
          right: '1.5rem',
          width: '36px',
          height: '36px',
          borderRadius: '50%',
          backgroundColor: isDark ? '#1e293b' : '#0f172a',
          color: '#ffffff',
          border: isDark ? '1px solid #334155' : 'none',
          fontSize: '0.9rem',
          fontWeight: '700',
          cursor: 'pointer',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.3)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}
        title="Help & Documentation"
      >
        ?
      </button>
    </div>
  );
};
