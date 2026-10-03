import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { User, Building, Bell, Shield } from 'lucide-react';
import { Breadcrumbs } from '../common/Breadcrumbs';

export const SettingsLayout: React.FC = () => {
  return (
    <div id="settings-view">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Settings', path: '/app/settings/profile' }]} />
          <h1 className="page-title">Account & Workspace Settings</h1>
          <p className="page-description">
            Manage your personal profile, credentials, notifications, and organization preferences.
          </p>
        </div>
      </div>

      <div className="settings-container">
        <aside className="settings-nav-card" aria-label="Settings Sub Navigation">
          <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
            <NavLink
              to="/app/settings/profile"
              className={({ isActive }) => `settings-nav-item ${isActive ? 'active' : ''}`}
              id="settings-tab-profile"
            >
              <User size={18} />
              <span>Personal Profile</span>
            </NavLink>

            <NavLink
              to="/app/settings/account"
              className={({ isActive }) => `settings-nav-item ${isActive ? 'active' : ''}`}
              id="settings-tab-account"
            >
              <Building size={18} />
              <span>Workspace Account</span>
            </NavLink>

            <NavLink
              to="/app/settings/notifications"
              className={({ isActive }) => `settings-nav-item ${isActive ? 'active' : ''}`}
              id="settings-tab-notifications"
            >
              <Bell size={18} />
              <span>Notification Preferences</span>
            </NavLink>

            <NavLink
              to="/app/settings/security"
              className={({ isActive }) => `settings-nav-item ${isActive ? 'active' : ''}`}
              id="settings-tab-security"
            >
              <Shield size={18} />
              <span>Security & Password</span>
            </NavLink>
          </nav>
        </aside>

        <section className="settings-content-pane" id="settings-active-section">
          <Outlet />
        </section>
      </div>
    </div>
  );
};
