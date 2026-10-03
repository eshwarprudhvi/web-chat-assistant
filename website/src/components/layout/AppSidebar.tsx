import React from 'react';
import { NavLink, Link } from 'react-router-dom';
import { BrandLogo } from '../common/BrandLogo';
import { useAuth } from '../../context/AuthContext';
import {
  LayoutDashboard,
  FolderKanban,
  CheckSquare,
  Calendar,
  Users,
  MessageSquare,
  BarChart3,
  Settings,
  CreditCard,
  LogOut,
  ChevronRight,
  TrendingUp,
  Activity
} from 'lucide-react';
import { projects } from '../../data/mockData';

export const AppSidebar: React.FC = () => {
  const { user, logout } = useAuth();

  return (
    <aside className="app-sidebar" id="app-sidebar" aria-label="Application Navigation">
      <div className="sidebar-header">
        <BrandLogo to="/app/dashboard" size="sm" />
      </div>

      <div className="sidebar-nav-section">
        <div className="sidebar-section-title">Main Workspace</div>
        <nav aria-label="Main App Links">
          <NavLink
            to="/app/dashboard"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-dashboard"
          >
            <LayoutDashboard size={18} />
            <span>Dashboard</span>
          </NavLink>

          <NavLink
            to="/app/projects"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-projects"
          >
            <FolderKanban size={18} />
            <span>Projects</span>
            <span className="badge badge-indigo sidebar-badge">{projects.length}</span>
          </NavLink>

          <NavLink
            to="/app/tasks"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-tasks"
          >
            <CheckSquare size={18} />
            <span>All Tasks</span>
          </NavLink>

          <NavLink
            to="/app/calendar"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-calendar"
          >
            <Calendar size={18} />
            <span>Calendar</span>
          </NavLink>

          <NavLink
            to="/app/team"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-team"
          >
            <Users size={18} />
            <span>Team Directory</span>
          </NavLink>

          <NavLink
            to="/app/messages"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-messages"
          >
            <MessageSquare size={18} />
            <span>Messages</span>
            <span className="badge badge-warning sidebar-badge">3</span>
          </NavLink>
        </nav>

        <div className="sidebar-section-title" style={{ marginTop: '1.25rem' }}>Active Projects</div>
        <div>
          {projects.slice(0, 3).map((p) => (
            <NavLink
              key={p.id}
              to={`/app/projects/${p.slug}`}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
              style={{ fontSize: '0.8125rem' }}
            >
              <span
                style={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  backgroundColor: p.status === 'completed' ? 'var(--success)' : 'var(--primary)',
                  flexShrink: 0
                }}
              />
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {p.name}
              </span>
            </NavLink>
          ))}
        </div>

        <div className="sidebar-section-title" style={{ marginTop: '1.25rem' }}>Analytics & Reports</div>
        <nav aria-label="Reports Navigation">
          <NavLink
            to="/app/reports/productivity"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-productivity"
          >
            <TrendingUp size={18} />
            <span>Productivity</span>
          </NavLink>

          <NavLink
            to="/app/reports/project"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-project-reports"
          >
            <Activity size={18} />
            <span>Project Health</span>
          </NavLink>
        </nav>

        <div className="sidebar-section-title" style={{ marginTop: '1.25rem' }}>Settings & Admin</div>
        <nav aria-label="Settings Navigation">
          <NavLink
            to="/app/settings/profile"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-settings"
          >
            <Settings size={18} />
            <span>Settings</span>
          </NavLink>

          <NavLink
            to="/app/billing"
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            id="sidebar-nav-billing"
          >
            <CreditCard size={18} />
            <span>Billing & Plans</span>
          </NavLink>
        </nav>
      </div>

      <div className="sidebar-footer">
        <img
          src={user?.avatar || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&auto=format&fit=crop&q=80'}
          alt={user?.name || 'User'}
          className="avatar avatar-md"
        />
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontSize: '0.8125rem', fontWeight: 700, color: 'var(--text-primary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {user?.name || 'Alex Morgan'}
          </div>
          <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {user?.role || 'Lead PM'}
          </div>
        </div>
        <button
          className="btn-ghost btn-sm"
          onClick={logout}
          title="Sign Out"
          style={{ padding: '6px' }}
          id="sidebar-logout-btn"
        >
          <LogOut size={16} />
        </button>
      </div>
    </aside>
  );
};
