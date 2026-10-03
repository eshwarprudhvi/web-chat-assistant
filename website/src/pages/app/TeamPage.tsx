import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { teamMembers } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  Users,
  Search,
  Mail,
  Phone,
  MapPin,
  MessageSquare,
  ShieldCheck,
  Briefcase
} from 'lucide-react';

export const TeamPage: React.FC = () => {
  const [search, setSearch] = useState('');
  const [selectedDept, setSelectedDept] = useState('All');

  const departments = ['All', 'Engineering', 'Product Management', 'Product Design', 'Infrastructure', 'Security', 'Operations', 'Growth'];

  const filteredMembers = teamMembers.filter((m) => {
    const matchesDept = selectedDept === 'All' || m.department === selectedDept;
    const matchesSearch = m.name.toLowerCase().includes(search.toLowerCase()) ||
                          m.role.toLowerCase().includes(search.toLowerCase()) ||
                          m.title.toLowerCase().includes(search.toLowerCase()) ||
                          m.email.toLowerCase().includes(search.toLowerCase());
    return matchesDept && matchesSearch;
  });

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'var(--success)';
      case 'busy': return 'var(--danger)';
      case 'away': return 'var(--warning)';
      default: return 'var(--text-light)';
    }
  };

  return (
    <div id="team-page-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Team Directory' }]} />
          <h1 className="page-title">Organization Team Directory</h1>
          <p className="page-description">
            Where can I see my team's members? Complete organizational directory of <strong>{teamMembers.length} coworkers</strong>, leads, departments, and active responsibilities.
          </p>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <section className="card" id="team-filters" style={{ padding: '1rem', marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ position: 'relative', flex: 1, minWidth: 260 }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: 12, color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              style={{ paddingLeft: '2.25rem' }}
              placeholder="Search team by name, title, department, or email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              id="team-search-input"
            />
          </div>

          <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {departments.map((dept) => (
              <button
                key={dept}
                className={`btn btn-sm ${selectedDept === dept ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setSelectedDept(dept)}
              >
                {dept}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Team Cards Grid */}
      <section className="team-grid" id="team-directory">
        {filteredMembers.map((member) => (
          <article key={member.id} className="team-card" id={`member-${member.id}`}>
            <div style={{ position: 'relative', display: 'inline-block', marginBottom: '1rem' }}>
              <img src={member.avatar} alt={member.name} className="avatar avatar-xl" />
              <span
                style={{
                  position: 'absolute',
                  bottom: 2,
                  right: 4,
                  width: 14,
                  height: 14,
                  borderRadius: '50%',
                  backgroundColor: getStatusColor(member.status),
                  border: '2px solid #ffffff'
                }}
                title={`Status: ${member.status}`}
              />
            </div>

            <h2 style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '0.2rem' }}>{member.name}</h2>
            <div style={{ fontSize: '0.8125rem', color: 'var(--primary)', fontWeight: 600, marginBottom: '0.25rem' }}>
              {member.role}
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
              {member.department} &bull; {member.location}
            </div>

            <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '1.25rem', minHeight: 48 }}>
              {member.bio}
            </p>

            <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1rem', display: 'flex', flexDirection: 'column', gap: '0.4rem', textAlign: 'left', fontSize: '0.78125rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)' }}>
                <Mail size={13} style={{ color: 'var(--text-light)' }} />
                <span>{member.email}</span>
              </div>
              {member.phone && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)' }}>
                  <Phone size={13} style={{ color: 'var(--text-light)' }} />
                  <span>{member.phone}</span>
                </div>
              )}
            </div>

            <div style={{ marginTop: '1.25rem' }}>
              <Link to="/app/messages" className="btn btn-secondary btn-sm" style={{ width: '100%' }}>
                <MessageSquare size={14} /> Send Direct Message
              </Link>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
};
