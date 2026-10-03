import React, { useState } from 'react';
import { Building, Globe, CheckCircle2, AlertTriangle, Download } from 'lucide-react';

export const AccountSettingsPage: React.FC = () => {
  const [workspaceName, setWorkspaceName] = useState('WorkFlowHub Engineering');
  const [workspaceUrl, setWorkspaceUrl] = useState('workflowhub.io/team-eng');
  const [timezone, setTimezone] = useState('America/Los_Angeles (PST)');
  const [saved, setSaved] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div id="account-settings-root">
      <div className="card" style={{ padding: '2rem', marginBottom: '2rem' }}>
        <div style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.3rem', fontWeight: 800 }}>Workspace Organization Settings</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            Configure your team workspace name, custom vanity domain, and localization defaults.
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
            <span>Workspace settings updated!</span>
          </div>
        )}

        <form onSubmit={handleSubmit} id="account-settings-form">
          <div className="form-group">
            <label className="form-label">Workspace Name *</label>
            <input
              type="text"
              required
              className="form-input"
              value={workspaceName}
              onChange={(e) => setWorkspaceName(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Workspace URL Slug</label>
            <input
              type="text"
              className="form-input"
              value={workspaceUrl}
              onChange={(e) => setWorkspaceUrl(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Default Workspace Timezone</label>
            <select
              className="form-select"
              value={timezone}
              onChange={(e) => setTimezone(e.target.value)}
            >
              <option value="America/Los_Angeles (PST)">America/Los Angeles (PST / UTC-8)</option>
              <option value="America/New_York (EST)">America/New York (EST / UTC-5)</option>
              <option value="Europe/London (GMT)">Europe/London (GMT / UTC+0)</option>
              <option value="Asia/Tokyo (JST)">Asia/Tokyo (JST / UTC+9)</option>
            </select>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1.5rem' }}>
            <button type="submit" className="btn btn-primary">
              Save Workspace Settings
            </button>
          </div>
        </form>
      </div>

      {/* Export & Data Management */}
      <div className="card" style={{ padding: '2rem' }}>
        <h3 style={{ fontSize: '1.15rem', fontWeight: 800, marginBottom: '0.5rem' }}>Data Export & Compliance Archives</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
          Download a complete JSON export of all workspace tasks, comments, files metadata, and activity audit trails.
        </p>
        <button className="btn btn-secondary btn-sm" onClick={() => alert('Export queued. A download link will be emailed to you.')}>
          <Download size={14} /> Request Workspace Data Export
        </button>
      </div>
    </div>
  );
};
