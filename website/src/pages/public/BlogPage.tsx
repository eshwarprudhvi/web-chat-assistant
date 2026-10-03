import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { blogPosts } from '../../data/mockData';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { Clock, Calendar, Tag, ChevronDown, ChevronUp } from 'lucide-react';

export const BlogPage: React.FC = () => {
  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [expandedArticle, setExpandedArticle] = useState<string | null>(null);

  const categories = ['All', 'Engineering', 'Product', 'Agile'];

  const filteredPosts = selectedCategory === 'All'
    ? blogPosts
    : blogPosts.filter(p => p.category === selectedCategory);

  return (
    <div id="blog-page-root" style={{ padding: '3rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1080, margin: '0 auto' }}>
        <Breadcrumbs items={[{ label: 'Resources', path: '/resources' }, { label: 'Blog' }]} />

        <header style={{ marginBottom: '3rem', marginTop: '1rem' }}>
          <h1 style={{ fontSize: '2.5rem', fontWeight: 800, marginBottom: '0.75rem', letterSpacing: '-0.025em' }}>
            WorkFlowHub Engineering & Product Blog
          </h1>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)' }}>
            Deep-dives, architecture blueprints, agile ceremonies, and team scaling lessons from the creators of WorkFlowHub.
          </p>

          {/* Categories Tab Bar */}
          <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }} id="blog-categories">
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`btn btn-sm ${selectedCategory === cat ? 'btn-primary' : 'btn-secondary'}`}
              >
                {cat}
              </button>
            ))}
          </div>
        </header>

        {/* Blog Posts List */}
        <section id="blog-articles" style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          {filteredPosts.map((post) => (
            <article
              key={post.id}
              id={post.slug}
              className="card"
              style={{ padding: '2.25rem', transition: 'border-color var(--transition-fast)' }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
                <span className="badge badge-indigo">{post.category}</span>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Clock size={13} /> {post.readTime}
                </span>
                <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Calendar size={13} /> {post.publishedAt}
                </span>
              </div>

              <h2 style={{ fontSize: '1.6rem', fontWeight: 800, marginBottom: '0.75rem', letterSpacing: '-0.02em' }}>
                {post.title}
              </h2>

              <p style={{ fontSize: '1rem', color: 'var(--text-secondary)', lineHeight: 1.65, marginBottom: '1.25rem' }}>
                {post.excerpt}
              </p>

              {/* Full content expansion */}
              {expandedArticle === post.slug && (
                <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '1.5rem', borderRadius: 'var(--radius-md)', marginBottom: '1.25rem', border: '1px solid var(--border-subtle)' }}>
                  <p style={{ fontSize: '0.95rem', color: 'var(--text-primary)', lineHeight: 1.7, marginBottom: '1rem' }}>
                    {post.content}
                  </p>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    Key takeaway: Consistently tracking cycle times and WIP limits gives engineering organizations high predictability while protecting team morale.
                  </div>
                </div>
              )}

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem', paddingTop: '1.25rem', borderTop: '1px solid var(--border-subtle)' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <img src={post.author.avatar} alt={post.author.name} className="avatar avatar-md" />
                  <div>
                    <div style={{ fontWeight: 700, fontSize: '0.875rem' }}>{post.author.name}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{post.author.title}</div>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={() => setExpandedArticle(expandedArticle === post.slug ? null : post.slug)}
                  >
                    {expandedArticle === post.slug ? (
                      <>Collapse Article <ChevronUp size={14} /></>
                    ) : (
                      <>Read Full Story <ChevronDown size={14} /></>
                    )}
                  </button>
                </div>
              </div>
            </article>
          ))}
        </section>
      </div>
    </div>
  );
};
