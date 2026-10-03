import React from 'react';
import { Link } from 'react-router-dom';
import {
  Kanban,
  Calendar,
  Users,
  BarChart3,
  Layers,
  ShieldCheck,
  CheckCircle,
  Zap,
  Lock,
  GitBranch,
  ArrowRight
} from 'lucide-react';

export const FeaturesPage: React.FC = () => {
  return (
    <div id="features-page-root" style={{ padding: '3.5rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        {/* Header */}
        <header style={{ textAlign: 'center', marginBottom: '4.5rem' }}>
          <span className="section-eyebrow">Comprehensive Platform Capabilities</span>
          <h1 style={{ fontSize: '2.75rem', fontWeight: 800, marginBottom: '1rem', letterSpacing: '-0.03em' }}>
            Built for velocity, engineered for scale
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: 740, margin: '0 auto' }}>
            Explore how WorkFlowHub provides end-to-end tooling across sprint management, asset repositories, executive analytics, and compliance.
          </p>
        </header>

        {/* Section 1: Kanban & Sprint Management */}
        <section
          id="kanban-workflows"
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
            gap: '3rem',
            alignItems: 'center',
            marginBottom: '5rem',
            padding: '2.5rem',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-xl)'
          }}
        >
          <div>
            <div className="feature-icon-box">
              <Kanban size={26} />
            </div>
            <h2 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Dynamic Kanban & Sprint Planning</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '1rem', lineHeight: 1.6, marginBottom: '1.5rem' }}>
              Structure multi-week sprints, balance workloads with real-time WIP limits, and prioritize tasks with custom tags and priority indicators.
            </p>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '2rem' }}>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Custom status stages: Backlog, Todo, In Progress, In Review, Done</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Drag-and-drop task ordering with instant assigner updates</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Estimated vs completed hours tracking per deliverable</span>
              </li>
            </ul>
            <Link to="/app/tasks" className="btn btn-outline">
              Explore Live Tasks Board &rarr;
            </Link>
          </div>

          <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '2rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
            <h4 style={{ fontWeight: 700, marginBottom: '1rem' }}>Interactive Stage Breakdown</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', borderLeft: '4px solid var(--primary)', boxShadow: 'var(--shadow-xs)' }}>
                <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>Audit marketing page typography</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Assigned to Elena Rostova &bull; Due Aug 20</div>
              </div>
              <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', borderLeft: '4px solid var(--warning)', boxShadow: 'var(--shadow-xs)' }}>
                <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>Develop Hero Section preview animation</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Assigned to Sarah Chen &bull; Due Oct 10</div>
              </div>
              <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', borderLeft: '4px solid var(--success)', boxShadow: 'var(--shadow-xs)' }}>
                <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>Mega-menu navigation rollout</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Completed by Sarah Chen &bull; 18h logged</div>
              </div>
            </div>
          </div>
        </section>

        {/* Section 2: Real-Time Team Collaboration */}
        <section
          id="team-collaboration"
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
            gap: '3rem',
            alignItems: 'center',
            marginBottom: '5rem',
            padding: '2.5rem',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-xl)'
          }}
        >
          <div style={{ order: 2 }}>
            <div className="feature-icon-box">
              <Users size={26} />
            </div>
            <h2 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Team Channels & Unified Communication</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '1rem', lineHeight: 1.6, marginBottom: '1.5rem' }}>
              Eliminate context switching between Slack and Jira. Discuss project tasks directly within dedicated project channels and threads.
            </p>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '2rem' }}>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Project-specific chat channels with automated deployment alerts</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Centralized team directory with roles, emails, and active projects</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Deep link notifications that take you straight to relevant comments</span>
              </li>
            </ul>
            <Link to="/app/messages" className="btn btn-outline">
              View Team Messages &rarr;
            </Link>
          </div>

          <div style={{ order: 1, backgroundColor: 'var(--bg-subtle)', padding: '2rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
            <div style={{ fontSize: '0.8125rem', fontWeight: 700, color: 'var(--primary)', marginBottom: '0.75rem' }}>#proj-website-redesign</div>
            <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', marginBottom: '0.75rem', border: '1px solid var(--border-subtle)' }}>
              <div style={{ fontWeight: 700, fontSize: '0.85rem' }}>Sarah Chen <span style={{ fontSize: '0.7rem', color: 'var(--text-light)', fontWeight: 400 }}>09:15 AM</span></div>
              <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                Just deployed the preview build of the new mega-menu navigation!
              </p>
            </div>
            <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
              <div style={{ fontWeight: 700, fontSize: '0.85rem' }}>Alex Morgan <span style={{ fontSize: '0.7rem', color: 'var(--text-light)', fontWeight: 400 }}>10:04 AM</span></div>
              <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                Great progress! Staging rollout target is next Friday.
              </p>
            </div>
          </div>
        </section>

        {/* Section 3: Productivity Analytics & Reporting */}
        <section
          id="productivity-analytics"
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
            gap: '3rem',
            alignItems: 'center',
            marginBottom: '5rem',
            padding: '2.5rem',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-xl)'
          }}
        >
          <div>
            <div className="feature-icon-box">
              <BarChart3 size={26} />
            </div>
            <h2 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Actionable Productivity & Health Analytics</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '1rem', lineHeight: 1.6, marginBottom: '1.5rem' }}>
              Real-time telemetry gives engineering directors and scrum masters clear visibility into sprint burndown, cycle times, and resource allocation.
            </p>
            <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.75rem', marginBottom: '2rem' }}>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Sprint velocity comparisons across consecutive 2-week sprints</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Individual throughput metrics and logged hour breakdowns</span>
              </li>
              <li style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <CheckCircle size={18} style={{ color: 'var(--primary)' }} />
                <span>Project health scores: budget, deadline risk, and active blockers</span>
              </li>
            </ul>
            <div style={{ display: 'flex', gap: '1rem' }}>
              <Link to="/app/reports/productivity" className="btn btn-primary btn-sm">
                View Productivity Report
              </Link>
              <Link to="/app/reports/project" className="btn btn-secondary btn-sm">
                View Project Health Report
              </Link>
            </div>
          </div>

          <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '2rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
            <h4 style={{ fontWeight: 700, marginBottom: '1rem' }}>Sprint 4 Velocity Snapshot</h4>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
              <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>Total Story Points Shipped</span>
              <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--primary)' }}>48 / 52 pts</span>
            </div>
            <div className="progress-bar-container" style={{ height: '10px', marginBottom: '1.5rem' }}>
              <div className="progress-bar-fill" style={{ width: '92%' }} />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Avg Cycle Time</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>2.4 days</div>
              </div>
              <div style={{ backgroundColor: '#fff', padding: '1rem', borderRadius: '8px', border: '1px solid var(--border-subtle)' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>On-Time Ratio</div>
                <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--success)' }}>96.8%</div>
              </div>
            </div>
          </div>
        </section>

        {/* Section 4: Project Files & Centralized Repositories */}
        <section
          id="project-files-assets"
          style={{
            padding: '2.5rem',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-xl)',
            marginBottom: '5rem'
          }}
        >
          <div style={{ maxWidth: 700, margin: '0 auto', textAlign: 'center', marginBottom: '2.5rem' }}>
            <div className="feature-icon-box" style={{ margin: '0 auto 1.25rem' }}>
              <Layers size={26} />
            </div>
            <h2 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Centralized Project Files & Assets</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '1rem' }}>
              Never dig through lost email threads or expired Dropbox links again. Store Figma canvases, specification PDFs, spreadsheet audits, and archives in context.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Native Document Previews</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                Directly preview design assets and PRD documentation inside the workspace without downloading large files.
              </p>
            </div>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Project-Linked Scoping</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                Files are strictly scoped per project, e.g. <code style={{ backgroundColor: 'var(--bg-subtle)', padding: '2px 6px', borderRadius: '4px' }}>/app/projects/website-redesign/files</code>.
              </p>
            </div>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Audit Log & Versioning</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                Track who uploaded, updated, or removed sensitive specification files with immutable audit stamps.
              </p>
            </div>
          </div>
        </section>

        {/* Section 5: Integrations & Enterprise */}
        <section
          id="integrations"
          style={{
            padding: '3rem 2.5rem',
            backgroundColor: 'var(--bg-subtle)',
            borderRadius: 'var(--radius-xl)',
            border: '1px solid var(--border-subtle)',
            textAlign: 'center'
          }}
        >
          <span className="section-eyebrow">Ecosystem Connectivity</span>
          <h2 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '1rem' }}>
            Integrates seamlessly with your existing tech stack
          </h2>
          <p style={{ color: 'var(--text-secondary)', maxWidth: 640, margin: '0 auto 2.5rem' }}>
            Connect GitHub pull requests, Figma design files, Slack notifications, and Datadog alerts directly to WorkFlowHub tasks.
          </p>

          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap', marginBottom: '2.5rem' }}>
            {['GitHub', 'GitLab', 'Figma', 'Slack', 'Datadog', 'Google Drive', 'Jira Sync', 'ClickUp Import'].map((tool, i) => (
              <span
                key={i}
                style={{
                  backgroundColor: '#ffffff',
                  border: '1px solid var(--border-subtle)',
                  padding: '0.6rem 1.25rem',
                  borderRadius: 'var(--radius-full)',
                  fontWeight: 600,
                  fontSize: '0.875rem',
                  boxShadow: 'var(--shadow-xs)'
                }}
              >
                {tool}
              </span>
            ))}
          </div>

          <div id="enterprise">
            <Link to="/signup" className="btn btn-primary btn-lg">
              Start Free Trial Today <ArrowRight size={18} />
            </Link>
          </div>
        </section>
      </div>
    </div>
  );
};
