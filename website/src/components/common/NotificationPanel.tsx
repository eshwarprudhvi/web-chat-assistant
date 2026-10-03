import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Check, Bell, Shield, FolderKanban, CheckSquare, CreditCard } from 'lucide-react';
import { notifications as initialNotifications } from '../../data/mockData';
import { NotificationItem } from '../../types';

interface NotificationPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

export const NotificationPanel: React.FC<NotificationPanelProps> = ({ isOpen, onClose }) => {
  const [items, setItems] = useState<NotificationItem[]>(initialNotifications);

  if (!isOpen) return null;

  const markAllRead = () => {
    setItems(items.map(n => ({ ...n, read: true })));
  };

  const getIcon = (type: NotificationItem['type']) => {
    switch (type) {
      case 'security': return <Shield size={16} style={{ color: 'var(--danger)' }} />;
      case 'billing': return <CreditCard size={16} style={{ color: 'var(--warning)' }} />;
      case 'project': return <FolderKanban size={16} style={{ color: 'var(--accent)' }} />;
      default: return <CheckSquare size={16} style={{ color: 'var(--primary)' }} />;
    }
  };

  return (
    <div className="notification-dropdown" id="notification-panel">
      <div className="notification-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Bell size={16} style={{ color: 'var(--primary)' }} />
          <h4 style={{ fontSize: '0.9375rem', fontWeight: 700 }}>Notifications</h4>
          <span className="badge badge-indigo">
            {items.filter(i => !i.read).length} new
          </span>
        </div>
        <button
          className="btn-ghost btn-sm"
          style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem' }}
          onClick={markAllRead}
        >
          <Check size={12} style={{ marginRight: '3px' }} /> Mark all read
        </button>
      </div>

      <div className="notification-list">
        {items.map((n) => (
          <Link
            key={n.id}
            to={n.link}
            className={`notification-item ${!n.read ? 'unread' : ''}`}
            onClick={onClose}
          >
            <div style={{ marginTop: '2px' }}>{getIcon(n.type)}</div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                {n.title}
              </div>
              <div style={{ fontSize: '0.78125rem', color: 'var(--text-secondary)', marginTop: '2px', lineHeight: 1.4 }}>
                {n.message}
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text-light)', marginTop: '4px' }}>
                {n.timestamp}
              </div>
            </div>
          </Link>
        ))}
      </div>

      <div style={{ padding: '0.65rem', textAlign: 'center', borderTop: '1px solid var(--border-subtle)', backgroundColor: 'var(--bg-subtle)' }}>
        <Link
          to="/app/settings/notifications"
          onClick={onClose}
          style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--primary)' }}
        >
          Manage notification settings &rarr;
        </Link>
      </div>
    </div>
  );
};
