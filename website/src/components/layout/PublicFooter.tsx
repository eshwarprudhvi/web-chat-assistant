import React from 'react';
import { Link } from 'react-router-dom';
import { BrandLogo } from '../common/BrandLogo';
import { Shield, Globe } from 'lucide-react';

const GithubIcon: React.FC<{ size?: number }> = ({ size = 20 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.403 5.403 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4" />
    <path d="M9 18c-4.51 2-5-2-7-2" />
  </svg>
);

const TwitterIcon: React.FC<{ size?: number }> = ({ size = 20 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M22 4s-.7 2.1-2 3.4c1.6 10-9.4 17.3-18 11.6 2.2.1 4.4-.6 6-2C3 15.5.5 9.6 3 5c2.2 2.6 5.6 4.1 9 4-.9-4.2 4-6.6 7-3.8 1.1 0 3-1.2 3-1.2z" />
  </svg>
);

const LinkedinIcon: React.FC<{ size?: number }> = ({ size = 20 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z" />
    <rect width="4" height="12" x="2" y="9" />
    <circle cx="4" cy="4" r="2" />
  </svg>
);

export const PublicFooter: React.FC = () => {
  return (
    <footer className="public-footer" id="public-footer">
      <div className="footer-container">
        <div className="footer-brand">
          <BrandLogo to="/" />
          <p>
            The unified project management, task tracking, and team collaboration workspace designed for modern engineering and product teams.
          </p>
          <div style={{ display: 'flex', gap: '1rem', marginTop: '1.25rem' }}>
            <a href="https://github.com" target="_blank" rel="noreferrer" className="footer-link" aria-label="GitHub">
              <GithubIcon size={20} />
            </a>
            <a href="https://twitter.com" target="_blank" rel="noreferrer" className="footer-link" aria-label="Twitter">
              <TwitterIcon size={20} />
            </a>
            <a href="https://linkedin.com" target="_blank" rel="noreferrer" className="footer-link" aria-label="LinkedIn">
              <LinkedinIcon size={20} />
            </a>
          </div>
        </div>

        <div>
          <h4 className="footer-heading">Product</h4>
          <ul className="footer-links">
            <li><Link to="/features" className="footer-link">Core Features</Link></li>
            <li><Link to="/pricing" className="footer-link">Pricing Plans</Link></li>
            <li><Link to="/app/dashboard" className="footer-link">Interactive Workspace</Link></li>
            <li><Link to="/features#integrations" className="footer-link">Integrations</Link></li>
            <li><Link to="/features#enterprise" className="footer-link">Enterprise Security</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="footer-heading">Resources</h4>
          <ul className="footer-links">
            <li><Link to="/resources" className="footer-link">Resource Hub</Link></li>
            <li><Link to="/resources/blog" className="footer-link">Engineering Blog</Link></li>
            <li><Link to="/resources/guides" className="footer-link">Implementation Guides</Link></li>
            <li><Link to="/resources/help" className="footer-link">Help & Documentation</Link></li>
            <li><Link to="/resources/help#faq" className="footer-link">Frequently Asked Questions</Link></li>
          </ul>
        </div>

        <div>
          <h4 className="footer-heading">Company</h4>
          <ul className="footer-links">
            <li><Link to="/about" className="footer-link">About WorkFlowHub</Link></li>
            <li><Link to="/about#team" className="footer-link">Leadership & Team</Link></li>
            <li><Link to="/contact" className="footer-link">Contact Sales & Support</Link></li>
            <li><Link to="/login" className="footer-link">Sign In</Link></li>
            <li><Link to="/signup" className="footer-link">Create Account</Link></li>
          </ul>
        </div>
      </div>

      <div className="footer-bottom">
        <div>
          &copy; {new Date().getFullYear()} WorkFlowHub Inc. All rights reserved. SOC-2 Type II Certified.
        </div>
        <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
            <Shield size={14} style={{ color: 'var(--success)' }} /> 99.99% System SLA Uptime
          </span>
          <Link to="/resources/help" className="footer-link">Privacy Policy</Link>
          <Link to="/resources/help" className="footer-link">Terms of Service</Link>
        </div>
      </div>
    </footer>
  );
};
