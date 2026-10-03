import React, { useState, useRef, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Search, Bell, Globe, ChevronDown, User, Shield, CreditCard, LogOut, Settings } from 'lucide-react';
import { NotificationPanel } from '../common/NotificationPanel';

interface AppTopbarProps {
  onOpenSearch: () => void;
}

export const AppTopbar: React.FC<AppTopbarProps> = ({ onOpenSearch }) => {
  const { user, logout } = useAuth();
  const [showNotifications, setShowNotifications] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);
  const userMenuRef = useRef<HTMLDivElement>(null);
  const notifRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (userMenuRef.current && !userMenuRef.current.contains(e.target as Node)) {
        setShowUserMenu(false);
      }
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setShowNotifications(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <header className="app-topbar" id="app-topbar">
      <div className="topbar-left">
        <button
          className="topbar-search-btn"
          onClick={onOpenSearch}
          id="topbar-search-trigger"
          aria-label="Search WorkFlowHub"
        >
          <Search size={16} />
          <span>Search projects, tasks, team, settings (Ctrl + K)...</span>
          <span className="kbd-shortcut">Ctrl K</span>
        </button>
      </div>

      <div className="topbar-right">
        <Link
          to="/"
          className="btn btn-secondary btn-sm"
          title="Return to Public Website"
          style={{ gap: '0.4rem' }}
        >
          <Globe size={14} /> Public Site
        </Link>

        {/* Notifications */}
        <div style={{ position: 'relative' }} ref={notifRef}>
          <button
            className="icon-btn"
            id="topbar-notifications-btn"
            onClick={() => setShowNotifications(!showNotifications)}
            aria-label="View notifications"
          >
            <Bell size={18} />
            <span className="notification-dot" />
          </button>
          <NotificationPanel
            isOpen={showNotifications}
            onClose={() => setShowNotifications(false)}
          />
        </div>

        {/* User Menu */}
        <div style={{ position: 'relative' }} ref={userMenuRef}>
          <button
            className="user-menu-btn"
            id="topbar-user-menu-btn"
            onClick={() => setShowUserMenu(!showUserMenu)}
            aria-expanded={showUserMenu}
          >
            <img
              src={user?.avatar || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&auto=format&fit=crop&q=80'}
              alt={user?.name || 'User Avatar'}
              className="avatar avatar-sm"
            />
            <span style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>
              {user?.name || 'Alex Morgan'}
            </span>
            <ChevronDown size={14} style={{ color: 'var(--text-muted)' }} />
          </button>

          {showUserMenu && (
            <div className="user-menu-dropdown" id="user-menu-dropdown">
              <div style={{ padding: '0.75rem', borderBottom: '1px solid var(--border-subtle)', marginBottom: '0.35rem' }}>
                <div style={{ fontSize: '0.875rem', fontWeight: 700 }}>{user?.name}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{user?.email}</div>
              </div>

              <Link
                to="/app/settings/profile"
                className="sidebar-link"
                onClick={() => setShowUserMenu(false)}
                id="menu-link-profile"
              >
                <User size={16} /> <span>My Profile</span>
              </Link>
              <Link
                to="/app/settings/account"
                className="sidebar-link"
                onClick={() => setShowUserMenu(false)}
                id="menu-link-account"
              >
                <Settings size={16} /> <span>Workspace Account</span>
              </Link>
              <Link
                to="/app/settings/security"
                className="sidebar-link"
                onClick={() => setShowUserMenu(false)}
                id="menu-link-security"
              >
                <Shield size={16} /> <span>Security & Password</span>
              </Link>
              <Link
                to="/app/billing"
                className="sidebar-link"
                onClick={() => setShowUserMenu(false)}
                id="menu-link-billing"
              >
                <CreditCard size={16} /> <span>Subscription & Billing</span>
              </Link>

              <div style={{ borderTop: '1px solid var(--border-subtle)', marginTop: '0.35rem', paddingTop: '0.35rem' }}>
                <button
                  className="sidebar-link"
                  style={{ width: '100%', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--danger)' }}
                  onClick={() => {
                    logout();
                    navigate('/login');
                  }}
                  id="menu-link-logout"
                >
                  <LogOut size={16} /> <span>Sign Out</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
