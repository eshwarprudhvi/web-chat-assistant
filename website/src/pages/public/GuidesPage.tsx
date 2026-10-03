import React from 'react';
import { Link } from 'react-router-dom';
import { guideArticles } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { Compass, Clock, CheckCircle2, ChevronRight, BookOpen } from 'lucide-react';

export const GuidesPage: React.FC = () => {
  return (
    <div id="guides-page-root" style={{ padding: '3rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1080, margin: '0 auto' }}>
        <Breadcrumbs items={[{ label: 'Resources', path: '/resources' }, { label: 'Guides' }]} />

        <header style={{ marginBottom: '3rem', marginTop: '1rem' }}>
          <h1 style={{ fontSize: '2.5rem', fontWeight: 800, marginBottom: '0.75rem', letterSpacing: '-0.025em' }}>
            WorkFlowHub Implementation Guides
          </h1>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)' }}>
            Practical step-by-step playbooks for setting up sprint boards, managing project assets, and enforcing SOC2 security.
          </p>
        </header>

        <section id="guides-list" style={{ display: 'flex', flexDirection: 'column', gap: '2.5rem' }}>
          {guideArticles.map((guide) => (
            <article
              key={guide.id}
              id={guide.slug}
              className="card"
              style={{ padding: '2.5rem' }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
                <span className={`badge ${guide.difficulty === 'Beginner' ? 'badge-success' : guide.difficulty === 'Intermediate' ? 'badge-warning' : 'badge-danger'}`}>
                  {guide.difficulty} Level
                </span>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Clock size={14} /> {guide.duration}
                </span>
              </div>

              <h2 style={{ fontSize: '1.75rem', fontWeight: 800, marginBottom: '0.75rem' }}>
                {guide.title}
              </h2>
              <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '2rem' }}>
                {guide.description}
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', borderTop: '1px solid var(--border-subtle)', paddingTop: '1.5rem' }}>
                {guide.sections.map((sec, sIdx) => {
                  const slug = sec.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
                  const cleanSlug = sec.title.replace(/^\d+[\.\s]+/, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
                  return (
                    <div
                      key={sIdx}
                      id={cleanSlug}
                      style={{ backgroundColor: 'var(--bg-subtle)', padding: '1.25rem', borderRadius: 'var(--radius-md)' }}
                    >
                      <h3
                        id={slug}
                        style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.4rem', color: 'var(--text-primary)' }}
                      >
                        {sec.title}
                      </h3>
                      <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                        {sec.content}
                      </p>
                    </div>
                  );
                })}
              </div>

              <div style={{ marginTop: '2rem', display: 'flex', gap: '1rem' }}>
                <Link to="/app/dashboard" className="btn btn-primary btn-sm">
                  Apply in Workspace &rarr;
                </Link>
              </div>
            </article>
          ))}
        </section>
      </div>
    </div>
  );
};
