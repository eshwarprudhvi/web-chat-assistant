import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { projects, tasks } from '../../data/mockData';
import { Calendar as CalendarIcon, ChevronLeft, ChevronRight, Clock, AlertCircle } from 'lucide-react';

export const CalendarPage: React.FC = () => {
  const [currentMonth, setCurrentMonth] = useState('October 2026');

  // Realistic milestones for October 2026
  const calendarDays = Array.from({ length: 35 }, (_, i) => {
    const dayNum = (i - 3) + 1; // Offset for starting weekday
    return {
      date: dayNum > 0 && dayNum <= 31 ? dayNum : null,
      isCurrentMonth: dayNum > 0 && dayNum <= 31
    };
  });

  const scheduledEvents: { [key: number]: { title: string; project: string; type: 'urgent' | 'high' | 'normal'; url: string }[] } = {
    10: [
      { title: 'Hero Preview Animation Staging', project: 'Website Redesign', type: 'high', url: '/app/projects/website-redesign/tasks' },
      { title: 'Productivity Chart Review', project: 'Analytics Pipeline', type: 'normal', url: '/app/reports/productivity' }
    ],
    12: [
      { title: 'Mobile Deep-linking PR Review', project: 'Mobile App v2.0', type: 'normal', url: '/app/projects/mobile-app-v2/tasks' }
    ],
    14: [
      { title: 'Brand Guidelines PDF Sign-off', project: 'Brand Identity', type: 'high', url: '/app/projects/brand-identity-refresh' }
    ],
    18: [
      { title: 'SQLite Offline Engine Milestone', project: 'Mobile App v2.0', type: 'urgent', url: '/app/projects/mobile-app-v2/tasks' }
    ],
    20: [
      { title: 'Brand Identity Delivery Due', project: 'Brand Identity', type: 'urgent', url: '/app/projects/brand-identity-refresh' }
    ],
    25: [
      { title: 'EKS Cluster Provisioning in EU', project: 'Cloud Migration', type: 'urgent', url: '/app/projects/q3-cloud-migration' }
    ],
    28: [
      { title: 'Cross-browser Lighthouse Audit', project: 'Website Redesign', type: 'urgent', url: '/app/projects/website-redesign/tasks' }
    ]
  };

  return (
    <div id="calendar-page-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Calendar & Deadlines' }]} />
          <h1 className="page-title">Sprint Deadlines & Milestones</h1>
          <p className="page-description">
            Where can I see upcoming deadlines? View scheduled deliverable targets, sprint kickoffs, and launch milestones across all active projects.
          </p>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', backgroundColor: '#ffffff', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-md)', padding: '0.25rem 0.5rem' }}>
            <button className="btn-ghost btn-icon" onClick={() => {}} title="Previous Month">
              <ChevronLeft size={16} />
            </button>
            <span style={{ fontWeight: 700, fontSize: '0.9rem', padding: '0 0.75rem' }}>{currentMonth}</span>
            <button className="btn-ghost btn-icon" onClick={() => {}} title="Next Month">
              <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </div>

      {/* Main Calendar Grid */}
      <section className="card" id="sprint-calendar" style={{ padding: '1rem', marginBottom: '2rem' }}>
        <div className="calendar-grid">
          {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((d) => (
            <div key={d} className="calendar-header-day">
              {d}
            </div>
          ))}

          {calendarDays.map((cell, idx) => {
            const events = cell.date ? scheduledEvents[cell.date] || [] : [];

            return (
              <div
                key={idx}
                className="calendar-cell"
                style={{ backgroundColor: cell.isCurrentMonth ? '#ffffff' : '#f8fafc', opacity: cell.isCurrentMonth ? 1 : 0.45 }}
              >
                <div className="calendar-date-num">{cell.date || ''}</div>
                {events.map((ev, ei) => (
                  <Link
                    key={ei}
                    to={ev.url}
                    className="calendar-event"
                    style={{
                      backgroundColor: ev.type === 'urgent' ? 'var(--danger-bg)' : ev.type === 'high' ? 'var(--warning-bg)' : 'var(--primary-light)',
                      color: ev.type === 'urgent' ? 'var(--danger)' : ev.type === 'high' ? '#b45309' : 'var(--primary)',
                      border: `1px solid ${ev.type === 'urgent' ? 'var(--danger-border)' : ev.type === 'high' ? 'var(--warning-border)' : 'rgba(79, 70, 229, 0.2)'}`
                    }}
                    title={`${ev.title} (${ev.project})`}
                  >
                    {ev.title}
                  </Link>
                ))}
              </div>
            );
          })}
        </div>
      </section>

      {/* Upcoming Milestones List for Quick Retrieval */}
      <section className="card" id="upcoming-deadlines-list" style={{ padding: '1.5rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 800, marginBottom: '1rem' }}>
          Chronological Upcoming Deliverables
        </h2>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {Object.entries(scheduledEvents).map(([day, evList]) => (
            evList.map((ev, i) => (
              <div
                key={`${day}-${i}`}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '0.75rem 1rem',
                  backgroundColor: 'var(--bg-subtle)',
                  borderRadius: 'var(--radius-md)'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                  <div style={{ fontWeight: 800, fontSize: '1.1rem', color: 'var(--primary)', width: 60 }}>
                    Oct {day}
                  </div>
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{ev.title}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Project: {ev.project}</div>
                  </div>
                </div>

                <Link to={ev.url} className="btn btn-outline btn-sm">
                  View in Project &rarr;
                </Link>
              </div>
            ))
          ))}
        </div>
      </section>
    </div>
  );
};
