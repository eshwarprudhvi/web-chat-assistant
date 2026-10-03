import React from 'react';
import { useParams, Link, NavLink } from 'react-router-dom';
import { projects, tasks } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  FolderKanban,
  CheckSquare,
  Users,
  Files,
  Mail,
  Phone,
  ShieldCheck,
  CheckCircle2
} from 'lucide-react';

export const ProjectTeamPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();
  const project = projects.find(p => p.slug === projectId || p.id === projectId);

  if (!project) {
    return (
      <div style={{ textAlign: 'center', padding: '4rem 1rem' }}>
        <h2>Project Not Found</h2>
        <Link to="/app/projects" className="btn btn-primary" style={{ marginTop: '1rem' }}>
          Back to Projects
        </Link>
      </div>
    );
  }

  const projTasks = tasks.filter(t => t.projectId === project.id || t.projectName === project.name);

  return (
    <div id="project-team-view">
      <Breadcrumbs items={[
        { label: 'Projects', path: '/app/projects' },
        { label: project.name, path: `/app/projects/${project.slug}` },
        { label: 'Team' }
      ]} />

      <div className="page-header" style={{ marginTop: '0.75rem', marginBottom: '1.25rem' }}>
        <div>
          <h1 className="page-title">{project.name} &bull; Project Team</h1>
          <p className="page-description">
            Where can I see the team members and project manager for {project.name}? Roster of <strong>{project.members.length} contributors</strong> and assigned leads.
          </p>
        </div>
      </div>

      {/* Tabs */}
      <nav className="tabs-nav" aria-label="Project Sub Navigation">
        <NavLink to={`/app/projects/${project.slug}`} end className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <FolderKanban size={16} /> Overview
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/tasks`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <CheckSquare size={16} /> Tasks ({projTasks.length})
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/team`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <Users size={16} /> Team ({project.members.length})
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/files`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <Files size={16} /> Files
        </NavLink>
      </nav>

      {/* Highlighted Project Manager Section */}
      <section className="card" id="project-manager" style={{ padding: '2rem', marginBottom: '2.5rem', borderLeft: '5px solid var(--primary)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', flexWrap: 'wrap' }}>
          <img
            src={project.manager.avatar}
            alt={project.manager.name}
            className="avatar avatar-xl"
          />
          <div style={{ flex: 1, minWidth: 240 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
              <span className="badge badge-indigo">Designated Project Manager</span>
              <span className="badge badge-success">Active Lead</span>
            </div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>{project.manager.name}</h2>
            <div style={{ fontSize: '0.9rem', color: 'var(--primary)', fontWeight: 600 }}>{project.manager.role}</div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
              {project.manager.department} &bull; {project.manager.location}
            </div>
          </div>
          <div>
            <a href={`mailto:${project.manager.email}`} className="btn btn-outline btn-sm">
              <Mail size={14} /> {project.manager.email}
            </a>
          </div>
        </div>
      </section>

      {/* All Assigned Team Members */}
      <section id="project-team">
        <h2 style={{ fontSize: '1.25rem', fontWeight: 800, marginBottom: '1.25rem' }}>
          Sprint Contributors & Engineers ({project.members.length})
        </h2>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '1.5rem' }}>
          {project.members.map((member) => {
            const memberTasksCount = projTasks.filter(t => t.assignee.id === member.id).length;
            const isManager = member.id === project.manager.id;

            return (
              <article key={member.id} className="team-card" style={{ textAlign: 'left', padding: '1.5rem' }}>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', marginBottom: '1rem' }}>
                  <img src={member.avatar} alt={member.name} className="avatar avatar-lg" />
                  <div>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>{member.name}</h3>
                    <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)' }}>{member.role}</div>
                    {isManager && <span className="badge badge-indigo" style={{ marginTop: '0.25rem' }}>Project Manager</span>}
                  </div>
                </div>

                <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginBottom: '1rem', lineHeight: 1.4 }}>
                  {member.bio}
                </div>

                <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '0.75rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.78125rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Assigned Project Tasks:</span>
                  <span style={{ fontWeight: 700, color: 'var(--primary)' }}>{memberTasksCount} tasks</span>
                </div>
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
};
