import React, { useState, useEffect } from 'react';
import { useTheme } from '../context/ThemeContext';
import { useAuth } from '../context/AuthContext';
import { getIncidents, decideAction } from '../services/api';
import { IconIncidentTriangle, IconCheck, IconX } from '../components/common/Icons';

export const IncidentsPage = () => {
  const { theme, isDark } = useTheme();
  const { user } = useAuth();
  const [incidents, setIncidents] = useState([]);
  const [selectedIncident, setSelectedIncident] = useState(null);
  const [loading, setLoading] = useState(false);
  const [actionMessage, setActionMessage] = useState('');

  const fetchIncidents = async () => {
    try {
      setLoading(true);
      const data = await getIncidents();
      setIncidents(data);
      if (data.length > 0 && !selectedIncident) {
        setSelectedIncident(data[0]);
      } else if (data.length > 0 && selectedIncident) {
        const updated = data.find((i) => i.id === selectedIncident.id) || data[0];
        setSelectedIncident(updated);
      }
    } catch (err) {
      console.error('Failed to fetch incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, []);

  const handleDecision = async (decision) => {
    if (!selectedIncident) return;
    try {
      await decideAction({
        incidentId: selectedIncident.id,
        decision: decision,
        notes: `Analyst decision via Incidents console.`,
        analystName: user?.name || 'Security Analyst',
        analystEmail: user?.email || 'analyst@sentra.ai'
      });
      setActionMessage(`Action ${decision} for ${selectedIncident.id}! Logged to audit trail.`);
      setTimeout(() => setActionMessage(''), 4000);
      fetchIncidents();
    } catch (err) {
      alert('Failed to submit decision: ' + (err.response?.data?.detail || err.message));
    }
  };

  const getSeverityStyle = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return { bg: isDark ? 'rgba(239, 68, 68, 0.2)' : '#fef2f2', color: '#ef4444', border: 'rgba(239, 68, 68, 0.3)' };
      case 'HIGH':
        return { bg: isDark ? 'rgba(249, 115, 22, 0.2)' : '#fff7ed', color: '#f97316', border: 'rgba(249, 115, 22, 0.3)' };
      case 'MEDIUM':
        return { bg: isDark ? 'rgba(234, 179, 8, 0.2)' : '#fefce8', color: '#eab308', border: 'rgba(234, 179, 8, 0.3)' };
      default:
        return { bg: isDark ? 'rgba(59, 130, 246, 0.2)' : '#eff6ff', color: '#3b82f6', border: 'rgba(59, 130, 246, 0.3)' };
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'MITIGATED':
        return { text: 'MITIGATED', bg: isDark ? 'rgba(34, 197, 94, 0.2)' : '#f0fdf4', color: '#22c55e' };
      case 'REJECTED':
        return { text: 'REJECTED', bg: isDark ? 'rgba(148, 163, 184, 0.2)' : '#f1f5f9', color: '#94a3b8' };
      case 'AWAITING_APPROVAL':
        return { text: 'AWAITING APPROVAL', bg: isDark ? 'rgba(234, 179, 8, 0.2)' : '#fefce8', color: '#eab308' };
      default:
        return { text: status || 'OPEN', bg: isDark ? 'rgba(59, 130, 246, 0.2)' : '#eff6ff', color: '#3b82f6' };
    }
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
      <div style={{ marginBottom: '2rem' }}>
        <div style={{
          fontSize: '0.72rem',
          fontWeight: '700',
          color: theme.accent,
          letterSpacing: '0.08em',
          textTransform: 'uppercase',
          marginBottom: '0.4rem'
        }}>
          INCIDENTS &amp; ATTRIBUTION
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
          Correlated threat clusters with SHAP feature explainability and MITRE ATT&amp;CK mapping.
        </p>
      </div>

      {actionMessage && (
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
          ✓ {actionMessage}
        </div>
      )}

      {/* 2. Main Content Split View (Incidents List + Drill-down Details) */}
      {incidents.length === 0 ? (
        <div style={{
          backgroundColor: theme.cardBg,
          border: `1px solid ${theme.border}`,
          borderRadius: '16px',
          padding: '4rem 2rem',
          textAlign: 'center',
          boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)'
        }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: '12px',
            backgroundColor: isDark ? 'rgba(59, 130, 246, 0.2)' : '#eff6ff',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            marginBottom: '1rem',
            color: '#3b82f6'
          }}>
            <IconIncidentTriangle size={24} color="#3b82f6" />
          </div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: '700', color: theme.textPrimary, margin: '0 0 0.5rem' }}>
            No active incidents detected
          </h3>
          <p style={{ fontSize: '0.875rem', color: theme.textSecondary, margin: 0, maxWidth: '460px', display: 'inline-block' }}>
            Telemetry stream is clean or no data has been ingested. Go to "Upload logs" to analyze a CSV capture or use the sample dataset.
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem' }}>
          {/* Left Column: Incidents List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <div style={{ fontSize: '0.8rem', fontWeight: '700', color: theme.textSecondary, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Detected Incidents ({incidents.length})
            </div>

            {incidents.map((inc) => {
              const sev = getSeverityStyle(inc.severity);
              const isSelected = selectedIncident?.id === inc.id;

              return (
                <div
                  key={inc.id}
                  onClick={() => setSelectedIncident(inc)}
                  style={{
                    backgroundColor: isSelected ? (isDark ? '#131e36' : '#eff6ff') : theme.cardBg,
                    border: `1px solid ${isSelected ? '#3b82f6' : theme.border}`,
                    borderRadius: '12px',
                    padding: '1.15rem',
                    cursor: 'pointer',
                    transition: 'all 0.15s ease',
                    boxShadow: isSelected ? '0 0 15px rgba(37, 99, 235, 0.2)' : 'none'
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                    <span style={{ fontSize: '0.78rem', fontWeight: '700', color: '#3b82f6' }}>{inc.id}</span>
                    <span style={{
                      fontSize: '0.68rem',
                      fontWeight: '700',
                      padding: '0.15rem 0.5rem',
                      borderRadius: '4px',
                      backgroundColor: sev.bg,
                      color: sev.color,
                      border: `1px solid ${sev.border}`
                    }}>
                      {inc.severity}
                    </span>
                  </div>

                  <div style={{ fontSize: '0.92rem', fontWeight: '700', color: theme.textPrimary, marginBottom: '0.35rem' }}>
                    {inc.title}
                  </div>

                  <div style={{ fontSize: '0.78rem', color: theme.textSecondary, display: 'flex', gap: '1rem' }}>
                    <span>Events: <strong>{inc.event_count.toLocaleString()}</strong></span>
                    <span>Src: <strong>{inc.source_ip}</strong></span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Right Column: Selected Incident Detailed Drill-down */}
          {selectedIncident && (
            <div style={{
              backgroundColor: theme.cardBg,
              border: `1px solid ${theme.border}`,
              borderRadius: '16px',
              padding: '2rem',
              boxShadow: isDark ? '0 4px 14px rgba(0, 0, 0, 0.25)' : '0 1px 3px rgba(0, 0, 0, 0.04)'
            }}>
              {/* Header */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.25rem' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.4rem' }}>
                    <span style={{ fontSize: '0.85rem', fontWeight: '800', color: '#3b82f6' }}>
                      {selectedIncident.id}
                    </span>
                    {(() => {
                      const st = getStatusBadge(selectedIncident.status);
                      return (
                        <span style={{
                          fontSize: '0.7rem',
                          fontWeight: '700',
                          padding: '0.2rem 0.55rem',
                          borderRadius: '9999px',
                          backgroundColor: st.bg,
                          color: st.color
                        }}>
                          {st.text}
                        </span>
                      );
                    })()}
                  </div>
                  <h2 style={{ fontSize: '1.25rem', fontWeight: '800', color: theme.textPrimary, margin: 0 }}>
                    {selectedIncident.title}
                  </h2>
                </div>
              </div>

              {/* Metadata Grid */}
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '1rem',
                backgroundColor: theme.cardInner,
                padding: '1rem',
                borderRadius: '10px',
                marginBottom: '1.5rem',
                border: `1px solid ${theme.border}`
              }}>
                <div>
                  <div style={{ fontSize: '0.72rem', color: theme.textSecondary, textTransform: 'uppercase' }}>Attacker Source</div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '700', color: theme.textPrimary, marginTop: '0.2rem' }}>
                    {selectedIncident.source_ip}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.72rem', color: theme.textSecondary, textTransform: 'uppercase' }}>Destination Host</div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '700', color: theme.textPrimary, marginTop: '0.2rem' }}>
                    {selectedIncident.destination_ip}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.72rem', color: theme.textSecondary, textTransform: 'uppercase' }}>MITRE ATT&amp;CK</div>
                  <div style={{ fontSize: '0.85rem', fontWeight: '700', color: '#3b82f6', marginTop: '0.2rem' }}>
                    {selectedIncident.mitre_technique}
                  </div>
                </div>
              </div>

              {/* SHAP Feature Explainability Section */}
              <div style={{ marginBottom: '1.75rem' }}>
                <div style={{
                  fontSize: '0.78rem',
                  fontWeight: '700',
                  color: theme.accent,
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.75rem'
                }}>
                  SHAP Decision Attribution (Why AI Triggered Alert)
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                  {selectedIncident.shap_features && selectedIncident.shap_features.length > 0 ? (
                    selectedIncident.shap_features.map((feat, idx) => (
                      <div key={idx} style={{
                        padding: '0.65rem 0.85rem',
                        backgroundColor: theme.cardInner,
                        borderRadius: '8px',
                        border: `1px solid ${theme.border}`
                      }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '0.35rem' }}>
                          <span style={{ fontWeight: '600', color: theme.textPrimary }}>{feat.feature}</span>
                          <span style={{ color: theme.textSecondary }}>Value: <strong style={{ color: theme.textPrimary }}>{feat.value}</strong></span>
                        </div>
                        <div style={{ width: '100%', height: '6px', backgroundColor: isDark ? '#1e293b' : '#e2e8f0', borderRadius: '3px', overflow: 'hidden' }}>
                          <div style={{
                            width: `${Math.min(100, (feat.importance || 0.3) * 200)}%`,
                            height: '100%',
                            backgroundColor: '#3b82f6',
                            borderRadius: '3px'
                          }} />
                        </div>
                      </div>
                    ))
                  ) : (
                    <div style={{ fontSize: '0.82rem', color: theme.textSecondary }}>
                      No granular SHAP feature weights generated.
                    </div>
                  )}
                </div>
              </div>

              {/* Recommended Mitigation Action & Human Decision */}
              <div style={{
                padding: '1.25rem',
                borderRadius: '12px',
                border: `1px solid ${isDark ? 'rgba(59, 130, 246, 0.3)' : '#bfdbfe'}`,
                backgroundColor: isDark ? 'rgba(30, 58, 138, 0.15)' : '#eff6ff'
              }}>
                <div style={{ fontSize: '0.75rem', fontWeight: '700', color: '#3b82f6', textTransform: 'uppercase', marginBottom: '0.35rem' }}>
                  Recommended Containment Action
                </div>
                <div style={{ fontSize: '0.92rem', fontWeight: '700', color: theme.textPrimary, marginBottom: '1rem' }}>
                  {selectedIncident.recommended_action}
                </div>

                {selectedIncident.status === 'AWAITING_APPROVAL' ? (
                  <div style={{ display: 'flex', gap: '0.75rem' }}>
                    <button
                      onClick={() => handleDecision('APPROVED')}
                      style={{
                        flex: 1,
                        display: 'inline-flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '0.5rem',
                        padding: '0.65rem',
                        borderRadius: '8px',
                        border: 'none',
                        backgroundColor: '#22c55e',
                        color: '#ffffff',
                        fontSize: '0.85rem',
                        fontWeight: '700',
                        cursor: 'pointer'
                      }}
                    >
                      <IconCheck size={16} color="#ffffff" />
                      Approve Mitigation
                    </button>

                    <button
                      onClick={() => handleDecision('REJECTED')}
                      style={{
                        flex: 1,
                        display: 'inline-flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '0.5rem',
                        padding: '0.65rem',
                        borderRadius: '8px',
                        border: `1px solid ${theme.border}`,
                        backgroundColor: theme.cardBg,
                        color: '#ef4444',
                        fontSize: '0.85rem',
                        fontWeight: '700',
                        cursor: 'pointer'
                      }}
                    >
                      <IconX size={16} color="#ef4444" />
                      Reject Action
                    </button>
                  </div>
                ) : (
                  <div style={{ fontSize: '0.85rem', color: theme.textSecondary, fontWeight: '600' }}>
                    Status: <span style={{ color: selectedIncident.status === 'MITIGATED' ? '#22c55e' : '#ef4444' }}>{selectedIncident.status}</span> (Action executed and logged to audit trail).
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
