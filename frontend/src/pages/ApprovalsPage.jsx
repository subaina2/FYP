import React, { useState } from 'react';
import { useTheme } from '../context/ThemeContext';
import {
  IconApprovalsShield,
  IconDocument
} from '../components/common/Icons';

export const ApprovalsPage = () => {
  const { theme, isDark } = useTheme();
  // Empty data list per user request (no demo data)
  const [decisions, setDecisions] = useState([]);

  return (
    <div style={{
      maxWidth: '1280px',
      margin: '0 auto',
      padding: '2rem',
      backgroundColor: theme.bg,
      minHeight: 'calc(100vh - 60px)',
      transition: 'background-color 0.2s ease'
    }}>
      {/* 1. Header (Matches Image 5) */}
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
            GOVERNANCE
          </div>
          <h1 style={{
            fontSize: '2rem',
            fontWeight: '800',
            color: theme.textPrimary,
            margin: 0,
            letterSpacing: '-0.02em'
          }}>
            Approvals &amp; audit
          </h1>
          <p style={{ fontSize: '0.92rem', color: theme.textSecondary, margin: '0.35rem 0 0' }}>
            An immutable record of every analyst decision.
          </p>
        </div>

        {/* Top-Right "Export log" Button */}
        <button
          onClick={() => alert('Audit log exported to CSV / JSON format.')}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.6rem 1.15rem',
            borderRadius: '8px',
            border: `1px solid ${theme.border}`,
            backgroundColor: theme.cardBg,
            color: theme.textPrimary,
            fontSize: '0.875rem',
            fontWeight: '600',
            cursor: 'pointer',
            boxShadow: isDark ? 'none' : '0 1px 2px rgba(0, 0, 0, 0.05)',
            transition: 'all 0.15s ease'
          }}
        >
          <IconDocument size={16} color={theme.textPrimary} />
          <span>Export log</span>
        </button>
      </div>

      {/* 2. Main Approvals Table Card (Matches Image 5) */}
      <div style={{
        backgroundColor: theme.cardBg,
        border: `1px solid ${theme.border}`,
        borderRadius: '16px',
        overflow: 'hidden',
        boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
        transition: 'all 0.2s ease'
      }}>
        {/* Governance Banner: "Human-in-the-loop by design" */}
        <div style={{
          padding: '1.25rem 2rem',
          borderBottom: `1px solid ${theme.border}`,
          backgroundColor: isDark ? '#0b1322' : '#fcfdfe',
          display: 'flex',
          alignItems: 'center',
          gap: '1rem'
        }}>
          <div style={{
            width: '36px',
            height: '36px',
            borderRadius: '10px',
            backgroundColor: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#3b82f6',
            flexShrink: 0
          }}>
            <IconApprovalsShield size={18} color="#3b82f6" />
          </div>
          <div>
            <div style={{ fontSize: '0.9rem', fontWeight: '700', color: theme.textPrimary }}>
              Human-in-the-loop by design
            </div>
            <div style={{ fontSize: '0.8rem', color: theme.textSecondary, marginTop: '0.15rem' }}>
              Sentra recommends. Your team decides. Every response is attributable and auditable.
            </div>
          </div>
        </div>

        {/* Clean Empty State or Records Table */}
        {decisions.length > 0 ? (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
            <thead>
              <tr style={{
                borderBottom: `1px solid ${theme.border}`,
                backgroundColor: theme.cardInner,
                color: theme.textSecondary,
                textAlign: 'left'
              }}>
                <th style={{ padding: '0.85rem 2rem', fontWeight: '600' }}>TIME</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '600' }}>INCIDENT</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '600' }}>RECOMMENDED ACTION</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '600' }}>DECISION</th>
                <th style={{ padding: '0.85rem 2rem', fontWeight: '600' }}>ANALYST</th>
              </tr>
            </thead>
            <tbody>
              {decisions.map((row, idx) => (
                <tr key={idx} style={{ borderBottom: `1px solid ${isDark ? '#1e293b' : '#f1f5f9'}` }}>
                  <td style={{ padding: '1rem 2rem', color: theme.textSecondary }}>{row.time}</td>
                  <td style={{ padding: '1rem 1.5rem', color: '#3b82f6', fontWeight: '600' }}>{row.incident}</td>
                  <td style={{ padding: '1rem 1.5rem', color: theme.textPrimary }}>{row.action}</td>
                  <td style={{ padding: '1rem 1.5rem' }}>{row.decision}</td>
                  <td style={{ padding: '1rem 2rem', color: theme.textPrimary }}>{row.analyst}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div style={{
            padding: '4rem 2rem',
            textAlign: 'center',
            backgroundColor: theme.cardInner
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
              <IconApprovalsShield size={20} color="#3b82f6" />
            </div>
            <h4 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: '0 0 0.4rem 0' }}>
              No decisions pending approval
            </h4>
            <p style={{ fontSize: '0.82rem', color: theme.textSecondary, margin: 0, maxWidth: '440px', display: 'inline-block' }}>
              When high-risk containment actions (e.g. host isolation or IP blocking) are suggested by SENTRA, they will appear here for analyst review.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
