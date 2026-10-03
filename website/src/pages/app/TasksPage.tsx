import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { tasks as initialTasks, teamMembers, projects } from '../../data/mockData';
import { Task, TaskStatus } from '../../types';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  CheckSquare,
  Search,
  Filter,
  CheckCircle2,
  Clock,
  Plus,
  FolderKanban,
  Tag
} from 'lucide-react';

export const TasksPage: React.FC = () => {
  const [taskList, setTaskList] = useState<Task[]>(initialTasks);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [assigneeFilter, setAssigneeFilter] = useState<string>('all');

  const filteredTasks = taskList.filter((t) => {
    const matchesSearch = t.title.toLowerCase().includes(search.toLowerCase()) ||
                          t.description.toLowerCase().includes(search.toLowerCase()) ||
                          (t.projectName && t.projectName.toLowerCase().includes(search.toLowerCase()));
    const matchesStatus = statusFilter === 'all' || t.status === statusFilter;
    const matchesAssignee = assigneeFilter === 'all' || t.assignee.id === assigneeFilter;
    return matchesSearch && matchesStatus && matchesAssignee;
  });

  const completedTasks = taskList.filter(t => t.status === 'done');

  return (
    <div id="all-tasks-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Tasks Directory' }]} />
          <h1 className="page-title">Workspace Tasks Master Directory</h1>
          <p className="page-description">
            Where can I view completed tasks and active work items? Consolidated ledger of <strong>{taskList.length} deliverables</strong> across all projects.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            className={`btn ${statusFilter === 'done' ? 'btn-primary' : 'btn-secondary'} btn-sm`}
            onClick={() => setStatusFilter(statusFilter === 'done' ? 'all' : 'done')}
            id="quick-filter-completed-tasks"
          >
            <CheckCircle2 size={16} /> Completed Tasks Only ({completedTasks.length})
          </button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <section className="card" id="task-filters-section" style={{ padding: '1rem', marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center' }}>
          <div style={{ position: 'relative', flex: 1, minWidth: 260 }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: 12, color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              style={{ paddingLeft: '2.25rem' }}
              placeholder="Search tasks by title, project, or description..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              id="tasks-search-input"
            />
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <select
              className="form-select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              id="tasks-status-select"
            >
              <option value="all">All Statuses ({taskList.length})</option>
              <option value="todo">To Do</option>
              <option value="in_progress">In Progress</option>
              <option value="in_review">In Review</option>
              <option value="done">Completed / Done ({completedTasks.length})</option>
            </select>

            <select
              className="form-select"
              value={assigneeFilter}
              onChange={(e) => setAssigneeFilter(e.target.value)}
              id="tasks-assignee-select"
            >
              <option value="all">All Assignees</option>
              {teamMembers.map((m) => (
                <option key={m.id} value={m.id}>{m.name}</option>
              ))}
            </select>
          </div>
        </div>
      </section>

      {/* Dedicated Section for Completed Tasks (Answers: "Where can I view completed tasks?") */}
      {statusFilter === 'done' && (
        <div
          id="completed-tasks"
          style={{
            backgroundColor: 'var(--success-bg)',
            border: '1px solid var(--success-border)',
            borderRadius: 'var(--radius-lg)',
            padding: '1rem 1.25rem',
            marginBottom: '1.5rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between'
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <CheckCircle2 size={20} style={{ color: 'var(--success)' }} />
            <span style={{ fontWeight: 700, color: '#065f46' }}>
              Showing {completedTasks.length} Completed Tasks
            </span>
          </div>
          <button
            className="btn btn-ghost btn-sm"
            style={{ color: '#065f46', fontWeight: 600 }}
            onClick={() => setStatusFilter('all')}
          >
            Clear filter
          </button>
        </div>
      )}

      {/* Tasks Table */}
      <section className="card" id="task-directory-table">
        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '40%' }}>Task Deliverable</th>
                <th style={{ width: '20%' }}>Project Space</th>
                <th style={{ width: '15%' }}>Assignee</th>
                <th style={{ width: '10%' }}>Priority</th>
                <th style={{ width: '15%' }}>Status & Due Date</th>
              </tr>
            </thead>
            <tbody>
              {filteredTasks.length > 0 ? (
                filteredTasks.map((t) => (
                  <tr key={t.id} id={`row-task-${t.id}`}>
                    <td>
                      <div>
                        <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-primary)' }}>
                          {t.title}
                        </div>
                        <div style={{ fontSize: '0.78125rem', color: 'var(--text-secondary)', marginTop: '2px', lineHeight: 1.4 }}>
                          {t.description}
                        </div>
                      </div>
                    </td>
                    <td>
                      <Link
                        to={`/app/projects/${projects.find(p => p.id === t.projectId)?.slug || 'website-redesign'}`}
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', fontWeight: 600, fontSize: '0.8125rem' }}
                      >
                        <FolderKanban size={13} /> {t.projectName}
                      </Link>
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <img src={t.assignee.avatar} alt={t.assignee.name} className="avatar avatar-sm" />
                        <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{t.assignee.name}</span>
                      </div>
                    </td>
                    <td>
                      <span className={`badge ${t.priority === 'urgent' ? 'badge-danger' : t.priority === 'high' ? 'badge-warning' : 'badge-neutral'}`}>
                        {t.priority}
                      </span>
                    </td>
                    <td>
                      <div>
                        <span className={`badge ${t.status === 'done' ? 'badge-success' : t.status === 'in_progress' ? 'badge-indigo' : 'badge-neutral'}`}>
                          {t.status.replace('_', ' ')}
                        </span>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '3px' }}>
                          Due {t.dueDate}
                        </div>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                    No tasks found matching your active filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
