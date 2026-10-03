import React, { useState } from 'react';
import { useParams, Link, NavLink } from 'react-router-dom';
import { projects, tasks as initialTasks } from '../../data/mockData';
import { Task, TaskStatus } from '../../types';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  FolderKanban,
  CheckSquare,
  Users,
  Files,
  Plus,
  Clock,
  Tag,
  AlertCircle,
  CheckCircle2
} from 'lucide-react';

export const ProjectTasksPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();
  const project = projects.find(p => p.slug === projectId || p.id === projectId);

  const [taskList, setTaskList] = useState<Task[]>(initialTasks);
  const [priorityFilter, setPriorityFilter] = useState<string>('all');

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

  const projTasks = taskList.filter(t => t.projectId === project.id || t.projectName === project.name)
    .filter(t => priorityFilter === 'all' || t.priority === priorityFilter);

  const columns: { status: TaskStatus; label: string; badgeClass: string; id: string }[] = [
    { status: 'todo', label: 'To Do', badgeClass: 'badge-neutral', id: 'todo-column' },
    { status: 'in_progress', label: 'In Progress', badgeClass: 'badge-indigo', id: 'in-progress-column' },
    { status: 'in_review', label: 'In Review', badgeClass: 'badge-warning', id: 'in-review-column' },
    { status: 'done', label: 'Completed Tasks', badgeClass: 'badge-success', id: 'completed-tasks' }
  ];

  return (
    <div id="project-tasks-view">
      <Breadcrumbs items={[
        { label: 'Projects', path: '/app/projects' },
        { label: project.name, path: `/app/projects/${project.slug}` },
        { label: 'Tasks' }
      ]} />

      <div className="page-header" style={{ marginTop: '0.75rem', marginBottom: '1.25rem' }}>
        <div>
          <h1 className="page-title">{project.name} &bull; Task Board</h1>
          <p className="page-description">
            How do I see the tasks for the {project.name} project? Track all <strong>{projTasks.length} sprint work items</strong>, backlog items, and review workflows.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <select
            className="form-select"
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            style={{ width: 'auto' }}
            id="priority-filter-select"
          >
            <option value="all">All Priorities</option>
            <option value="urgent">Urgent</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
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

      {/* Kanban Board Columns */}
      <section className="kanban-board" id="project-tasks">
        {columns.map((col) => {
          const colTasks = projTasks.filter(t => t.status === col.status);

          return (
            <div key={col.status} className="kanban-column" id={col.id}>
              <div className="kanban-column-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <h2 style={{ fontSize: '0.9375rem', fontWeight: 700 }}>{col.label}</h2>
                  <span className={`badge ${col.badgeClass}`}>{colTasks.length}</span>
                </div>
              </div>

              <div className="kanban-tasks-list">
                {colTasks.length > 0 ? (
                  colTasks.map((t) => (
                    <article key={t.id} className="task-card" id={`task-${t.id}`}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.4rem' }}>
                        <span className={`badge ${t.priority === 'urgent' ? 'badge-danger' : t.priority === 'high' ? 'badge-warning' : 'badge-neutral'}`} style={{ fontSize: '0.6875rem' }}>
                          {t.priority}
                        </span>
                        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Due {t.dueDate}</span>
                      </div>

                      <h3 className="task-title">{t.title}</h3>

                      <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', lineHeight: 1.4, marginBottom: '0.75rem' }}>
                        {t.description}
                      </p>

                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', marginBottom: '0.75rem' }}>
                        {t.tags.map((tag, tagI) => (
                          <span key={tagI} style={{ fontSize: '0.6875rem', backgroundColor: 'var(--bg-subtle)', padding: '0.15rem 0.45rem', borderRadius: '4px', color: 'var(--text-secondary)' }}>
                            #{tag}
                          </span>
                        ))}
                      </div>

                      <footer className="task-footer">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                          <img src={t.assignee.avatar} alt={t.assignee.name} className="avatar avatar-sm" />
                          <span style={{ fontWeight: 600, fontSize: '0.75rem' }}>{t.assignee.name}</span>
                        </div>
                        {t.completedHours !== undefined && (
                          <span style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                            <Clock size={12} /> {t.completedHours}h logged
                          </span>
                        )}
                      </footer>
                    </article>
                  ))
                ) : (
                  <div style={{ padding: '2rem 1rem', textAlign: 'center', color: 'var(--text-light)', fontSize: '0.8125rem' }}>
                    No tasks in this column
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </section>
    </div>
  );
};
