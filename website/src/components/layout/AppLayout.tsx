import React, { useState } from 'react';
import { Outlet, Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { AppSidebar } from './AppSidebar';
import { AppTopbar } from './AppTopbar';
import { GlobalSearchModal } from '../common/GlobalSearchModal';

export const AppLayout: React.FC = () => {
  const { isAuthenticated } = useAuth();
  const [searchOpen, setSearchOpen] = useState(false);
  const location = useLocation();

  if (!isAuthenticated) {
    // If not authenticated, redirect to login page retaining return location
    return <Navigate to={`/login?redirect=${encodeURIComponent(location.pathname)}`} replace />;
  }

  return (
    <div className="app-container" id="app-root">
      <AppSidebar />
      <div className="app-main-wrapper">
        <AppTopbar onOpenSearch={() => setSearchOpen(true)} />
        <main className="app-content" id="app-content-area">
          <Outlet />
        </main>
      </div>

      <GlobalSearchModal isOpen={searchOpen} onClose={() => setSearchOpen(false)} />
    </div>
  );
};
