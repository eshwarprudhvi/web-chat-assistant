import React from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Compass, HelpCircle, FileText, ArrowRight, Sparkles, Terminal } from 'lucide-react';
import { blogPosts, guideArticles } from '../../data/mockData';

export const ResourcesHubPage: React.FC = () => {
  return (
    <div id="resources-hub-root" style={{ padding: '3.5rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        <header style={{ textAlign: 'center', marginBottom: '4rem' }}>
          <span className="section-eyebrow">Knowledge Center</span>
          <h1 style={{ fontSize: '2.75rem', fontWeight: 800, marginBottom: '1rem', letterSpacing: '-0.03em' }}>
            WorkFlowHub Resource Hub
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: 680, margin: '0 auto' }}>
            Explore guides, technical deep-dives, video tutorials, and API documentation to help your team succeed.
          </p>
        </header>

        {/* Categories Cards */}
        <section id="resource-categories" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '2rem', marginBottom: '5rem' }}>
          <div className="card card-hoverable" style={{ padding: '2.25rem' }}>
            <div className="feature-icon-box">
              <FileText size={26} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.75rem' }}>Engineering & Agile Blog</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem', lineHeight: 1.6, marginBottom: '1.75rem' }}>
              Articles on agile sprint planning, design tokens, async engineering workflows, and multi-cloud scaling.
            </p>
            <Link to="/resources/blog" className="btn btn-outline" id="link-resource-blog">
              Browse Blog Posts ({blogPosts.length}) <ArrowRight size={16} />
            </Link>
          </div>

          <div className="card card-hoverable" style={{ padding: '2.25rem' }}>
            <div className="feature-icon-box">
              <Compass size={26} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.75rem' }}>Implementation Guides</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem', lineHeight: 1.6, marginBottom: '1.75rem' }}>
              Step-by-step masterclasses on sprint rituals, asset versioning, and enterprise 2FA compliance.
            </p>
            <Link to="/resources/guides" className="btn btn-outline" id="link-resource-guides">
              View All Guides ({guideArticles.length}) <ArrowRight size={16} />
            </Link>
          </div>

          <div className="card card-hoverable" style={{ padding: '2.25rem' }}>
            <div className="feature-icon-box">
              <HelpCircle size={26} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.75rem' }}>Help Center & Knowledge Base</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem', lineHeight: 1.6, marginBottom: '1.75rem' }}>
              Frequently asked questions, troubleshooting tips, navigation assistance, and account settings guides.
            </p>
            <Link to="/resources/help" className="btn btn-outline" id="link-resource-help">
              Search Knowledge Base <ArrowRight size={16} />
            </Link>
          </div>
        </section>

        {/* Featured Content Highlights */}
        <section id="featured-resources">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '2rem' }}>
            <div>
              <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Featured Articles & Playbooks</h2>
              <p style={{ color: 'var(--text-secondary)' }}>Handpicked reading for engineering leaders and scrum masters</p>
            </div>
            <Link to="/resources/blog" style={{ fontWeight: 600 }}>View all &rarr;</Link>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
            {blogPosts.slice(0, 3).map((post) => (
              <article key={post.id} className="card card-hoverable" style={{ padding: '1.75rem', display: 'flex', flexDirection: 'column' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                  <span className="badge badge-indigo">{post.category}</span>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{post.readTime}</span>
                </div>
                <h3 style={{ fontSize: '1.15rem', fontWeight: 700, marginBottom: '0.75rem', lineHeight: 1.4 }}>
                  <Link to={`/resources/blog#${post.slug}`} style={{ color: 'inherit' }}>
                    {post.title}
                  </Link>
                </h3>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '1.25rem', flexGrow: 1 }}>
                  {post.excerpt}
                </p>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
                  <img src={post.author.avatar} alt={post.author.name} className="avatar avatar-sm" />
                  <div style={{ fontSize: '0.78125rem' }}>
                    <div style={{ fontWeight: 600 }}>{post.author.name}</div>
                    <div style={{ color: 'var(--text-muted)' }}>{post.publishedAt}</div>
                  </div>
                </div>
              </article>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
};
