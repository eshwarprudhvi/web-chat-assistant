import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, X, FolderKanban, CheckSquare, Users, FileText, Settings, ShieldCheck, CreditCard, ExternalLink } from 'lucide-react';
import { projects, tasks, teamMembers } from '../../data/mockData';

interface GlobalSearchModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const GlobalSearchModal: React.FC<GlobalSearchModalProps> = ({ isOpen, onClose }) => {
  const [query, setQuery] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
    } else {
      setQuery('');
    }
  }, [isOpen]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        if (isOpen) onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  // Search items index
  const cleanQ = query.toLowerCase().trim();

  // Static quick navigation links
  const systemPages = [
    { title: 'Projects Overview', url: '/app/projects', category: 'Pages', icon: FolderKanban },
    { title: 'All Tasks Directory', url: '/app/tasks', category: 'Pages', icon: CheckSquare },
    { title: 'Team Directory', url: '/app/team', category: 'Pages', icon: Users },
    { title: 'Productivity Reports', url: '/app/reports/productivity', category: 'Reports', icon: FileText },
    { title: 'Project Health Report', url: '/app/reports/project', category: 'Reports', icon: FileText },
    { title: 'Security & Change Password', url: '/app/settings/security', category: 'Settings', icon: ShieldCheck },
    { title: 'Notification Preferences', url: '/app/settings/notifications', category: 'Settings', icon: Settings },
    { title: 'Billing & Invoices', url: '/app/billing', category: 'Billing', icon: CreditCard },
    { title: 'User Profile & Bio', url: '/app/settings/profile', category: 'Settings', icon: Users }
  ];

  const filteredSystem = cleanQ ? systemPages.filter(p => p.title.toLowerCase().includes(cleanQ) || p.category.toLowerCase().includes(cleanQ)) : systemPages.slice(0, 5);
  
  const filteredProjects = cleanQ ? projects.filter(p => p.name.toLowerCase().includes(cleanQ) || p.description.toLowerCase().includes(cleanQ)) : projects.slice(0, 3);

  const filteredTasks = cleanQ ? tasks.filter(t => t.title.toLowerCase().includes(cleanQ) || t.tags.some(tag => tag.toLowerCase().includes(cleanQ))).slice(0, 4) : [];

  const handleSelect = (url: string) => {
    navigate(url);
    onClose();
  };

  return (
    <div className="search-modal" onClick={onClose}>
      <div className="search-box" onClick={(e) => e.stopPropagation()}>
        <div className="search-input-header">
          <Search size={20} style={{ color: 'var(--text-muted)' }} />
          <input
            ref={inputRef}
            type="text"
            className="search-input"
            placeholder="Search projects, tasks, reports, settings, or team..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          {query && (
            <button className="btn-ghost btn-sm" onClick={() => setQuery('')} style={{ padding: '4px' }}>
              <X size={16} />
            </button>
          )}
          <span className="kbd-shortcut">ESC</span>
        </div>

        <div className="search-results-list">
          {filteredSystem.length > 0 && (
            <div style={{ marginBottom: '0.75rem' }}>
              <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', padding: '0.4rem 0.75rem' }}>
                Navigation & Quick Links
              </div>
              {filteredSystem.map((item, idx) => {
                const Icon = item.icon;
                return (
                  <div
                    key={idx}
                    className="search-result-item"
                    onClick={() => handleSelect(item.url)}
                    style={{ cursor: 'pointer' }}
                  >
                    <Icon size={16} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                    <div style={{ flex: 1 }}>
                      <span style={{ fontWeight: 600 }}>{item.title}</span>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: '0.5rem' }}>{item.url}</span>
                    </div>
                    <ExternalLink size={13} style={{ color: 'var(--text-light)' }} />
                  </div>
                );
              })}
            </div>
          )}

          {filteredProjects.length > 0 && (
            <div style={{ marginBottom: '0.75rem' }}>
              <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', padding: '0.4rem 0.75rem' }}>
                Projects
              </div>
              {filteredProjects.map((proj) => (
                <div
                  key={proj.id}
                  className="search-result-item"
                  onClick={() => handleSelect(`/app/projects/${proj.slug}`)}
                  style={{ cursor: 'pointer' }}
                >
                  <FolderKanban size={16} style={{ color: 'var(--accent)', flexShrink: 0 }} />
                  <div style={{ flex: 1 }}>
                    <span style={{ fontWeight: 600 }}>{proj.name}</span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: '0.5rem' }}>
                      Manager: {proj.manager.name} ({proj.progress}%)
                    </span>
                  </div>
                  <span className={`badge ${proj.status === 'completed' ? 'badge-success' : 'badge-indigo'}`}>
                    {proj.status.replace('_', ' ')}
                  </span>
                </div>
              ))}
            </div>
          )}

          {filteredTasks.length > 0 && (
            <div>
              <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', padding: '0.4rem 0.75rem' }}>
                Tasks
              </div>
              {filteredTasks.map((t) => (
                <div
                  key={t.id}
                  className="search-result-item"
                  onClick={() => handleSelect(`/app/tasks`)}
                  style={{ cursor: 'pointer' }}
                >
                  <CheckSquare size={16} style={{ color: 'var(--info)', flexShrink: 0 }} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {t.title}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      {t.projectName} &bull; Assignee: {t.assignee.name}
                    </div>
                  </div>
                  <span className={`badge ${t.status === 'done' ? 'badge-success' : 'badge-neutral'}`}>
                    {t.status}
                  </span>
                </div>
              ))}
            </div>
          )}

          {cleanQ && filteredSystem.length === 0 && filteredProjects.length === 0 && filteredTasks.length === 0 && (
            <div style={{ padding: '2rem 1rem', textAlign: 'center', color: 'var(--text-muted)' }}>
              No matches found for "{query}". Try searching for "Projects", "Tasks", "Security", or "Billing".
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
