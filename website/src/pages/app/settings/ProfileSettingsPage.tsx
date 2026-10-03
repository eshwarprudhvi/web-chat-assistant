import React, { useState } from 'react';
import { useAuth } from '../../../context/AuthContext';
import { currentUser } from '../../../data/mockData';
import { User, CheckCircle2, Camera } from 'lucide-react';

export const ProfileSettingsPage: React.FC = () => {
  const { user } = useAuth();
  const [saved, setSaved] = useState(false);

  const [formData, setFormData] = useState({
    name: user?.name || currentUser.name,
    email: user?.email || currentUser.email,
    title: user?.title || currentUser.title,
    department: user?.department || currentUser.department,
    phone: user?.phone || currentUser.phone || '',
    location: user?.location || currentUser.location || '',
    bio: user?.bio || currentUser.bio || ''
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div id="profile-settings-root">
      <div className="card" style={{ padding: '2rem' }}>
        <div style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.3rem', fontWeight: 800 }}>Personal Profile</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            How do I update my profile? Edit your personal information, job title, contact details, and bio visible to your teammates.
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
            <span>Profile changes saved successfully!</span>
          </div>
        )}

        <form onSubmit={handleSubmit} id="profile-settings-form">
          {/* Avatar Section */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', marginBottom: '2rem' }}>
            <div style={{ position: 'relative' }}>
              <img
                src={user?.avatar || currentUser.avatar}
                alt={formData.name}
                className="avatar avatar-xl"
              />
              <button
                type="button"
                className="btn btn-secondary btn-icon"
                style={{ position: 'absolute', bottom: -4, right: -4, borderRadius: '50%', padding: '6px' }}
                title="Change Avatar"
              >
                <Camera size={14} />
              </button>
            </div>
            <div>
              <div style={{ fontWeight: 700, fontSize: '0.9375rem' }}>Profile Photo</div>
              <div style={{ fontSize: '0.78125rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                PNG, JPG or WebP up to 5MB.
              </div>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Full Name *</label>
              <input
                type="text"
                required
                className="form-input"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Work Email Address</label>
              <input
                type="email"
                disabled
                className="form-input"
                value={formData.email}
                style={{ backgroundColor: 'var(--bg-subtle)', cursor: 'not-allowed' }}
              />
              <span className="form-helper">Managed by your organization administrator.</span>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Job Title</label>
              <input
                type="text"
                className="form-input"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Department</label>
              <input
                type="text"
                className="form-input"
                value={formData.department}
                onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Phone Number</label>
              <input
                type="text"
                className="form-input"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Office / Location</label>
              <input
                type="text"
                className="form-input"
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">About / Bio</label>
            <textarea
              className="form-textarea"
              rows={3}
              value={formData.bio}
              onChange={(e) => setFormData({ ...formData, bio: e.target.value })}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1.5rem' }}>
            <button type="submit" className="btn btn-primary" id="btn-save-profile">
              Save Profile Changes
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
