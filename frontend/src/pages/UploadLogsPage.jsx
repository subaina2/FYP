import React, { useState } from 'react';
import { useTheme } from '../context/ThemeContext';
import { IconUploadTray, IconArrowRight } from '../components/common/Icons';

export const UploadLogsPage = ({ onDataLoaded, onNavigateToDashboard }) => {
  const { theme, isDark } = useTheme();
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [successDetails, setSuccessDetails] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  const API_BASE = 'http://localhost:8000/api/detection';

  // Process a valid CSV file
  const processUpload = async (file) => {
    setErrorMessage('');
    setUploadSuccess(false);

    // 1. Client-side Extension Check
    if (!file.name.toLowerCase().endsWith('.csv')) {
      setErrorMessage(`Invalid file format '${file.name}'. Only .csv files are supported.`);
      return;
    }

    // 2. Client-side Size Check (50 MB limit)
    const MAX_SIZE = 50 * 1024 * 1024;
    if (file.size > MAX_SIZE) {
      setErrorMessage(`File size (${(file.size / (1024 * 1024)).toFixed(1)} MB) exceeds 50 MB limit.`);
      return;
    }

    setSelectedFile(file);
    setIsUploading(true);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE}/upload`, {
        method: 'POST',
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to process network flow CSV.');
      }

      setIsUploading(false);
      setUploadSuccess(true);
      setSuccessDetails(data);

      // Inform parent of new data, but do NOT automatically redirect!
      if (onDataLoaded) {
        onDataLoaded(data);
      }
    } catch (err) {
      setIsUploading(false);
      setErrorMessage(err.message || 'An error occurred during file upload.');
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      processUpload(e.target.files[0]);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processUpload(e.dataTransfer.files[0]);
    }
  };

  const handleUseSample = async () => {
    setErrorMessage('');
    setUploadSuccess(false);
    setIsUploading(true);

    try {
      const response = await fetch(`${API_BASE}/use-sample`, {
        method: 'POST'
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to load sample dataset.');
      }

      setIsUploading(false);
      setUploadSuccess(true);
      setSuccessDetails(data);

      // Inform parent of new data, but do NOT automatically redirect!
      if (onDataLoaded) {
        onDataLoaded(data);
      }
    } catch (err) {
      setIsUploading(false);
      setErrorMessage(err.message || 'Failed to connect to backend server. Make sure FastAPI is running on port 8000.');
    }
  };

  const handleResetUpload = () => {
    setUploadSuccess(false);
    setSuccessDetails(null);
    setSelectedFile(null);
    setErrorMessage('');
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
      {/* 1. Header (Matches Image 4) */}
      <div style={{ marginBottom: '2.5rem' }}>
        <div style={{
          fontSize: '0.72rem',
          fontWeight: '700',
          color: theme.accent,
          letterSpacing: '0.08em',
          textTransform: 'uppercase',
          marginBottom: '0.4rem'
        }}>
          ANALYZE
        </div>
        <h1 style={{
          fontSize: '2rem',
          fontWeight: '800',
          color: theme.textPrimary,
          margin: 0,
          letterSpacing: '-0.02em'
        }}>
          Upload network logs
        </h1>
        <p style={{ fontSize: '0.92rem', color: theme.textSecondary, margin: '0.35rem 0 0' }}>
          Run network-flow data through Sentra's explainable detection pipeline.
        </p>
      </div>

      {/* 2. Main Upload Card with Inner Dashed Border (Matches Image 4) */}
      <div style={{
        backgroundColor: theme.cardBg,
        border: `1px solid ${theme.border}`,
        borderRadius: '16px',
        padding: '2.5rem',
        boxShadow: isDark ? '0 4px 20px rgba(0, 0, 0, 0.4)' : '0 1px 3px rgba(0, 0, 0, 0.04)',
        transition: 'all 0.2s ease'
      }}>
        {/* If Upload was successful, show user's requested Success Card with "Go to Dashboard" button */}
        {uploadSuccess ? (
          <div style={{
            border: `1.5px solid ${isDark ? '#166534' : '#86efac'}`,
            borderRadius: '14px',
            padding: '3.5rem 2rem',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            textAlign: 'center',
            backgroundColor: isDark ? 'rgba(20, 83, 45, 0.15)' : '#f0fdf4'
          }}>
            {/* Green Success Badge Icon */}
            <div style={{
              width: '64px',
              height: '64px',
              borderRadius: '50%',
              backgroundColor: isDark ? '#14532d' : '#dcfce7',
              border: `2px solid ${isDark ? '#22c55e' : '#16a34a'}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: '1.5rem',
              color: '#16a34a',
              fontSize: '1.75rem'
            }}>
              ✓
            </div>

            <h2 style={{
              fontSize: '1.4rem',
              fontWeight: '800',
              color: theme.textPrimary,
              margin: '0 0 0.75rem 0'
            }}>
              Your CSV file has been uploaded successfully!
            </h2>

            <p style={{
              fontSize: '0.95rem',
              color: theme.textSecondary,
              maxWidth: '560px',
              lineHeight: 1.6,
              margin: '0 0 1.5rem 0'
            }}>
              You can now go to the Dashboard to view your analytics, summary, and security report.
            </p>

            {/* Quick Metrics Pill */}
            {successDetails && (
              <div style={{
                display: 'inline-flex',
                gap: '1.5rem',
                padding: '0.65rem 1.5rem',
                borderRadius: '8px',
                backgroundColor: isDark ? '#0b1322' : '#ffffff',
                border: `1px solid ${theme.border}`,
                marginBottom: '2rem',
                fontSize: '0.85rem'
              }}>
                <span style={{ color: theme.textSecondary }}>
                  Ingested: <strong style={{ color: theme.textPrimary }}>{successDetails.events_ingested_display} flows</strong>
                </span>
                <span style={{ color: theme.textSecondary }}>
                  Anomalies: <strong style={{ color: '#ef4444' }}>{successDetails.anomalies_flagged} flagged</strong>
                </span>
                <span style={{ color: theme.textSecondary }}>
                  Posture: <strong style={{ color: '#10b981' }}>{successDetails.security_posture?.score}/100</strong>
                </span>
              </div>
            )}

            {/* Actions: "Go to Dashboard" button + "Upload another" */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap', justifyContent: 'center' }}>
              <button
                onClick={onNavigateToDashboard}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  padding: '0.85rem 2.25rem',
                  borderRadius: '10px',
                  backgroundColor: '#2563EB',
                  color: '#ffffff',
                  fontSize: '0.95rem',
                  fontWeight: '700',
                  border: 'none',
                  cursor: 'pointer',
                  boxShadow: '0 4px 14px rgba(37, 99, 235, 0.4)',
                  transition: 'background-color 0.15s ease'
                }}
              >
                <span>Go to Dashboard</span>
                <IconArrowRight size={16} color="#ffffff" />
              </button>

              <button
                onClick={handleResetUpload}
                style={{
                  padding: '0.85rem 1.5rem',
                  borderRadius: '10px',
                  backgroundColor: 'transparent',
                  color: theme.textSecondary,
                  fontSize: '0.9rem',
                  fontWeight: '600',
                  border: `1px solid ${theme.border}`,
                  cursor: 'pointer'
                }}
              >
                Upload another file
              </button>
            </div>
          </div>
        ) : (
          /* Inner Dashed Box with Drag & Drop */
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            style={{
              border: isDragging ? `2px dashed ${theme.accent}` : `1.5px dashed ${theme.borderDashed}`,
              borderRadius: '12px',
              padding: '5rem 2rem',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              textAlign: 'center',
              backgroundColor: isDragging ? (isDark ? 'rgba(37, 99, 235, 0.15)' : '#eff6ff') : theme.cardInner,
              transition: 'all 0.2s ease'
            }}
          >
            {/* Light Blue / Dark Navy Rounded Icon Badge */}
            <div style={{
              width: '56px',
              height: '56px',
              borderRadius: '14px',
              backgroundColor: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
              border: isDark ? '1px solid rgba(37, 99, 235, 0.4)' : 'none',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: '1.5rem',
              color: '#3b82f6'
            }}>
              <IconUploadTray size={26} color="#3b82f6" />
            </div>

            {/* Heading & Subtext */}
            <h2 style={{
              fontSize: '1.25rem',
              fontWeight: '700',
              color: theme.textPrimary,
              margin: '0 0 0.5rem 0'
            }}>
              Drop your CSV file here
            </h2>

            <p style={{
              fontSize: '0.875rem',
              color: theme.textSecondary,
              margin: '0 0 2rem 0'
            }}>
              CICIDS2017-style network flow data, up to 50 MB
            </p>

            {/* Hidden File Input */}
            <input
              type="file"
              id="csv-file-input"
              accept=".csv"
              onChange={handleFileChange}
              disabled={isUploading}
              style={{ display: 'none' }}
            />

            {/* Blue Button: Choose CSV */}
            <label
              htmlFor="csv-file-input"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '0.75rem 2rem',
                borderRadius: '8px',
                backgroundColor: isUploading ? '#3b82f6' : '#2563EB',
                color: '#ffffff',
                fontSize: '0.9rem',
                fontWeight: '600',
                cursor: isUploading ? 'not-allowed' : 'pointer',
                boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
                marginBottom: '1rem',
                transition: 'background-color 0.15s ease'
              }}
            >
              {isUploading ? 'Processing...' : 'Choose CSV'}
            </label>

            {/* Divider "or" */}
            <span style={{ fontSize: '0.8rem', color: theme.textMuted, marginBottom: '0.75rem' }}>
              or
            </span>

            {/* Text link: Use sample dataset */}
            <button
              onClick={handleUseSample}
              disabled={isUploading}
              style={{
                background: 'none',
                border: 'none',
                color: isUploading ? theme.textMuted : '#3b82f6',
                fontSize: '0.9rem',
                fontWeight: '600',
                cursor: isUploading ? 'not-allowed' : 'pointer',
                padding: '0.25rem',
                textDecoration: 'none'
              }}
            >
              Use sample dataset
            </button>

            {/* Loading / Progress State */}
            {isUploading && (
              <div style={{
                marginTop: '1.5rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                padding: '0.65rem 1.25rem',
                borderRadius: '8px',
                backgroundColor: isDark ? 'rgba(37, 99, 235, 0.2)' : '#eff6ff',
                border: `1px solid ${isDark ? '#1e40af' : '#bfdbfe'}`,
                color: isDark ? '#93c5fd' : '#1d4ed8',
                fontSize: '0.85rem',
                fontWeight: '500'
              }}>
                <span style={{
                  display: 'inline-block',
                  width: '14px',
                  height: '14px',
                  border: '2px solid #3b82f6',
                  borderTopColor: 'transparent',
                  borderRadius: '50%',
                  animation: 'spin 0.8s linear infinite'
                }} />
                <span>Running Dual Detection Models (XGBoost + Isolation Forest)...</span>
              </div>
            )}

            {/* Error Message Alert */}
            {errorMessage && (
              <div style={{
                marginTop: '1.5rem',
                padding: '0.75rem 1.25rem',
                borderRadius: '8px',
                backgroundColor: isDark ? 'rgba(239, 68, 68, 0.15)' : '#fef2f2',
                border: `1px solid ${isDark ? '#991b1b' : '#fecaca'}`,
                color: isDark ? '#f87171' : '#b91c1c',
                fontSize: '0.85rem',
                fontWeight: '500',
                maxWidth: '550px',
                textAlign: 'center'
              }}>
                {errorMessage}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
