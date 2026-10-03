import React, { useState } from 'react';
import { NavLink, Link } from 'react-router-dom';
import { BrandLogo } from '../common/BrandLogo';
import { useAuth } from '../../context/AuthContext';
import { Menu, X, ArrowRight, LayoutDashboard } from 'lucide-react';

export const PublicNavbar: React.FC = () => {
  const { isAuthenticated } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <header className="public-header" id="public-header">
      <div className="public-nav-container">
        <BrandLogo to="/" />

        <nav aria-label="Main Navigation">
          <ul className="public-nav-links">
            <li>
              <NavLink to="/features" className={({ isActive }) => `public-nav-link ${isActive ? 'active' : ''}`}>
                Features
              </NavLink>
            </li>
            <li>
              <NavLink to="/pricing" className={({ isActive }) => `public-nav-link ${isActive ? 'active' : ''}`}>
                Pricing
              </NavLink>
            </li>
            <li>
              <NavLink to="/resources" className={({ isActive }) => `public-nav-link ${isActive ? 'active' : ''}`}>
                Resources
              </NavLink>
            </li>
            <li>
              <NavLink to="/about" className={({ isActive }) => `public-nav-link ${isActive ? 'active' : ''}`}>
                About
              </NavLink>
            </li>
            <li>
              <NavLink to="/contact" className={({ isActive }) => `public-nav-link ${isActive ? 'active' : ''}`}>
                Contact
              </NavLink>
            </li>
          </ul>
        </nav>

        <div className="public-nav-actions">
          {isAuthenticated ? (
            <Link to="/app/dashboard" className="btn btn-primary btn-sm">
              <LayoutDashboard size={16} /> Go to Workspace
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost btn-sm" id="nav-login-btn">
                Sign In
              </Link>
              <Link to="/signup" className="btn btn-primary btn-sm" id="nav-signup-btn">
                Get Started <ArrowRight size={14} />
              </Link>
            </>
          )}

          {/* Mobile hamburger button */}
          <button
            className="btn btn-ghost btn-icon mobile-menu-toggle"
            style={{ display: 'none' }}
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>
    </header>
  );
};
