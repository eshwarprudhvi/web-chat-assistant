import React, { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { BrandLogo } from '../../components/common/BrandLogo';
import { Lock, Mail, ArrowRight, UserCheck, Sparkles } from 'lucide-react';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const redirectPath = searchParams.get('redirect') || '/app/dashboard';

  const [email, setEmail] = useState('alex.morgan@workflowhub.io');
  const [password, setPassword] = useState('••••••••••••');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    await login(email, password);
    setLoading(false);
    navigate(redirectPath);
  };

  const handleDemoLogin = async () => {
    setLoading(true);
    await login();
    setLoading(false);
    navigate(redirectPath);
  };

  return (
    <div className="auth-wrapper" id="login-page-root">
      <div className="auth-card" id="login-container">
        <div className="auth-header">
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '1.25rem' }}>
            <BrandLogo to="/" />
          </div>
          <h1>Welcome back</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            Sign in to access your projects, tasks, and team workspace.
          </p>
        </div>

        {/* Demo Account Box */}
        <div className="demo-account-box" id="demo-account-info">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontWeight: 700, marginBottom: '0.35rem', color: 'var(--primary)' }}>
            <Sparkles size={16} />
            <span>Pre-Configured Demo Account</span>
          </div>
          <p style={{ margin: '0 0 0.75rem', lineHeight: 1.4 }}>
            Click below for instant 1-click access as <strong>Alex Morgan (Lead Project Manager)</strong> with active sprint projects.
          </p>
          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={handleDemoLogin}
            style={{ width: '100%', gap: '0.4rem' }}
            id="demo-login-btn"
          >
            <UserCheck size={16} /> 1-Click Demo Sign In
          </button>
        </div>

        <form onSubmit={handleLogin} id="login-form">
          <div className="form-group">
            <label className="form-label" htmlFor="email-input">Work Email Address</label>
            <div style={{ position: 'relative' }}>
              <input
                id="email-input"
                type="email"
                required
                className="form-input"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@company.com"
              />
            </div>
          </div>

          <div className="form-group">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.25rem' }}>
              <label className="form-label" htmlFor="password-input">Password</label>
              <Link to="/resources/help#change-password" style={{ fontSize: '0.78125rem' }}>
                Forgot password?
              </Link>
            </div>
            <div style={{ position: 'relative' }}>
              <input
                id="password-input"
                type="password"
                required
                className="form-input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-secondary"
            style={{ width: '100%', marginTop: '0.75rem', fontWeight: 700 }}
            disabled={loading}
            id="submit-login-btn"
          >
            {loading ? 'Authenticating...' : 'Sign In with Credentials'}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '1.75rem', paddingTop: '1.25rem', borderTop: '1px solid var(--border-subtle)', fontSize: '0.875rem' }}>
          Don't have an account yet?{' '}
          <Link to="/signup" style={{ fontWeight: 700 }}>
            Sign up for free
          </Link>
        </div>
      </div>
    </div>
  );
};
