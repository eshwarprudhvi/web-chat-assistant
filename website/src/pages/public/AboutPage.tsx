import React from 'react';
import { Link } from 'react-router-dom';
import { teamMembers } from '../../data/mockData';
import { Target, Heart, Award, Sparkles, MapPin, ArrowRight } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div id="about-page-root" style={{ padding: '3.5rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        {/* Mission */}
        <section id="mission" style={{ textAlign: 'center', marginBottom: '4.5rem' }}>
          <span className="section-eyebrow">Our Mission & Purpose</span>
          <h1 style={{ fontSize: '2.75rem', fontWeight: 800, marginBottom: '1.25rem', letterSpacing: '-0.03em' }}>
            Empowering teams to build the future without friction
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: 780, margin: '0 auto', lineHeight: 1.7 }}>
            WorkFlowHub was founded with a singular conviction: modern engineering and product teams spend too much time navigating fragmented software and too little time building high-leverage products. We unify task execution, architecture documentation, design files, and team telemetry into an intuitive, ultra-fast workspace.
          </p>
        </section>

        {/* Company Values */}
        <section id="company-values" style={{ marginBottom: '5rem' }}>
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <span className="section-eyebrow">Operating Principles</span>
            <h2 style={{ fontSize: '2rem', fontWeight: 800 }}>The Values That Drive Us</h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '2rem' }}>
              <div className="feature-icon-box">
                <Target size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Radical Transparency</h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                We believe projects thrive when objectives, progress, sprint metrics, and roadblocks are accessible to everyone in real time.
              </p>
            </div>

            <div className="card" style={{ padding: '2rem' }}>
              <div className="feature-icon-box">
                <Sparkles size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Obsessive Craft</h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Every pixel, micro-interaction, keyboard shortcut, and milliseconds of latency matter. We engineer tools that feel joyous to use.
              </p>
            </div>

            <div className="card" style={{ padding: '2rem' }}>
              <div className="feature-icon-box">
                <Heart size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Human-Centered Velocity</h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                High speed should not lead to developer burnout. We protect sustainable pace with healthy WIP limits and automated rituals.
              </p>
            </div>

            <div className="card" style={{ padding: '2rem' }}>
              <div className="feature-icon-box">
                <Award size={22} />
              </div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Uncompromising Security</h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Protecting our customers' intellectual property, code roadmaps, and confidential files is fundamental to every line of code we write.
              </p>
            </div>
          </div>
        </section>

        {/* Leadership & Team */}
        <section id="leadership-team" style={{ marginBottom: '5rem' }}>
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <span className="section-eyebrow">The Builders</span>
            <h2 style={{ fontSize: '2rem', fontWeight: 800 }}>Leadership & Team</h2>
            <p style={{ color: 'var(--text-secondary)' }}>Meet the engineers, designers, and operators powering WorkFlowHub.</p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: '1.5rem' }}>
            {teamMembers.slice(0, 8).map((member) => (
              <div key={member.id} className="team-card">
                <img
                  src={member.avatar}
                  alt={member.name}
                  className="avatar avatar-xl"
                  style={{ margin: '0 auto 1rem', display: 'block' }}
                />
                <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.25rem' }}>{member.name}</h3>
                <div style={{ fontSize: '0.8125rem', color: 'var(--primary)', fontWeight: 600, marginBottom: '0.5rem' }}>
                  {member.role}
                </div>
                <div style={{ fontSize: '0.78125rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                  {member.department} &bull; {member.location}
                </div>
                <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                  {member.bio}
                </p>
              </div>
            ))}
          </div>

          <div style={{ textAlign: 'center', marginTop: '2rem' }}>
            <Link to="/app/team" className="btn btn-outline">
              View Full Team Directory in Workspace &rarr;
            </Link>
          </div>
        </section>

        {/* Global Offices */}
        <section id="global-offices" style={{ backgroundColor: 'var(--bg-subtle)', padding: '3rem 2rem', borderRadius: 'var(--radius-xl)', border: '1px solid var(--border-subtle)' }}>
          <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Global Headquarters & Hubs</h2>
            <p style={{ color: 'var(--text-secondary)' }}>Operating globally with distributed engineering hubs.</p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '1.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <MapPin size={18} style={{ color: 'var(--primary)' }} />
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>San Francisco (HQ)</h3>
              </div>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                450 Mission Street, Suite 1400<br />
                San Francisco, CA 94105<br />
                United States
              </p>
            </div>

            <div className="card" style={{ padding: '1.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <MapPin size={18} style={{ color: 'var(--primary)' }} />
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>New York Hub</h3>
              </div>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                114 5th Avenue, 8th Floor<br />
                New York, NY 10011<br />
                United States
              </p>
            </div>

            <div className="card" style={{ padding: '1.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <MapPin size={18} style={{ color: 'var(--primary)' }} />
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700 }}>London Office</h3>
              </div>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                25 Bank Street, Canary Wharf<br />
                London E14 5JP<br />
                United Kingdom
              </p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};
