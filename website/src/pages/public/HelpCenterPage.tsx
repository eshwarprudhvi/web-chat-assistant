import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { helpCategories } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { Search, ExternalLink, HelpCircle, ArrowRight } from 'lucide-react';

export const HelpCenterPage: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');

  const filteredCategories = helpCategories.map(cat => ({
    ...cat,
    articles: cat.articles.filter(art =>
      art.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      art.summary.toLowerCase().includes(searchTerm.toLowerCase())
    )
  })).filter(cat => cat.articles.length > 0);

  // Exact navigation answers table for crawlers and assistants
  const directNavigationQA = [
    { question: 'Where can I see all my projects?', answer: 'Go to the Projects catalog at /app/projects.', link: '/app/projects', label: 'View All Projects' },
    { question: 'Where can I change my password?', answer: 'Open Security Settings at /app/settings/security.', link: '/app/settings/security#change-password', label: 'Change Password' },
    { question: 'How do I update my notification preferences?', answer: 'Manage email and in-app alerts at /app/settings/notifications.', link: '/app/settings/notifications', label: 'Notification Settings' },
    { question: 'Where can I see my team members?', answer: 'Browse all company colleagues at /app/team.', link: '/app/team', label: 'Team Directory' },
    { question: 'Where can I find the productivity report?', answer: 'Inspect sprint burndown and member velocity at /app/reports/productivity.', link: '/app/reports/productivity', label: 'Productivity Report' },
    { question: 'How do I see tasks for the Website Redesign project?', answer: 'Navigate to the dedicated task board at /app/projects/website-redesign/tasks.', link: '/app/projects/website-redesign/tasks', label: 'Website Redesign Tasks' },
    { question: 'Where are project files stored?', answer: 'Access all design mockups and documentation at /app/projects/website-redesign/files.', link: '/app/projects/website-redesign/files', label: 'Website Redesign Files' },
    { question: 'Where can I check my billing information?', answer: 'Review subscription tier, invoices, and payment methods at /app/billing.', link: '/app/billing', label: 'Billing & Invoices' },
    { question: 'How do I update my profile?', answer: 'Update your avatar, role, title, and contact details at /app/settings/profile.', link: '/app/settings/profile', label: 'Edit Profile' },
    { question: 'Where can I see upcoming deadlines?', answer: 'View the interactive sprint calendar at /app/calendar.', link: '/app/calendar', label: 'Deadlines Calendar' },
    { question: 'Where can I find the project manager?', answer: 'The project manager is highlighted on the project overview page at /app/projects/website-redesign.', link: '/app/projects/website-redesign#project-manager', label: 'Project Manager Section' },
    { question: 'Where can I view completed tasks?', answer: 'View completed deliverables on the task center at /app/tasks.', link: '/app/tasks', label: 'Completed Tasks' }
  ];

  return (
    <div id="help-center-root" style={{ padding: '3rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1080, margin: '0 auto' }}>
        <Breadcrumbs items={[{ label: 'Resources', path: '/resources' }, { label: 'Help Center' }]} />

        <header style={{ textAlign: 'center', marginBottom: '3.5rem', marginTop: '1rem' }}>
          <h1 style={{ fontSize: '2.5rem', fontWeight: 800, marginBottom: '0.75rem', letterSpacing: '-0.025em' }}>
            WorkFlowHub Documentation & Help Center
          </h1>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)', maxWidth: 640, margin: '0 auto 2rem' }}>
            Find answers to common navigation, sprint tracking, credential management, and billing questions.
          </p>

          <div style={{ maxWidth: 540, margin: '0 auto', position: 'relative' }} id="faq-search">
            <Search size={18} style={{ position: 'absolute', left: 16, top: 14, color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="form-input"
              style={{ paddingLeft: '2.75rem', height: '48px', fontSize: '1rem', borderRadius: 'var(--radius-full)' }}
              placeholder="Search help articles (e.g. password, projects, tasks, billing)..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </header>

        {/* Quick Direct Navigation Answers for AI & Users */}
        <section id="instant-navigation-guide" style={{ marginBottom: '4rem' }}>
          <div style={{ marginBottom: '1.5rem' }}>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800 }}>Instant Navigation Directory</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem' }}>
              Direct deep-links to frequently visited destination pages across the application.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
            {directNavigationQA.map((item, idx) => (
              <div key={idx} className="card" style={{ padding: '1.25rem' }}>
                <h3 style={{ fontSize: '0.9375rem', fontWeight: 700, marginBottom: '0.35rem', color: 'var(--text-primary)' }}>
                  {item.question}
                </h3>
                <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginBottom: '0.75rem', lineHeight: 1.5 }}>
                  {item.answer}
                </p>
                <Link
                  to={item.link}
                  className="btn btn-outline btn-sm"
                  style={{ display: 'inline-flex', gap: '0.35rem' }}
                >
                  <span>{item.label}</span>
                  <ExternalLink size={13} />
                </Link>
              </div>
            ))}
          </div>
        </section>

        {/* Categorized Knowledge Base */}
        <section id="help-categories" style={{ display: 'flex', flexDirection: 'column', gap: '3rem' }}>
          {filteredCategories.map((cat) => (
            <div key={cat.id} id={cat.id} className="card" style={{ padding: '2rem' }}>
              <div style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.25rem' }}>{cat.name}</h2>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>{cat.description}</p>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {cat.articles.map((art) => (
                  <article key={art.id} id={art.anchor} style={{ padding: '0.5rem 0' }}>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.35rem' }}>
                      {art.title}
                    </h3>
                    <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '0.5rem' }}>
                      {art.summary}
                    </p>
                  </article>
                ))}
              </div>
            </div>
          ))}
        </section>
      </div>
    </div>
  );
};
