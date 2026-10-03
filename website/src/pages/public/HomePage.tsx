import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CheckCircle2,
  Zap,
  Kanban,
  BarChart3,
  Users,
  ShieldCheck,
  ChevronDown,
  Sparkles,
  Layers,
  Clock,
  Play
} from 'lucide-react';
import { projects } from '../../data/mockData';

export const HomePage: React.FC = () => {
  const [activeFaq, setActiveFaq] = useState<number | null>(0);

  const faqs = [
    {
      q: 'What is WorkFlowHub and who is it designed for?',
      a: 'WorkFlowHub is an all-in-one project management and team collaboration workspace tailored for engineering, product, and design teams. It combines Kanban boards, Gantt timelines, real-time velocity analytics, and centralized asset management into a unified interface.'
    },
    {
      q: 'Can I test WorkFlowHub without setting up a backend server?',
      a: 'Yes! WorkFlowHub provides an interactive live demo account with realistic projects, sprint tasks, team directories, and productivity telemetry pre-populated.'
    },
    {
      q: 'How does WorkFlowHub handle deep project navigation?',
      a: 'Every project, task board, team member list, file repository, and settings pane has a permanent semantic URL. Deep links allow AI assistants and collaborators to navigate directly to specific sub-resources.'
    },
    {
      q: 'Does WorkFlowHub support enterprise single sign-on (SSO)?',
      a: 'Yes, WorkFlowHub Enterprise supports SAML 2.0 and SCIM directory sync with Okta, Microsoft Azure AD, Google Workspace, and OneLogin.'
    },
    {
      q: 'Can we migrate existing data from Jira, Asana, or Trello?',
      a: 'Absolutely. We offer 1-click import wizards that preserve task hierarchies, tags, assignees, custom fields, and file attachments.'
    }
  ];

  return (
    <div id="homepage-root">
      {/* Hero Section */}
      <section className="hero-section" id="hero">
        <div className="hero-container">
          <div className="hero-pill">
            <Sparkles size={15} style={{ color: 'var(--primary)' }} />
            <span>Introducing WorkFlowHub 3.0 &bull; Built for High-Velocity Teams</span>
          </div>

          <h1 className="hero-title">
            Orchestrate complex projects with <span className="hero-gradient-text">effortless velocity.</span>
          </h1>

          <p className="hero-subtitle">
            The modern project management and team collaboration platform. Replace fragmented tools with one fast, unified workspace for tasks, roadmaps, documentation, and real-time reports.
          </p>

          <div className="hero-actions">
            <Link to="/signup" className="btn btn-primary btn-lg" id="hero-get-started-btn">
              Start Free Trial <ArrowRight size={18} />
            </Link>
            <Link to="/app/dashboard" className="btn btn-secondary btn-lg" id="hero-live-demo-btn">
              <Play size={16} style={{ fill: 'currentColor' }} /> Explore Live Demo
            </Link>
          </div>

          {/* Interactive Workspace Mockup Preview */}
          <div className="hero-mockup-wrapper" id="product-overview">
            <div className="mockup-header">
              <div className="mockup-dot dot-red" />
              <div className="mockup-dot dot-yellow" />
              <div className="mockup-dot dot-green" />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginLeft: '0.5rem', fontFamily: 'monospace' }}>
                https://workflowhub.io/app/projects/website-redesign
              </span>
            </div>

            <div className="mockup-body">
              {/* Mini sidebar preview */}
              <div style={{ borderRight: '1px solid var(--border-subtle)', paddingRight: '1rem' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--primary)', marginBottom: '0.75rem' }}>
                  ACTIVE PROJECTS
                </div>
                {projects.slice(0, 3).map((p) => (
                  <div
                    key={p.id}
                    style={{
                      padding: '0.5rem 0.65rem',
                      borderRadius: '6px',
                      backgroundColor: p.slug === 'website-redesign' ? 'var(--primary-light)' : 'transparent',
                      color: p.slug === 'website-redesign' ? 'var(--primary)' : 'var(--text-secondary)',
                      fontSize: '0.8125rem',
                      fontWeight: 600,
                      marginBottom: '0.35rem',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem'
                    }}
                  >
                    <Kanban size={14} />
                    <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{p.name}</span>
                  </div>
                ))}
              </div>

              {/* Mini project view preview */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                  <div>
                    <h3 style={{ fontSize: '1.1rem', fontWeight: 800 }}>Website Redesign Sprint 4</h3>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Project Manager: Alex Morgan &bull; Due Nov 15, 2026</p>
                  </div>
                  <span className="badge badge-success">68% Completed</span>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.75rem' }}>
                  <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '0.75rem', borderRadius: '8px' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>TO DO (4)</div>
                    <div style={{ backgroundColor: '#fff', padding: '0.6rem', borderRadius: '6px', border: '1px solid var(--border-subtle)', fontSize: '0.75rem', fontWeight: 600 }}>
                      Performance Web Vitals Audit
                    </div>
                  </div>
                  <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '0.75rem', borderRadius: '8px' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--primary)', marginBottom: '0.5rem' }}>IN PROGRESS (3)</div>
                    <div style={{ backgroundColor: '#fff', padding: '0.6rem', borderRadius: '6px', border: '1px solid var(--border-subtle)', fontSize: '0.75rem', fontWeight: 600 }}>
                      Hero Interactive Canvas
                    </div>
                  </div>
                  <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '0.75rem', borderRadius: '8px' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--success)', marginBottom: '0.5rem' }}>COMPLETED (8)</div>
                    <div style={{ backgroundColor: '#fff', padding: '0.6rem', borderRadius: '6px', border: '1px solid var(--border-subtle)', fontSize: '0.75rem', fontWeight: 600 }}>
                      Mega Menu Navigation
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Overview */}
      <section className="features-section" id="features-overview">
        <div className="section-header">
          <span className="section-eyebrow">Enterprise Grade Engine</span>
          <h2 className="section-title">Built for how modern teams actually work</h2>
          <p className="section-desc">
            Everything your team needs to plan, track, and ship high-impact deliverables without context-switching.
          </p>
        </div>

        <div className="feature-cards-grid">
          <article className="feature-card" id="feature-kanban">
            <div className="feature-icon-box">
              <Kanban size={24} />
            </div>
            <h3 className="feature-title">Dynamic Kanban & Timeline Boards</h3>
            <p className="feature-text">
              Visualize task workflows with customizable sprint columns, work-in-progress (WIP) caps, and drag-and-drop prioritization.
            </p>
          </article>

          <article className="feature-card" id="feature-collaboration">
            <div className="feature-icon-box">
              <Users size={24} />
            </div>
            <h3 className="feature-title">Cross-Functional Team Collaboration</h3>
            <p className="feature-text">
              Real-time messaging channels, threaded task discussions, team directories, and role-based access control.
            </p>
          </article>

          <article className="feature-card" id="feature-analytics">
            <div className="feature-icon-box">
              <BarChart3 size={24} />
            </div>
            <h3 className="feature-title">Real-Time Productivity Telemetry</h3>
            <p className="feature-text">
              Automated sprint velocity tracking, burndown projections, completed hours breakdown, and project health indicators.
            </p>
          </article>

          <article className="feature-card" id="feature-automation">
            <div className="feature-icon-box">
              <Zap size={24} />
            </div>
            <h3 className="feature-title">Workflow Automation Triggers</h3>
            <p className="feature-text">
              Automate routine status transitions, SLA breach alerts, reviewer assignments, and GitHub pull request synchronization.
            </p>
          </article>

          <article className="feature-card" id="feature-assets">
            <div className="feature-icon-box">
              <Layers size={24} />
            </div>
            <h3 className="feature-title">Centralized Project File Repositories</h3>
            <p className="feature-text">
              Store design mockups, specification PDFs, and data spreadsheets directly inside each project space with instant previewing.
            </p>
          </article>

          <article className="feature-card" id="feature-security">
            <div className="feature-icon-box">
              <ShieldCheck size={24} />
            </div>
            <h3 className="feature-title">Enterprise Security & SOC-2 Compliance</h3>
            <p className="feature-text">
              Enforce two-factor authentication (2FA), active session auditing, granular workspace roles, and SAML 2.0 single sign-on.
            </p>
          </article>
        </div>
      </section>

      {/* How It Works */}
      <section className="how-it-works-section" id="how-it-works">
        <div className="section-header">
          <span className="section-eyebrow">Seamless Onboarding</span>
          <h2 className="section-title">How WorkFlowHub powers team alignment</h2>
          <p className="section-desc">Three straightforward steps to streamline execution across your organization.</p>
        </div>

        <div className="steps-grid">
          <div className="step-card" id="step-1">
            <div className="step-number">01</div>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '0.75rem' }}>Create Workspace & Projects</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              Set up dedicated project spaces, assign project managers, define budgets, and configure sprint milestones.
            </p>
          </div>

          <div className="step-card" id="step-2">
            <div className="step-number">02</div>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '0.75rem' }}>Assign Tasks & Collaborate</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              Break deliverables down into actionable tasks, assign owners, set deadlines, and attach design files.
            </p>
          </div>

          <div className="step-card" id="step-3">
            <div className="step-number">03</div>
            <h3 style={{ fontSize: '1.2rem', marginBottom: '0.75rem' }}>Track Velocity & Deliver</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
              Monitor sprint burndown and real-time team productivity reports to eliminate bottlenecks and hit deadlines.
            </p>
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="testimonials-section" id="testimonials">
        <div className="section-header">
          <span className="section-eyebrow">Customer Stories</span>
          <h2 className="section-title">Trusted by engineering leaders worldwide</h2>
        </div>

        <div className="testimonials-grid">
          <article className="testimonial-card">
            <p className="testimonial-quote">
              "WorkFlowHub replaced four disjointed tools for our 85-person engineering department. The deep linking to specific project tasks and files alone saved us hours of hunting every week."
            </p>
            <div className="testimonial-author">
              <img
                src="https://images.unsplash.com/photo-1580489944761-15a19d654956?w=100&auto=format&fit=crop&q=80"
                alt="Sarah Chen"
                className="avatar avatar-md"
              />
              <div>
                <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Sarah Chen</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Staff Frontend Architect, Stripe</div>
              </div>
            </div>
          </article>

          <article className="testimonial-card">
            <p className="testimonial-quote">
              "The productivity and sprint burndown reporting gives our executive board complete visibility without micromanaging developers. It's the cleanest UI we've ever used."
            </p>
            <div className="testimonial-author">
              <img
                src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&auto=format&fit=crop&q=80"
                alt="Marcus Brody"
                className="avatar avatar-md"
              />
              <div>
                <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Marcus Brody</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>VP of Engineering, Datadog</div>
              </div>
            </div>
          </article>

          <article className="testimonial-card">
            <p className="testimonial-quote">
              "Design ops and frontend alignment has never been this smooth. Centralizing our Figma specs right next to task boards cut our rework by over 35% in our first two quarters."
            </p>
            <div className="testimonial-author">
              <img
                src="https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=100&auto=format&fit=crop&q=80"
                alt="Elena Rostova"
                className="avatar avatar-md"
              />
              <div>
                <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Elena Rostova</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Head of Design, Figma</div>
              </div>
            </div>
          </article>
        </div>
      </section>

      {/* Pricing Preview */}
      <section className="pricing-section" id="pricing-preview">
        <div className="section-header">
          <span className="section-eyebrow">Transparent Pricing</span>
          <h2 className="section-title">Plans that scale with your team</h2>
          <p className="section-desc">Start free for up to 5 members, then upgrade when your team grows.</p>
        </div>

        <div className="pricing-cards-grid">
          <div className="pricing-card">
            <h3 className="pricing-tier-name">Starter</h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>For small teams and side projects</p>
            <div className="pricing-price-box">
              <span className="pricing-currency">$</span>
              <span className="pricing-amount">0</span>
              <span className="pricing-period">/ forever</span>
            </div>
            <ul className="pricing-feature-list">
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Up to 5 team members</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> 3 active projects</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Standard Kanban boards</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Community support</li>
            </ul>
            <Link to="/signup" className="btn btn-secondary" style={{ width: '100%' }}>
              Get Started Free
            </Link>
          </div>

          <div className="pricing-card featured">
            <span className="pricing-featured-badge">Most Popular</span>
            <h3 className="pricing-tier-name">Pro Team</h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>For growing businesses and fast delivery</p>
            <div className="pricing-price-box">
              <span className="pricing-currency">$</span>
              <span className="pricing-amount">19</span>
              <span className="pricing-period">/ user / mo</span>
            </div>
            <ul className="pricing-feature-list">
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Unlimited team members & projects</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Advanced Gantt & Sprint Planning</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Real-time productivity analytics</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Centralized project file storage (100GB)</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Priority email & chat support</li>
            </ul>
            <Link to="/signup" className="btn btn-primary" style={{ width: '100%' }}>
              Start 14-Day Free Trial
            </Link>
          </div>

          <div className="pricing-card">
            <h3 className="pricing-tier-name">Enterprise</h3>
            <p style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>For large scale organizations requiring compliance</p>
            <div className="pricing-price-box">
              <span className="pricing-currency">$</span>
              <span className="pricing-amount">39</span>
              <span className="pricing-period">/ user / mo</span>
            </div>
            <ul className="pricing-feature-list">
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Everything in Pro</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> SAML 2.0 SSO (Okta, Azure, Ping)</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Custom SLA & dedicated account manager</li>
              <li className="pricing-feature-item"><CheckCircle2 size={16} style={{ color: 'var(--success)' }} /> Immutable audit logs & SOC-2 compliance</li>
            </ul>
            <Link to="/contact" className="btn btn-secondary" style={{ width: '100%' }}>
              Contact Sales
            </Link>
          </div>
        </div>

        <div style={{ textAlign: 'center', marginTop: '2.5rem' }}>
          <Link to="/pricing" className="btn-outline btn" style={{ padding: '0.65rem 1.5rem' }}>
            View Full Feature Comparison Matrix &rarr;
          </Link>
        </div>
      </section>

      {/* FAQ Accordion */}
      <section className="faq-section" id="faq">
        <div className="section-header">
          <span className="section-eyebrow">Got Questions?</span>
          <h2 className="section-title">Frequently Asked Questions</h2>
        </div>

        <div className="faq-list">
          {faqs.map((faq, idx) => (
            <div key={idx} className="faq-item">
              <button
                className="faq-question"
                onClick={() => setActiveFaq(activeFaq === idx ? null : idx)}
                aria-expanded={activeFaq === idx}
              >
                <span>{faq.q}</span>
                <ChevronDown
                  size={18}
                  style={{
                    transform: activeFaq === idx ? 'rotate(180deg)' : 'none',
                    transition: 'transform var(--transition-fast)'
                  }}
                />
              </button>
              {activeFaq === idx && (
                <div className="faq-answer">
                  {faq.a}
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-banner" id="cta">
        <div className="cta-container">
          <h2 className="cta-title">Ready to elevate your team's velocity?</h2>
          <p className="cta-desc">
            Join thousands of product and engineering teams delivering high-impact projects on time with WorkFlowHub.
          </p>
          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link to="/signup" className="btn btn-primary btn-lg" style={{ backgroundColor: '#ffffff', color: 'var(--primary)' }}>
              Create Free Workspace
            </Link>
            <Link to="/app/dashboard" className="btn btn-outline btn-lg" style={{ borderColor: '#ffffff', color: '#ffffff' }}>
              Launch Interactive Demo
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};
