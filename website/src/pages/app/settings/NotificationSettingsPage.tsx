import React, { useState } from 'react';
import { Bell, Mail, MessageSquare, CheckCircle2, Shield } from 'lucide-react';

export const NotificationSettingsPage: React.FC = () => {
  const [emailDigest, setEmailDigest] = useState('daily');
  const [notifyOnAssign, setNotifyOnAssign] = useState(true);
  const [notifyOnComment, setNotifyOnComment] = useState(true);
  const [notifyOnMilestone, setNotifyOnMilestone] = useState(true);
  const [notifyOnSecurity, setNotifyOnSecurity] = useState(true);
  const [slackSync, setSlackSync] = useState(true);
  const [saved, setSaved] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div id="notification-settings-root">
      <div className="card" style={{ padding: '2rem' }}>
        <div style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.3rem', fontWeight: 800 }}>Notification Preferences</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            How do I update my notification preferences? Control when, where, and how frequently you receive task updates, sprint alerts, and emails.
          </p>
        </div>

        {saved && (
          <div
            style={{
              backgroundColor: 'var(--success-bg)',
              border: '1px solid var(--success-border)',
              color: '#065f46',
              padding: '0.75rem 1rem',
              borderRadius: 'var(--radius-md)',
              marginBottom: '1.5rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              fontSize: '0.875rem',
              fontWeight: 600
            }}
          >
            <CheckCircle2 size={18} />
            <span>Notification preferences updated successfully!</span>
          </div>
        )}

        <form onSubmit={handleSubmit} id="notification-settings-form">
          {/* Email Digest Frequency */}
          <div style={{ marginBottom: '2rem' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Mail size={16} style={{ color: 'var(--primary)' }} />
              <span>Email Digest Schedule</span>
            </h3>
            <p style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
              Choose how often WorkFlowHub sends automated task summaries to your inbox.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="radio"
                  name="emailDigest"
                  value="instant"
                  checked={emailDigest === 'instant'}
                  onChange={(e) => setEmailDigest(e.target.value)}
                />
                <span><strong>Instant Notifications:</strong> Send email as soon as an event occurs</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="radio"
                  name="emailDigest"
                  value="daily"
                  checked={emailDigest === 'daily'}
                  onChange={(e) => setEmailDigest(e.target.value)}
                />
                <span><strong>Daily Morning Digest (Recommended):</strong> Consolidated 8:00 AM PST email summary</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="radio"
                  name="emailDigest"
                  value="weekly"
                  checked={emailDigest === 'weekly'}
                  onChange={(e) => setEmailDigest(e.target.value)}
                />
                <span><strong>Weekly Rollup:</strong> Monday sprint summary</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="radio"
                  name="emailDigest"
                  value="never"
                  checked={emailDigest === 'never'}
                  onChange={(e) => setEmailDigest(e.target.value)}
                />
                <span><strong>Do Not Send Email Digests:</strong> In-app notifications only</span>
              </label>
            </div>
          </div>

          {/* In-App Alerts Triggers */}
          <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: '1.75rem', marginBottom: '2rem' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <Bell size={16} style={{ color: 'var(--primary)' }} />
              <span>Event Triggers</span>
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="checkbox"
                  checked={notifyOnAssign}
                  onChange={(e) => setNotifyOnAssign(e.target.checked)}
                />
                <span>Notify me when a task or review is assigned to me</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="checkbox"
                  checked={notifyOnComment}
                  onChange={(e) => setNotifyOnComment(e.target.checked)}
                />
                <span>Notify me when I am mentioned (@alex) in comments or project threads</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="checkbox"
                  checked={notifyOnMilestone}
                  onChange={(e) => setNotifyOnMilestone(e.target.checked)}
                />
                <span>Notify me on project milestones (e.g. Website Redesign reached 68%)</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', cursor: 'pointer', fontSize: '0.875rem' }}>
                <input
                  type="checkbox"
                  checked={notifyOnSecurity}
                  onChange={(e) => setNotifyOnSecurity(e.target.checked)}
                />
                <span>Security alerts (new device logins, password changes, API token generation)</span>
              </label>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', borderTop: '1px solid var(--border-subtle)', paddingTop: '1.5rem' }}>
            <button type="submit" className="btn btn-primary" id="btn-save-notifications">
              Save Notification Preferences
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
