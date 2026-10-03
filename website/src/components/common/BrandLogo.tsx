import React from 'react';
import { Link } from 'react-router-dom';
import { Layers } from 'lucide-react';

interface BrandLogoProps {
  to?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const BrandLogo: React.FC<BrandLogoProps> = ({ to = '/', size = 'md' }) => {
  return (
    <Link to={to} className="brand-logo" title="WorkFlowHub Home">
      <div className="brand-logo-icon">
        <Layers size={size === 'sm' ? 18 : size === 'lg' ? 26 : 20} strokeWidth={2.4} />
      </div>
      <span style={{ fontSize: size === 'sm' ? '1.1rem' : size === 'lg' ? '1.45rem' : '1.25rem' }}>
        WorkFlow<span style={{ color: 'var(--primary)' }}>Hub</span>
      </span>
    </Link>
  );
};
