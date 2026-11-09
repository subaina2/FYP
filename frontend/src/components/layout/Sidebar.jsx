import React from 'react';
import { useAuth } from '../../context/AuthContext';
import {
  SentraLogo,
  IconDashboard,
  IconUploadTray,
  IconIncidentTriangle,
  IconApprovalsShield,
  IconLogout
} from '../common/Icons';

export const Sidebar = ({ activeTab, onSelectTab, incidentCount = 0, approvalCount = 0 }) => {
  const { user, logout } = useAuth();

  const navItems = [
    {
      id: 'dashboard',
      label: 'Dashboard',
      icon: IconDashboard,
      badge: null
    },
    {
      id: 'upload_logs',
      label: 'Upload logs',
      icon: IconUploadTray,
      badge: null
    },
    {
      id: 'incidents',
      label: 'Incidents',
      icon: IconIncidentTriangle,
      badge: incidentCount > 0 ? incidentCount : null
    },
    {
      id: 'approvals',
      label: 'Approvals & audit',
      icon: IconApprovalsShield,
      badge: approvalCount > 0 ? approvalCount : null
    }
  ];

  return (
    <aside style={{
      width: '240px',
      backgroundColor: '#090d16',
      borderRight: '1px solid #141c2e',
      display: 'flex',
      flexDirection: 'column',
      height: '100vh',
      position: 'sticky',
      top: 0,
      flexShrink: 0
    }}>
      {/* 1. Header with Sentra Logo */}
      <div style={{
        padding: '1.5rem 1.25rem',
        display: 'flex',
        alignItems: 'center',
        gap: '0.65rem'
      }}>
        <SentraLogo size={26} />
        <span style={{ fontSize: '1.25rem', fontWeight: '700', letterSpacing: '-0.02em', color: '#ffffff' }}>
          sentra
        </span>
      </div>

      {/* 2. Workspace Navigation */}
      <div style={{ padding: '0.5rem 0.75rem', flex: 1, display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
        <div style={{
          padding: '0.5rem 0.65rem',
          fontSize: '0.68rem',
          fontWeight: '700',
          color: '#475569',
          letterSpacing: '0.08em',
          textTransform: 'uppercase'
        }}>
          WORKSPACE
        </div>

        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                width: '100%',
                padding: '0.65rem 0.85rem',
                borderRadius: '8px',
                border: 'none',
                background: isActive ? '#1d4ed8' : 'transparent',
                color: isActive ? '#ffffff' : '#94a3b8',
                fontWeight: isActive ? '600' : '500',
                fontSize: '0.875rem',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'all 0.15s ease'
              }}
            >
              <Icon size={18} color={isActive ? '#ffffff' : '#94a3b8'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge !== null && (
                <span style={{
                  fontSize: '0.7rem',
                  fontWeight: '700',
                  padding: '0.1rem 0.45rem',
                  borderRadius: '10px',
                  background: isActive ? 'rgba(255, 255, 255, 0.2)' : '#1e293b',
                  color: isActive ? '#ffffff' : '#94a3b8'
                }}>
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* 3. Bottom User Profile Section */}
      <div style={{
        padding: '1rem',
        borderTop: '1px solid #141c2e',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', overflow: 'hidden' }}>
          <div style={{
            width: '32px',
            height: '32px',
            borderRadius: '6px',
            background: '#1d4ed8',
            color: '#ffffff',
            fontSize: '0.75rem',
            fontWeight: '700',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0
          }}>
            {user?.initials || 'AN'}
          </div>
          <div style={{ overflow: 'hidden' }}>
            <div style={{ fontSize: '0.85rem', fontWeight: '600', color: '#f8fafc', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {user?.name || user?.email || 'Analyst'}
            </div>
            <div style={{ fontSize: '0.7rem', color: '#64748b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {user?.email || 'Security analyst'}
            </div>
          </div>
        </div>

        <button
          onClick={logout}
          title="Log out"
          style={{
            background: 'none',
            border: 'none',
            color: '#64748b',
            cursor: 'pointer',
            padding: '0.25rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}
        >
          <IconLogout size={16} />
        </button>
      </div>
    </aside>
  );
};

