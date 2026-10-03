import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { projects, tasks, teamMembers, notifications } from '../../data/mockData';
import {
  FolderKanban,
  CheckSquare,
  Clock,
  TrendingUp,
  ArrowRight,
  Calendar,
  AlertCircle,
  CheckCircle2,
  Users,
  Plus
} from 'lucide-react';

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();

  // Metrics
  const activeProjectsCount = projects.filter(p => p.status !== 'completed').length;
  const pendingTasksCount = tasks.filter(t => t.status !== 'done').length;
  const completedTasksCount = tasks.filter(t => t.status === 'done').length;
  const myTasks = tasks.filter(t => t.assignee.id === (user?.id || 'usr-1'));

  const upcomingDeadlines = [
    { title: 'Brand Identity Guidelines Sign-off', project: 'Brand Identity & Design System', date: 'Oct 20, 2026', daysLeft: '20 days', priority: 'high' },
    { title: 'Lighthouse Performance Audit', project: 'Website Redesign', date: 'Oct 28, 2026', daysLeft: '28 days', priority: 'urgent' },
    { title: 'Website Redesign Production Launch', project: 'Website Redesign', date: 'Nov 15, 2026', daysLeft: '45 days', priority: 'urgent' },
    { title: 'Mobile App Beta Distribution', project: 'Mobile Application v2.0', date: 'Dec 01, 2026', daysLeft: '61 days', priority: 'medium' }
  ];

  return (
    <div id="dashboard-root">
      {/* Top Welcome Banner */}
      <div className="page-header" id="dashboard-header">
        <div>
          <h1 className="page-title">Welcome back, {user?.name || 'Alex'}!</h1>
          <p className="page-description">
            Here is your workspace pulse. You have <strong>{myTasks.filter(t => t.status !== 'done').length} open tasks</strong> requiring your attention across active sprint cycles.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <Link to="/app/projects" className="btn btn-secondary btn-sm">
            <FolderKanban size={16} /> All Projects
          </Link>
          <Link to="/app/tasks" className="btn btn-primary btn-sm">
            <Plus size={16} /> New Task
          </Link>
        </div>
      </div>

      {/* Stats Cards */}
      <section className="stats-grid" id="dashboard-stats" aria-label="Key Performance Metrics">
        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--primary-light)', color: 'var(--primary)' }}>
            <FolderKanban size={24} />
          </div>
          <div>
            <div className="stat-value">{activeProjectsCount}</div>
            <div className="stat-label">Active Projects</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--warning-bg)', color: 'var(--warning)' }}>
            <Clock size={24} />
          </div>
          <div>
            <div className="stat-value">{pendingTasksCount}</div>
            <div className="stat-label">Tasks In Progress</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--success-bg)', color: 'var(--success)' }}>
            <CheckCircle2 size={24} />
          </div>
          <div>
            <div className="stat-value">{completedTasksCount}</div>
            <div className="stat-label">Tasks Shipped</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--info-bg)', color: 'var(--info)' }}>
            <TrendingUp size={24} />
          </div>
          <div>
            <div className="stat-value">94.2%</div>
            <div className="stat-label">Sprint Velocity</div>
          </div>
        </div>
      </section>

      {/* 2-Column Main Dashboard Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(420px, 1fr))', gap: '1.75rem', marginBottom: '2rem' }}>
        {/* Active Projects Snapshot */}
        <section className="card" id="active-projects">
          <div className="card-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <FolderKanban size={18} style={{ color: 'var(--primary)' }} />
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Active Projects</h2>
            </div>
            <Link to="/app/projects" style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
              View all &rarr;
            </Link>
          </div>

          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {projects.slice(0, 4).map((p) => (
              <div
                key={p.id}
                style={{
                  padding: '1rem',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-md)',
                  transition: 'background-color var(--transition-fast)'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                  <Link
                    to={`/app/projects/${p.slug}`}
                    style={{ fontWeight: 700, fontSize: '0.95rem', color: 'var(--text-primary)' }}
                  >
                    {p.name}
                  </Link>
                  <span className={`badge ${p.status === 'completed' ? 'badge-success' : 'badge-indigo'}`}>
                    {p.status.replace('_', ' ')}
                  </span>
                </div>

                <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginBottom: '0.75rem', display: 'flex', justifyContent: 'space-between' }}>
                  <span>Manager: <strong>{p.manager.name}</strong></span>
                  <span>Due: {p.dueDate}</span>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div className="progress-bar-container" style={{ flex: 1 }}>
                    <div className="progress-bar-fill" style={{ width: `${p.progress}%` }} />
                  </div>
                  <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
                    {p.progress}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Upcoming Deadlines (Answers: "Where can I see upcoming deadlines?") */}
        <section className="card" id="upcoming-deadlines">
          <div className="card-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Calendar size={18} style={{ color: 'var(--warning)' }} />
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Upcoming Deadlines & Milestones</h2>
            </div>
            <Link to="/app/calendar" style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
              Full Calendar &rarr;
            </Link>
          </div>

          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {upcomingDeadlines.map((item, idx) => (
              <div
                key={idx}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0.875rem 1rem',
                  backgroundColor: 'var(--bg-subtle)',
                  borderRadius: 'var(--radius-md)',
                  borderLeft: `4px solid ${item.priority === 'urgent' ? 'var(--danger)' : 'var(--warning)'}`
                }}
              >
                <div>
                  <div style={{ fontWeight: 600, fontSize: '0.875rem', color: 'var(--text-primary)' }}>
                    {item.title}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {item.project} &bull; Target: {item.date}
                  </div>
                </div>
                <span className={`badge ${item.priority === 'urgent' ? 'badge-danger' : 'badge-warning'}`}>
                  {item.daysLeft}
                </span>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* 2-Column Secondary Layout: Assigned to Me & Recent Activity */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(420px, 1fr))', gap: '1.75rem' }}>
        {/* My Tasks */}
        <section className="card" id="my-tasks">
          <div className="card-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <CheckSquare size={18} style={{ color: 'var(--success)' }} />
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Tasks Assigned to Me</h2>
            </div>
            <Link to="/app/tasks" style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
              Manage all &rarr;
            </Link>
          </div>

          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {myTasks.slice(0, 5).map((t) => (
              <div
                key={t.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0.75rem 0.5rem',
                  borderBottom: '1px solid var(--border-subtle)'
                }}
              >
                <div style={{ minWidth: 0, flex: 1, paddingRight: '1rem' }}>
                  <div style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {t.title}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {t.projectName} &bull; Due {t.dueDate}
                  </div>
                </div>
                <span className={`badge ${t.status === 'done' ? 'badge-success' : t.status === 'in_progress' ? 'badge-indigo' : 'badge-neutral'}`}>
                  {t.status.replace('_', ' ')}
                </span>
              </div>
            ))}
          </div>
        </section>

        {/* Activity Stream */}
        <section className="card" id="recent-activity">
          <div className="card-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <TrendingUp size={18} style={{ color: 'var(--info)' }} />
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Workspace Activity</h2>
            </div>
            <Link to="/app/messages" style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
              Team Chat &rarr;
            </Link>
          </div>

          <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {notifications.slice(0, 4).map((n) => (
              <div key={n.id} style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                <span style={{ width: 8, height: 8, borderRadius: '50%', backgroundColor: 'var(--primary)', marginTop: '6px', flexShrink: 0 }} />
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: '0.8125rem', color: 'var(--text-primary)', lineHeight: 1.4 }}>
                    {n.message}
                  </div>
                  <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                    {n.timestamp}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
};
