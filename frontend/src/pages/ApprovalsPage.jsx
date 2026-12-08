import React, { useState, useEffect } from 'react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { getPendingActions, getAuditLog, decideAction } from '../services/api';
import {
  IconApprovalsShield,
  IconDocument,
  IconCheck,
  IconX
} from '../components/common/Icons';

export const ApprovalsPage = () => {
  const { theme, isDark } = useTheme();
  const { user } = useAuth();
  const [pendingActions, setPendingActions] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState('');

  const loadData = async () => {
    try {
      setLoading(true);
      const [pending, logs] = await Promise.all([
        getPendingActions(),
        getAuditLog()
      ]);
      setPendingActions(pending);
      setAuditLogs(logs);
    } catch (err) {
      console.error('Failed to load approvals data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDecision = async (incidentId, decision) => {
    try {
      await decideAction({
        incidentId,
        decision,
        notes: `Decision recorded from Approvals Console.`,
        analystName: user?.name || 'Security Analyst',
        analystEmail: user?.email || 'analyst@sentra.ai'
      });
      setFeedback(`Incident ${incidentId} marked as ${decision}. Audit record updated.`);
      setTimeout(() => setFeedback(''), 4000);
      loadData();
    } catch (err) {
      alert('Error submitting decision: ' + (err.response?.data?.detail || err.message));
    }
  };

  const exportAuditLog = () => {
    if (auditLogs.length === 0) {
      alert('Audit log is currently empty. No records to export.');
      return;
    }

    const headers = ['Action ID', 'Incident ID', 'Recommended Action', 'Decision', 'Analyst Name', 'Timestamp'];
    const rows = auditLogs.map(l => [
      l.action_id,
      l.incident_id,
      `"${l.recommended_action.replace(/"/g, '""')}"`,
      l.decision,
      `"${l.analyst_name}"`,
      l.timestamp
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map(e => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `SENTRA_Audit_Log_${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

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
            An immutable record of every analyst decision. AI proposes, human decides.
          </p>
        </div>

        {/* Top-Right "Export log" Button */}
        <button
          onClick={exportAuditLog}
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
          <span>Export log ({auditLogs.length})</span>
        </button>
      </div>

      {feedback && (
        <div style={{
          padding: '0.75rem 1.25rem',
          marginBottom: '1.5rem',
          borderRadius: '8px',
          backgroundColor: isDark ? 'rgba(34, 197, 94, 0.15)' : '#f0fdf4',
          border: '1px solid rgba(34, 197, 94, 0.3)',
          color: '#22c55e',
          fontSize: '0.875rem',
          fontWeight: '600'
        }}>
          ✓ {feedback}
        </div>
      )}

      {/* 2. Pending Actions Queue (If any) */}
      {pendingActions.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <div style={{
            fontSize: '0.82rem',
            fontWeight: '700',
            color: '#f59e0b',
            textTransform: 'uppercase',
            letterSpacing: '0.05em',
            marginBottom: '0.75rem'
          }}>
            Awaiting Your Approval ({pendingActions.length})
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))', gap: '1rem' }}>
            {pendingActions.map((inc) => (
              <div
                key={inc.incident_id}
                style={{
                  backgroundColor: theme.cardBg,
                  border: `1px solid ${isDark ? 'rgba(245, 158, 11, 0.3)' : '#fde68a'}`,
                  borderRadius: '12px',
                  padding: '1.25rem',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between'
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.4rem' }}>
                    <span style={{ fontSize: '0.8rem', fontWeight: '800', color: '#3b82f6' }}>{inc.incident_id}</span>
                    <span style={{
                      fontSize: '0.68rem',
                      fontWeight: '700',
                      padding: '0.15rem 0.45rem',
                      borderRadius: '4px',
                      backgroundColor: isDark ? 'rgba(239, 68, 68, 0.2)' : '#fef2f2',
                      color: '#ef4444'
                    }}>
                      {inc.severity}
                    </span>
                  </div>

                  <div style={{ fontSize: '0.92rem', fontWeight: '700', color: theme.textPrimary, marginBottom: '0.35rem' }}>
                    {inc.title}
                  </div>

                  <div style={{ fontSize: '0.82rem', color: theme.textSecondary, marginBottom: '1rem', lineHeight: 1.4 }}>
                    Proposed: <strong style={{ color: theme.textPrimary }}>{inc.recommended_action}</strong>
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button
                    onClick={() => handleDecision(inc.incident_id, 'APPROVED')}
                    style={{
                      flex: 1,
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '0.4rem',
                      padding: '0.5rem',
                      borderRadius: '6px',
                      border: 'none',
                      backgroundColor: '#22c55e',
                      color: '#ffffff',
                      fontSize: '0.8rem',
                      fontWeight: '700',
                      cursor: 'pointer'
                    }}
                  >
                    <IconCheck size={14} color="#ffffff" />
                    Approve
                  </button>

                  <button
                    onClick={() => handleDecision(inc.incident_id, 'REJECTED')}
                    style={{
                      flex: 1,
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '0.4rem',
                      padding: '0.5rem',
                      borderRadius: '6px',
                      border: `1px solid ${theme.border}`,
                      backgroundColor: theme.cardBg,
                      color: '#ef4444',
                      fontSize: '0.8rem',
                      fontWeight: '700',
                      cursor: 'pointer'
                    }}
                  >
                    <IconX size={14} color="#ef4444" />
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 3. Immutable Audit Trail Table Card */}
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
            color: '#3b82f6'
          }}>
            <IconApprovalsShield size={20} color="#3b82f6" />
          </div>
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: 0 }}>
              Human-in-the-loop by design
            </h3>
            <p style={{ fontSize: '0.82rem', color: theme.textSecondary, margin: '0.2rem 0 0' }}>
              Every remediation action requires explicit analyst sign-off before execution.
            </p>
          </div>
        </div>

        {/* Table / Empty State */}
        {auditLogs.length > 0 ? (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{
                borderBottom: `1px solid ${theme.border}`,
                color: theme.textSecondary,
                textAlign: 'left',
                backgroundColor: isDark ? '#080c16' : '#f8fafc'
              }}>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '700', fontSize: '0.75rem' }}>TIME</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '700', fontSize: '0.75rem' }}>INCIDENT</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '700', fontSize: '0.75rem' }}>RECOMMENDED ACTION</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '700', fontSize: '0.75rem' }}>DECISION</th>
                <th style={{ padding: '0.85rem 1.5rem', fontWeight: '700', fontSize: '0.75rem' }}>ANALYST</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((log, idx) => (
                <tr
                  key={idx}
                  style={{
                    borderBottom: `1px solid ${isDark ? '#1e293b' : '#f1f5f9'}`,
                    transition: 'background 0.15s ease'
                  }}
                >
                  <td style={{ padding: '1rem 1.5rem', color: theme.textSecondary, fontSize: '0.82rem' }}>
                    {log.timestamp ? new Date(log.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '—'}
                  </td>
                  <td style={{ padding: '1rem 1.5rem', fontWeight: '700', color: '#3b82f6' }}>
                    {log.incident_id}
                  </td>
                  <td style={{ padding: '1rem 1.5rem', color: theme.textPrimary, fontWeight: '500' }}>
                    {log.recommended_action}
                  </td>
                  <td style={{ padding: '1rem 1.5rem' }}>
                    <span style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.35rem',
                      padding: '0.2rem 0.6rem',
                      borderRadius: '9999px',
                      fontSize: '0.72rem',
                      fontWeight: '700',
                      backgroundColor: log.decision === 'APPROVED' ? (isDark ? 'rgba(34, 197, 94, 0.2)' : '#f0fdf4') : (isDark ? 'rgba(239, 68, 68, 0.2)' : '#fef2f2'),
                      color: log.decision === 'APPROVED' ? '#22c55e' : '#ef4444'
                    }}>
                      {log.decision === 'APPROVED' ? '✓ APPROVED' : '✕ REJECTED'}
                    </span>
                  </td>
                  <td style={{ padding: '1rem 1.5rem', color: theme.textSecondary, fontSize: '0.82rem' }}>
                    {log.analyst_name}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div style={{ padding: '4rem 2rem', textAlign: 'center' }}>
            <div style={{
              width: '44px',
              height: '44px',
              borderRadius: '12px',
              backgroundColor: isDark ? 'rgba(59, 130, 246, 0.15)' : '#eff6ff',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: '1rem',
              color: '#3b82f6'
            }}>
              <IconDocument size={22} color="#3b82f6" />
            </div>
            <h4 style={{ fontSize: '1rem', fontWeight: '700', color: theme.textPrimary, margin: '0 0 0.4rem 0' }}>
              No audit entries recorded yet
            </h4>
            <p style={{ fontSize: '0.82rem', color: theme.textSecondary, margin: 0, maxWidth: '440px', display: 'inline-block' }}>
              When you approve or reject recommended mitigations in the Incidents view, an immutable audit trail will be generated here.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};
