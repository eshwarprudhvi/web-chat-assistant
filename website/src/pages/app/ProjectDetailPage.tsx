import React from 'react';
import { useParams, Link, NavLink, Navigate } from 'react-router-dom';
import { projects, tasks, projectFiles, projectActivities } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  FolderKanban,
  CheckSquare,
  Users,
  Files,
  Calendar,
  DollarSign,
  UserCheck,
  Clock,
  ArrowRight,
  TrendingUp,
  Download
} from 'lucide-react';

export const ProjectDetailPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();

  const project = projects.find(p => p.slug === projectId || p.id === projectId);

  if (!project) {
    return (
      <div style={{ textAlign: 'center', padding: '4rem 1rem' }}>
        <h2>Project Not Found</h2>
        <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
          The requested project "{projectId}" does not exist in the active catalog.
        </p>
        <Link to="/app/projects" className="btn btn-primary" style={{ marginTop: '1.5rem' }}>
          Back to Projects Catalog
        </Link>
      </div>
    );
  }

  const projTasks = tasks.filter(t => t.projectId === project.id || t.projectName === project.name);
  const projFiles = projectFiles.filter(f => f.projectId === project.id);
  const projActivities = projectActivities.filter(a => a.projectId === project.id);

  return (
    <div id="project-detail-view">
      {/* Breadcrumbs */}
      <Breadcrumbs items={[
        { label: 'Projects', path: '/app/projects' },
        { label: project.name }
      ]} />

      {/* Project Header Banner */}
      <div className="page-header" style={{ marginTop: '0.75rem', marginBottom: '1.25rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.25rem' }}>
            <h1 className="page-title" style={{ fontSize: '2rem' }}>{project.name}</h1>
            <span className={`badge ${project.status === 'completed' ? 'badge-success' : 'badge-indigo'}`}>
              {project.status.replace('_', ' ')}
            </span>
          </div>
          <p className="page-description">
            {project.description}
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <Link to={`/app/projects/${project.slug}/tasks`} className="btn btn-primary btn-sm">
            <CheckSquare size={16} /> Open Sprint Board
          </Link>
        </div>
      </div>

      {/* Sub-Navigation Tabs */}
      <nav className="tabs-nav" aria-label="Project Sub Navigation" id="project-sub-nav">
        <NavLink
          to={`/app/projects/${project.slug}`}
          end
          className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}
          id="tab-project-overview"
        >
          <FolderKanban size={16} /> Overview
        </NavLink>
        <NavLink
          to={`/app/projects/${project.slug}/tasks`}
          className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}
          id="tab-project-tasks"
        >
          <CheckSquare size={16} /> Tasks ({projTasks.length})
        </NavLink>
        <NavLink
          to={`/app/projects/${project.slug}/team`}
          className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}
          id="tab-project-team"
        >
          <Users size={16} /> Team ({project.members.length})
        </NavLink>
        <NavLink
          to={`/app/projects/${project.slug}/files`}
          className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}
          id="tab-project-files"
        >
          <Files size={16} /> Files ({projFiles.length})
        </NavLink>
      </nav>

      {/* Project Overview Content */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.75rem' }} id="project-overview">
        {/* Left Column: Details, Objectives, Tasks Preview */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          {/* Key Objectives */}
          <section className="card" id="key-objectives">
            <div className="card-header">
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Key Sprint Deliverables & Objectives</h2>
            </div>
            <div className="card-body">
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
                {project.keyObjectives.map((obj, i) => (
                  <li key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: '0.65rem' }}>
                    <span style={{ width: 6, height: 6, borderRadius: '50%', backgroundColor: 'var(--primary)', marginTop: '8px', flexShrink: 0 }} />
                    <span style={{ fontSize: '0.9375rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>{obj}</span>
                  </li>
                ))}
              </ul>
            </div>
          </section>

          {/* Tasks Summary Preview */}
          <section className="card" id="project-tasks-summary">
            <div className="card-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckSquare size={18} style={{ color: 'var(--primary)' }} />
                <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Tasks Overview ({projTasks.length})</h2>
              </div>
              <Link to={`/app/projects/${project.slug}/tasks`} style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
                View all tasks board &rarr;
              </Link>
            </div>
            <div className="card-body" style={{ padding: '0.75rem 1.5rem' }}>
              {projTasks.slice(0, 5).map((t) => (
                <div
                  key={t.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '0.75rem 0',
                    borderBottom: '1px solid var(--border-subtle)'
                  }}
                >
                  <div style={{ minWidth: 0, flex: 1, paddingRight: '1rem' }}>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{t.title}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Assignee: {t.assignee.name} &bull; Due: {t.dueDate}
                    </div>
                  </div>
                  <span className={`badge ${t.status === 'done' ? 'badge-success' : t.status === 'in_progress' ? 'badge-indigo' : 'badge-neutral'}`}>
                    {t.status.replace('_', ' ')}
                  </span>
                </div>
              ))}
            </div>
          </section>

          {/* Files Summary Preview */}
          <section className="card" id="project-files-summary">
            <div className="card-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Files size={18} style={{ color: 'var(--accent)' }} />
                <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Attached Project Files ({projFiles.length})</h2>
              </div>
              <Link to={`/app/projects/${project.slug}/files`} style={{ fontSize: '0.8125rem', fontWeight: 600 }}>
                Files repository &rarr;
              </Link>
            </div>
            <div className="card-body">
              {projFiles.length > 0 ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  {projFiles.map((f) => (
                    <div
                      key={f.id}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        padding: '0.75rem 1rem',
                        backgroundColor: 'var(--bg-subtle)',
                        borderRadius: 'var(--radius-md)'
                      }}
                    >
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.875rem' }}>{f.name}</div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {f.size} &bull; Uploaded by {f.uploadedBy.name}
                        </div>
                      </div>
                      <a href={f.downloadUrl} className="btn btn-secondary btn-sm" download title="Download file">
                        <Download size={14} /> Download
                      </a>
                    </div>
                  ))}
                </div>
              ) : (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>No files uploaded yet for this project.</p>
              )}
            </div>
          </section>
        </div>

        {/* Right Sidebar Column: Project Manager, Meta, Activity */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
          {/* Project Manager Box (Answers: "Where can I find the project manager?") */}
          <section className="card" id="project-manager">
            <div className="card-header">
              <h2 style={{ fontSize: '1rem', fontWeight: 700 }}>Designated Project Manager</h2>
            </div>
            <div className="card-body">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.875rem', marginBottom: '1rem' }}>
                <img
                  src={project.manager.avatar}
                  alt={project.manager.name}
                  className="avatar avatar-lg"
                />
                <div>
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800 }}>{project.manager.name}</h3>
                  <div style={{ fontSize: '0.8125rem', color: 'var(--primary)', fontWeight: 600 }}>
                    {project.manager.role}
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {project.manager.email}
                  </div>
                </div>
              </div>

              <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '0.75rem', borderRadius: 'var(--radius-md)', fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>
                <strong>Role Responsibilities:</strong> Sprint planning, stakeholder sign-off, budget monitoring, and milestone delivery coordination.
              </div>

              <div style={{ marginTop: '1rem' }}>
                <Link to={`/app/projects/${project.slug}/team`} className="btn btn-outline btn-sm" style={{ width: '100%' }}>
                  View All {project.members.length} Team Members &rarr;
                </Link>
              </div>
            </div>
          </section>

          {/* Project Metadata */}
          <section className="card" id="project-metadata">
            <div className="card-header">
              <h2 style={{ fontSize: '1rem', fontWeight: 700 }}>Project Vital Details</h2>
            </div>
            <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.25rem' }}>COMPLETION STATUS</div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div className="progress-bar-container" style={{ flex: 1 }}>
                    <div className="progress-bar-fill" style={{ width: `${project.progress}%` }} />
                  </div>
                  <span style={{ fontWeight: 700, fontSize: '0.875rem' }}>{project.progress}%</span>
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Client / Group:</span>
                <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{project.client}</span>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Allocated Budget:</span>
                <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{project.budget}</span>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Kickoff Date:</span>
                <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{project.startDate}</span>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Final Delivery Due:</span>
                <span style={{ fontSize: '0.8125rem', fontWeight: 700, color: 'var(--danger)' }}>{project.dueDate}</span>
              </div>
            </div>
          </section>

          {/* Activity Timeline */}
          <section className="card" id="project-activity">
            <div className="card-header">
              <h2 style={{ fontSize: '1rem', fontWeight: 700 }}>Recent Project Activity</h2>
            </div>
            <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
              {projActivities.map((act) => (
                <div key={act.id} style={{ display: 'flex', gap: '0.65rem', alignItems: 'flex-start' }}>
                  <img src={act.user.avatar} alt={act.user.name} className="avatar avatar-sm" />
                  <div style={{ fontSize: '0.8125rem' }}>
                    <strong>{act.user.name}</strong> {act.action} <span style={{ color: 'var(--primary)', fontWeight: 600 }}>{act.target}</span>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-light)', marginTop: '2px' }}>{act.timestamp}</div>
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
};
