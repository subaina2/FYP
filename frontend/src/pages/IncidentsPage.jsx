import React from 'react';
import { useTheme } from '../context/ThemeContext';
import { IconIncidentTriangle } from '../components/common/Icons';

export const IncidentsPage = ({ incidents = [] }) => {
  const { theme, isDark } = useTheme();
  const hasIncidents = incidents && incidents.length > 0;

  return (
    <div style={{
      maxWidth: '1280px',
      margin: '0 auto',
      padding: '2rem',
      backgroundColor: theme.bg,
      minHeight: 'calc(100vh - 60px)',
      transition: 'background-color 0.2s ease'
    }}>
      {/* 1. Header */}
      <div style={{ marginBottom: '2rem' }}>
        <div style={{
          fontSize: '0.72rem',
          fontWeight: '700',
          color: theme.accent,
          letterSpacing: '0.08em',
          textTransform: 'uppercase',
          marginBottom: '0.4rem'
        }}>
          CORRELATION
        </div>
        <h1 style={{
          fontSize: '2rem',
          fontWeight: '800',
          color: theme.textPrimary,
          margin: 0,
          letterSpacing: '-0.02em'
        }}>
          Multi-stage incidents
        </h1>
        <p style={{ fontSize: '0.92rem', color: theme.textSecondary, margin: '0.35rem 0 0' }}>
          NetworkX temporal graph correlation reconstructing complete attack stories from raw telemetry.
        </p>
      </div>

      {/* 2. Attack Chain Canvas Showcase */}
      <div style={{
        backgroundColor: theme.cardBg,
        border: `1px solid ${theme.border}`,
        borderRadius: '16px',
        padding: '2rem',
        boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
        marginBottom: '2rem',
        transition: 'all 0.2s ease'
      }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1.5rem',
          borderBottom: `1px solid ${isDark ? '#1e293b' : '#f1f5f9'}`,
          paddingBottom: '1rem'
        }}>
          <div>
            <span style={{
              fontSize: '0.75rem',
              fontWeight: '700',
              color: '#3b82f6',
              textTransform: 'uppercase',
              letterSpacing: '0.05em'
            }}>
              INCIDENT GRAPH VISUALIZER
            </span>
            <h3 style={{ fontSize: '1.1rem', fontWeight: '700', color: theme.textPrimary, margin: '0.25rem 0 0' }}>
              Temporal Attack Path Reconstruction
            </h3>
          </div>

          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.35rem 0.75rem',
            borderRadius: '9999px',
            backgroundColor: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
            color: isDark ? '#93c5fd' : '#1d4ed8',
            fontSize: '0.78rem',
            fontWeight: '600'
          }}>
            <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#3b82f6' }} />
            Sliding Window: 15 min
          </div>
        </div>

        {/* 4 Interactive Stages (Recon, Access, Exploit, Exfil) */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: '1rem',
          position: 'relative'
        }}>
          {[
            { step: '01', title: 'Reconnaissance', tag: 'RECON', desc: 'Port scanning & host discovery', icon: '🔍' },
            { step: '02', title: 'Initial Access', tag: 'ACCESS', desc: 'SSH / PAM brute force logins', icon: '🔑' },
            { step: '03', title: 'Exploit Execution', tag: 'EXPLOIT', desc: 'SQL injection & privilege escalation', icon: '⚡' },
            { step: '04', title: 'Data Exfiltration', tag: 'EXFIL', desc: 'Large outbound transfer over C2', icon: '📤' }
          ].map((stage, idx) => (
            <div
              key={idx}
              style={{
                backgroundColor: theme.cardInner,
                border: `1px solid ${theme.border}`,
                borderRadius: '12px',
                padding: '1.25rem',
                position: 'relative',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between'
              }}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                  <span style={{ fontSize: '0.75rem', fontWeight: '800', color: theme.textMuted }}>{stage.step}</span>
                  <span style={{
                    fontSize: '0.65rem',
                    fontWeight: '700',
                    color: '#3b82f6',
                    backgroundColor: isDark ? 'rgba(37, 99, 235, 0.25)' : '#eff6ff',
                    padding: '0.15rem 0.45rem',
                    borderRadius: '4px'
                  }}>
                    {stage.tag}
                  </span>
                </div>
                <div style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>{stage.icon}</div>
                <div style={{ fontSize: '0.9rem', fontWeight: '700', color: theme.textPrimary }}>{stage.title}</div>
                <div style={{ fontSize: '0.78rem', color: theme.textSecondary, marginTop: '0.25rem', lineHeight: 1.4 }}>
                  {stage.desc}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 3. Incidents Table / Clean Empty State */}
      <div style={{
        backgroundColor: theme.cardBg,
        border: `1px solid ${theme.border}`,
        borderRadius: '16px',
        padding: '2rem',
        boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
        transition: 'all 0.2s ease'
      }}>
        <div style={{ marginBottom: '1.5rem' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: 0 }}>
            Incident Records
          </h3>
          <p style={{ fontSize: '0.8rem', color: theme.textSecondary, margin: '0.2rem 0 0' }}>
            Connected clusters of suspicious security telemetry.
          </p>
        </div>

        {hasIncidents ? (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ borderBottom: `1px solid ${theme.border}`, color: theme.textSecondary, textAlign: 'left' }}>
                <th style={{ padding: '0.75rem' }}>INCIDENT</th>
                <th style={{ padding: '0.75rem' }}>TARGET</th>
                <th style={{ padding: '0.75rem' }}>ATTACK STAGES</th>
                <th style={{ padding: '0.75rem' }}>CONFIDENCE</th>
                <th style={{ padding: '0.75rem' }}>STATUS</th>
              </tr>
            </thead>
            <tbody>
              {incidents.map((inc, i) => (
                <tr key={i} style={{ borderBottom: `1px solid ${isDark ? '#1e293b' : '#f1f5f9'}` }}>
                  <td style={{ padding: '0.75rem', fontWeight: '600', color: '#3b82f6' }}>{inc.id}</td>
                  <td style={{ padding: '0.75rem', color: theme.textPrimary }}>{inc.target}</td>
                  <td style={{ padding: '0.75rem', color: theme.textSecondary }}>{inc.stages}</td>
                  <td style={{ padding: '0.75rem', color: theme.textPrimary }}>{inc.confidence}</td>
                  <td style={{ padding: '0.75rem' }}>
                    <span style={{
                      padding: '0.2rem 0.5rem',
                      borderRadius: '4px',
                      backgroundColor: isDark ? 'rgba(239, 68, 68, 0.2)' : '#fef2f2',
                      color: isDark ? '#f87171' : '#b91c1c',
                      fontSize: '0.75rem',
                      fontWeight: '600'
                    }}>
                      {inc.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div style={{
            padding: '3rem 2rem',
            textAlign: 'center',
            backgroundColor: theme.cardInner,
            borderRadius: '12px',
            border: `1px dashed ${theme.borderDashed}`
          }}>
            <div style={{
              width: '44px',
              height: '44px',
              borderRadius: '10px',
              backgroundColor: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: '1rem',
              color: '#3b82f6'
            }}>
              <IconIncidentTriangle size={20} color="#3b82f6" />
            </div>
            <h4 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: '0 0 0.4rem 0' }}>
              No active incidents correlated
            </h4>
            <p style={{ fontSize: '0.82rem', color: theme.textSecondary, margin: 0, maxWidth: '480px', display: 'inline-block' }}>
              Upload network flows or ingest CAM-LDS scenarios to populate real-time incident correlation graphs.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
