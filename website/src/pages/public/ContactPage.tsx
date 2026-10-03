import React, { useState } from 'react';
import { Mail, Phone, MessageSquare, Clock, CheckCircle2, Send, Building } from 'lucide-react';

export const ContactPage: React.FC = () => {
  const [submitted, setSubmitted] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    teamSize: '10-50',
    subject: 'Sales Inquiry',
    message: ''
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div id="contact-page-root" style={{ padding: '3.5rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        <header style={{ textAlign: 'center', marginBottom: '4rem' }}>
          <span className="section-eyebrow">We're Here to Help</span>
          <h1 style={{ fontSize: '2.75rem', fontWeight: 800, marginBottom: '1rem', letterSpacing: '-0.03em' }}>
            Get in touch with the WorkFlowHub team
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: 640, margin: '0 auto' }}>
            Have a question about enterprise plans, custom integrations, or scheduling a product demo? We’d love to connect.
          </p>
        </header>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '3rem', alignItems: 'start' }}>
          {/* Contact Information & Channels */}
          <div id="support-channels">
            <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '1.5rem' }}>Direct Support Channels</h2>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', marginBottom: '2.5rem' }}>
              <div className="card" style={{ padding: '1.25rem', display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div className="feature-icon-box" style={{ margin: 0 }}>
                  <Mail size={20} />
                </div>
                <div>
                  <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>Email Sales & Partnerships</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>For contract pricing, procurement, and billing inquiries.</p>
                  <a href="mailto:sales@workflowhub.io" style={{ fontSize: '0.875rem', fontWeight: 600 }}>sales@workflowhub.io</a>
                </div>
              </div>

              <div className="card" style={{ padding: '1.25rem', display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div className="feature-icon-box" style={{ margin: 0 }}>
                  <MessageSquare size={20} />
                </div>
                <div>
                  <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>Technical Support Helpdesk</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Available 24/7 for Pro and Enterprise subscribers.</p>
                  <a href="mailto:support@workflowhub.io" style={{ fontSize: '0.875rem', fontWeight: 600 }}>support@workflowhub.io</a>
                </div>
              </div>

              <div className="card" style={{ padding: '1.25rem', display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div className="feature-icon-box" style={{ margin: 0 }}>
                  <Phone size={20} />
                </div>
                <div>
                  <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>Call Us Directly</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Monday - Friday, 9:00 AM - 6:00 PM PST.</p>
                  <span style={{ fontSize: '0.875rem', fontWeight: 600, color: 'var(--text-primary)' }}>+1 (800) 555-0199</span>
                </div>
              </div>
            </div>

            <div style={{ backgroundColor: 'var(--bg-subtle)', padding: '1.5rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-subtle)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem', fontWeight: 700 }}>
                <Clock size={16} style={{ color: 'var(--primary)' }} />
                <span>Response Time Commitment</span>
              </div>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', margin: 0 }}>
                Our median response time for customer support tickets is under 18 minutes for Enterprise clients and within 2 hours for standard inquiries.
              </p>
            </div>
          </div>

          {/* Form */}
          <div className="card" style={{ padding: '2.5rem' }} id="contact-form">
            {submitted ? (
              <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
                <CheckCircle2 size={48} style={{ color: 'var(--success)', margin: '0 auto 1rem' }} />
                <h3 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '0.75rem' }}>Message Dispatched!</h3>
                <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
                  Thank you, <strong>{formData.name}</strong>. An account specialist will reach out to <strong>{formData.email}</strong> within 1 business day.
                </p>
                <button className="btn btn-outline" onClick={() => setSubmitted(false)}>
                  Send another message
                </button>
              </div>
            ) : (
              <form onSubmit={handleSubmit}>
                <h2 style={{ fontSize: '1.5rem', fontWeight: 800, marginBottom: '1.5rem' }}>Send Us a Message</h2>

                <div className="form-group">
                  <label className="form-label">Full Name *</label>
                  <input
                    type="text"
                    required
                    className="form-input"
                    placeholder="e.g. Alex Morgan"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Work Email *</label>
                  <input
                    type="email"
                    required
                    className="form-input"
                    placeholder="alex@company.com"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  />
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                  <div className="form-group">
                    <label className="form-label">Company Name</label>
                    <input
                      type="text"
                      className="form-input"
                      placeholder="Acme Corp"
                      value={formData.company}
                      onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Team Size</label>
                    <select
                      className="form-select"
                      value={formData.teamSize}
                      onChange={(e) => setFormData({ ...formData, teamSize: e.target.value })}
                    >
                      <option value="1-10">1 - 10 members</option>
                      <option value="10-50">10 - 50 members</option>
                      <option value="50-200">50 - 200 members</option>
                      <option value="200+">200+ members</option>
                    </select>
                  </div>
                </div>

                <div className="form-group">
                  <label className="form-label">Topic / Inquiry Type</label>
                  <select
                    className="form-select"
                    value={formData.subject}
                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                  >
                    <option value="Sales Inquiry">Enterprise Sales & Pricing</option>
                    <option value="Technical Support">Technical & API Support</option>
                    <option value="Billing">Billing & Invoice Question</option>
                    <option value="Partnership">Technology Partnerships</option>
                  </select>
                </div>

                <div className="form-group">
                  <label className="form-label">Message *</label>
                  <textarea
                    required
                    className="form-textarea"
                    placeholder="Tell us about your team's project management requirements..."
                    rows={4}
                    value={formData.message}
                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                  />
                </div>

                <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '0.5rem' }}>
                  <Send size={16} /> Submit Inquiry
                </button>
              </form>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
