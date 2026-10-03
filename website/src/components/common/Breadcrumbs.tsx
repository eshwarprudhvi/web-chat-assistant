import React from 'react';
import { Link } from 'react-router-dom';
import { ChevronRight, Home } from 'lucide-react';

export interface BreadcrumbItem {
  label: string;
  path?: string;
}

interface BreadcrumbsProps {
  items: BreadcrumbItem[];
}

export const Breadcrumbs: React.FC<BreadcrumbsProps> = ({ items }) => {
  return (
    <nav aria-label="Breadcrumb" className="breadcrumbs">
      <Link to="/app/dashboard" style={{ display: 'inline-flex', alignItems: 'center', color: 'inherit' }} title="Dashboard Home">
        <Home size={14} style={{ marginRight: '4px' }} />
        <span>App</span>
      </Link>
      {items.map((item, index) => (
        <React.Fragment key={index}>
          <ChevronRight size={13} style={{ color: 'var(--text-light)', flexShrink: 0 }} />
          {item.path && index < items.length - 1 ? (
            <Link to={item.path} style={{ color: 'inherit' }}>
              {item.label}
            </Link>
          ) : (
            <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{item.label}</span>
          )}
        </React.Fragment>
      ))}
    </nav>
  );
};
