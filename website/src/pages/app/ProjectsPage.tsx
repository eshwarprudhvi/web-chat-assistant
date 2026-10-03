import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { projects as initialProjects, teamMembers, currentUser } from '../../data/mockData';
import { Project } from '../../types';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  FolderKanban,
  Search,
  Plus,
  Filter,
  CheckSquare,
  Users,
  Files,
  Calendar,
  X,
  ArrowRight
} from 'lucide-react';

export const ProjectsPage: React.FC = () => {
  const [projectList, setProjectList] = useState<Project[]>(initialProjects);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [isModalOpen, setIsModalOpen] = useState(false);

  // New Project form state
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');
  const [newCategory, setNewCategory] = useState('Frontend & Mobile');
  const [newDueDate, setNewDueDate] = useState('2026-12-15');

  const filteredProjects = projectList.filter(p => {
    const matchesSearch = p.name.toLowerCase().includes(search.toLowerCase()) ||
                          p.description.toLowerCase().includes(search.toLowerCase()) ||
                          p.tags.some(t => t.toLowerCase().includes(search.toLowerCase()));
    const matchesStatus = statusFilter === 'all' || p.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const handleCreateProject = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;

    const slug = newTitle.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
    const newProj: Project = {
      id: `proj-${Date.now()}`,
      slug: slug || `project-${Date.now()}`,
      name: newTitle,
      category: newCategory,
      description: newDesc || 'Sprint project workspace created by team manager.',
      status: 'planning',
      progress: 0,
      startDate: new Date().toISOString().split('T')[0],
      dueDate: newDueDate,
      manager: currentUser,
      members: [currentUser, teamMembers[1]],
      tags: ['New Sprint', 'Planning'],
      budget: '$25,000',
      client: 'Internal Initiative',
      keyObjectives: ['Finalize scope & specifications', 'Assign sprint resources']
    };

    setProjectList([newProj, ...projectList]);
    setIsModalOpen(false);
    setNewTitle('');
    setNewDesc('');
  };

  return (
    <div id="projects-page-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Projects' }]} />
          <h1 className="page-title">Projects Catalog</h1>
          <p className="page-description">
            Where can I see all my projects? Manage and monitor all <strong>{projectList.length} active initiatives</strong>, budgets, and milestone delivery dates.
          </p>
        </div>
        <button
          className="btn btn-primary"
          onClick={() => setIsModalOpen(true)}
          id="btn-create-project"
        >
          <Plus size={16} /> Create Project
        </button>
      </div>

      {/* Filter and Search Bar */}
      <section className="card" id="project-filters" style={{ padding: '1rem', marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ position: 'relative', flex: 1, minWidth: 260 }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: 12, color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              style={{ paddingLeft: '2.25rem' }}
              placeholder="Search projects by name, description, or tags..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              id="projects-search-input"
            />
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <Filter size={15} style={{ color: 'var(--text-muted)' }} />
            <span style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-muted)' }}>Status:</span>
            <select
              className="form-select"
              style={{ width: 'auto' }}
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              id="projects-status-filter"
            >
              <option value="all">All Statuses ({projectList.length})</option>
              <option value="in_progress">In Progress</option>
              <option value="in_review">In Review</option>
              <option value="planning">Planning</option>
              <option value="completed">Completed</option>
            </select>
          </div>
        </div>
      </section>

      {/* Projects Grid */}
      <section className="projects-grid" id="projects-catalog">
        {filteredProjects.map((proj) => (
          <article key={proj.id} className="project-card" id={`project-${proj.slug}`}>
            <div className="project-card-header">
              <div>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--primary)', textTransform: 'uppercase' }}>
                  {proj.category}
                </span>
                <h2 style={{ margin: '0.25rem 0 0' }}>
                  <Link to={`/app/projects/${proj.slug}`} className="project-card-title">
                    {proj.name}
                  </Link>
                </h2>
              </div>
              <span className={`badge ${proj.status === 'completed' ? 'badge-success' : proj.status === 'in_review' ? 'badge-warning' : 'badge-indigo'}`}>
                {proj.status.replace('_', ' ')}
              </span>
            </div>

            <p className="project-card-desc">
              {proj.description}
            </p>

            {/* Progress Bar */}
            <div style={{ marginBottom: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78125rem', marginBottom: '0.35rem' }}>
                <span style={{ color: 'var(--text-secondary)' }}>Sprint Progress</span>
                <span style={{ fontWeight: 700 }}>{proj.progress}%</span>
              </div>
              <div className="progress-bar-container">
                <div className="progress-bar-fill" style={{ width: `${proj.progress}%` }} />
              </div>
            </div>

            {/* Project Manager & Team */}
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <img
                  src={proj.manager.avatar}
                  alt={proj.manager.name}
                  className="avatar avatar-sm"
                  title={`Project Manager: ${proj.manager.name}`}
                />
                <div style={{ fontSize: '0.75rem' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Lead: </span>
                  <strong>{proj.manager.name}</strong>
                </div>
              </div>

              {/* Members Avatars Stack */}
              <div style={{ display: 'flex', alignItems: 'center' }}>
                {proj.members.slice(0, 3).map((m, idx) => (
                  <img
                    key={m.id}
                    src={m.avatar}
                    alt={m.name}
                    className="avatar avatar-sm"
                    title={m.name}
                    style={{ marginLeft: idx > 0 ? -8 : 0, border: '2px solid #ffffff' }}
                  />
                ))}
                {proj.members.length > 3 && (
                  <span
                    style={{
                      marginLeft: -8,
                      width: 24,
                      height: 24,
                      borderRadius: '50%',
                      backgroundColor: 'var(--bg-subtle)',
                      border: '2px solid #ffffff',
                      fontSize: '0.65rem',
                      fontWeight: 700,
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'var(--text-secondary)'
                    }}
                  >
                    +{proj.members.length - 3}
                  </span>
                )}
              </div>
            </div>

            {/* Sub-Navigation Shortcut Links */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '0.5rem',
                borderTop: '1px solid var(--border-subtle)',
                paddingTop: '0.85rem'
              }}
            >
              <Link
                to={`/app/projects/${proj.slug}/tasks`}
                className="btn btn-ghost btn-sm"
                style={{ fontSize: '0.75rem', padding: '0.35rem 0.2rem' }}
                title="View Project Tasks"
              >
                <CheckSquare size={13} /> Tasks
              </Link>
              <Link
                to={`/app/projects/${proj.slug}/team`}
                className="btn btn-ghost btn-sm"
                style={{ fontSize: '0.75rem', padding: '0.35rem 0.2rem' }}
                title="View Project Team"
              >
                <Users size={13} /> Team
              </Link>
              <Link
                to={`/app/projects/${proj.slug}/files`}
                className="btn btn-ghost btn-sm"
                style={{ fontSize: '0.75rem', padding: '0.35rem 0.2rem' }}
                title="View Project Files"
              >
                <Files size={13} /> Files
              </Link>
            </div>
          </article>
        ))}
      </section>

      {/* New Project Modal */}
      {isModalOpen && (
        <div className="modal-overlay" onClick={() => setIsModalOpen(false)}>
          <div className="modal-container" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 520 }}>
            <div className="card-header">
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800 }}>Create New Project Workspace</h2>
              <button className="btn-ghost btn-icon" onClick={() => setIsModalOpen(false)}>
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleCreateProject} style={{ padding: '1.5rem' }}>
              <div className="form-group">
                <label className="form-label">Project Name *</label>
                <input
                  type="text"
                  required
                  className="form-input"
                  placeholder="e.g. Mobile Client Redesign"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Category</label>
                <select
                  className="form-select"
                  value={newCategory}
                  onChange={(e) => setNewCategory(e.target.value)}
                >
                  <option value="Frontend & Mobile">Frontend & Mobile</option>
                  <option value="Cloud Infrastructure">Cloud Infrastructure</option>
                  <option value="Design System">Design System</option>
                  <option value="Product Platform">Product Platform</option>
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Target Completion Date</label>
                <input
                  type="date"
                  className="form-input"
                  value={newDueDate}
                  onChange={(e) => setNewDueDate(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Project Description</label>
                <textarea
                  className="form-textarea"
                  rows={3}
                  placeholder="State the core deliverables and objectives..."
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                />
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsModalOpen(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Launch Project
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
