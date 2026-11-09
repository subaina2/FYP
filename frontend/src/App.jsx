import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider, useTheme } from './context/ThemeContext';
import { LandingPage } from './pages/LandingPage';
import { AuthModal } from './components/auth/AuthModal';
import { Sidebar } from './components/layout/Sidebar';
import { TopHeader } from './components/layout/TopHeader';
import { DashboardPage } from './pages/DashboardPage';
import { UploadLogsPage } from './pages/UploadLogsPage';
import { IncidentsPage } from './pages/IncidentsPage';
import { ApprovalsPage } from './pages/ApprovalsPage';

const SOCConsole = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const { theme } = useTheme();

  // Fetch initial summary if backend already has data loaded
  React.useEffect(() => {
    fetch('http://localhost:8000/api/detection/dashboard-summary')
      .then((res) => res.json())
      .then((data) => {
        if (data && data.status === 'success') {
          setDashboardData(data);
        }
      })
      .catch(() => {
        // Backend not yet running or network idle, graceful fallback
      });
  }, []);

  const handleDataLoaded = (data) => {
    setDashboardData(data);
    // User requested: do NOT auto-redirect to Dashboard. Stay on UploadLogsPage!
  };

  const handleNavigateToDashboard = () => {
    setActiveTab('dashboard');
  };

  const handleResetDataset = async () => {
    try {
      await fetch('http://localhost:8000/api/detection/reset', { method: 'POST' });
    } catch (e) {
      // Graceful fallback
    }
    setDashboardData(null);
  };

  const getBreadcrumb = () => {
    switch (activeTab) {
      case 'dashboard':
        return 'Dashboard';
      case 'upload_logs':
        return 'Upload logs';
      case 'incidents':
        return 'Incidents';
      case 'approvals':
        return 'Approvals & audit';
      default:
        return 'Dashboard';
    }
  };

  const renderActivePage = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <DashboardPage
            dashboardData={dashboardData}
            onNavigateToUpload={() => setActiveTab('upload_logs')}
            onResetDataset={handleResetDataset}
          />
        );
      case 'upload_logs':
        return (
          <UploadLogsPage
            onDataLoaded={handleDataLoaded}
            onNavigateToDashboard={handleNavigateToDashboard}
          />
        );
      case 'incidents':
        return <IncidentsPage />;
      case 'approvals':
        return <ApprovalsPage />;
      default:
        return (
          <DashboardPage
            dashboardData={dashboardData}
            onNavigateToUpload={() => setActiveTab('upload_logs')}
            onResetDataset={handleResetDataset}
          />
        );
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: theme.bg, transition: 'background-color 0.2s ease' }}>
      {/* 1. Left Dark Sidebar (Matches Image 3, 4, 5) */}
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        incidentCount={dashboardData?.open_incidents || 0}
        approvalCount={dashboardData?.awaiting_approval || 0}
      />

      {/* 2. Main Content Area with Theme Background */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
        <TopHeader breadcrumb={getBreadcrumb()} />
        <main style={{ flex: 1, overflowY: 'auto', backgroundColor: theme.bg }}>
          {renderActivePage()}
        </main>
      </div>
    </div>
  );
};

const MainApp = () => {
  const { isAuthenticated } = useAuth();
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [authModalMode, setAuthModalMode] = useState('login');

  const handleOpenAuth = (mode = 'login') => {
    setAuthModalMode(mode);
    setAuthModalOpen(true);
  };

  const handleExploreDashboard = () => {
    handleOpenAuth('login');
  };

  return (
    <>
      {isAuthenticated ? (
        <SOCConsole />
      ) : (
        <LandingPage
          onOpenAuth={handleOpenAuth}
          onExploreDashboard={handleExploreDashboard}
        />
      )}

      <AuthModal
        isOpen={authModalOpen}
        initialMode={authModalMode}
        onClose={() => setAuthModalOpen(false)}
      />
    </>
  );
};

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <MainApp />
      </AuthProvider>
    </ThemeProvider>
  );
}
