import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Check, X, HelpCircle, ArrowRight, ShieldCheck } from 'lucide-react';

export const PricingPage: React.FC = () => {
  const [annualBilling, setAnnualBilling] = useState(true);

  const plans = [
    {
      name: 'Starter',
      description: 'Ideal for early-stage teams or small internal tools projects.',
      price: 0,
      period: 'forever',
      features: [
        'Up to 5 team members',
        '3 active projects',
        'Standard Kanban task boards',
        '1 GB file attachment storage',
        'Community support forums',
        'Basic activity stream'
      ],
      notIncluded: [
        'Advanced Gantt & Sprint Planning',
        'Real-time productivity analytics',
        'SAML 2.0 Single Sign-On',
        'Dedicated account manager'
      ],
      ctaText: 'Get Started Free',
      ctaLink: '/signup',
      featured: false
    },
    {
      name: 'Pro',
      description: 'Engineered for high-velocity teams needing velocity analytics and sprint management.',
      price: annualBilling ? 15 : 19,
      period: 'user / month',
      features: [
        'Unlimited team members',
        'Unlimited active projects',
        'Kanban, Gantt & Calendar views',
        '50 GB file storage',
        'Productivity & velocity reporting',
        'Cross-project task filters',
        'Priority email & chat support',
        'Custom workflow triggers'
      ],
      notIncluded: [
        'SAML 2.0 Single Sign-On',
        'Dedicated account manager'
      ],
      ctaText: 'Start 14-Day Free Trial',
      ctaLink: '/signup',
      featured: true
    },
    {
      name: 'Enterprise',
      description: 'Tailored for large organizations requiring SOC-2 compliance, SAML SSO, and bespoke SLAs.',
      price: annualBilling ? 31 : 39,
      period: 'user / month',
      features: [
        'Everything in Pro',
        'Unlimited file storage & bandwidth',
        'SAML 2.0 SSO (Okta, Azure, Ping)',
        'SCIM automated user provisioning',
        'SOC-2 Type II audit report access',
        'Immutable compliance audit logging',
        '99.99% uptime guarantee SLA',
        'Dedicated Technical Account Manager'
      ],
      notIncluded: [],
      ctaText: 'Contact Enterprise Sales',
      ctaLink: '/contact',
      featured: false
    }
  ];

  const featureMatrix = [
    { feature: 'Active Projects', starter: '3 projects', pro: 'Unlimited', enterprise: 'Unlimited' },
    { feature: 'Team Members', starter: '5 members', pro: 'Unlimited', enterprise: 'Unlimited' },
    { feature: 'Kanban Boards', starter: true, pro: true, enterprise: true },
    { feature: 'Gantt & Timeline', starter: false, pro: true, enterprise: true },
    { feature: 'Productivity Reports', starter: false, pro: true, enterprise: true },
    { feature: 'Project Health Telemetry', starter: false, pro: true, enterprise: true },
    { feature: 'Project File Repository', starter: '1 GB', pro: '50 GB', enterprise: 'Unlimited' },
    { feature: 'Two-Factor Auth (2FA)', starter: true, pro: true, enterprise: true },
    { feature: 'SAML 2.0 Single Sign-On', starter: false, pro: false, enterprise: true },
    { feature: 'Uptime SLA', starter: '99.0%', pro: '99.5%', enterprise: '99.99%' },
    { feature: 'Audit Log Exports', starter: false, pro: false, enterprise: true }
  ];

  return (
    <div id="pricing-page-root" style={{ padding: '3.5rem 1.5rem 5rem' }}>
      <div style={{ maxWidth: 1180, margin: '0 auto' }}>
        {/* Header */}
        <header style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
          <span className="section-eyebrow">Flexible & Predictable</span>
          <h1 style={{ fontSize: '2.75rem', fontWeight: 800, marginBottom: '1rem', letterSpacing: '-0.03em' }}>
            Predictable pricing for high-performing teams
          </h1>
          <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', maxWidth: 650, margin: '0 auto 2rem' }}>
            Choose the plan that suits your team. No hidden fees, instant activation, and hassle-free cancellation.
          </p>

          {/* Toggle */}
          <div className="pricing-toggle-wrapper" id="billing-options">
            <span style={{ fontWeight: !annualBilling ? 700 : 500, color: !annualBilling ? 'var(--text-primary)' : 'var(--text-muted)' }}>
              Monthly Billing
            </span>
            <div
              className={`toggle-switch ${annualBilling ? 'active' : ''}`}
              onClick={() => setAnnualBilling(!annualBilling)}
              role="button"
              aria-label="Toggle annual billing discount"
            >
              <div className="toggle-slider" />
            </div>
            <span style={{ fontWeight: annualBilling ? 700 : 500, color: annualBilling ? 'var(--text-primary)' : 'var(--text-muted)' }}>
              Annual Billing
            </span>
            <span className="badge badge-success">Save 20%</span>
          </div>
        </header>

        {/* Pricing Cards */}
        <section className="pricing-cards-grid" id="pricing-tiers" style={{ marginBottom: '5rem' }}>
          {plans.map((plan, i) => (
            <div key={i} className={`pricing-card ${plan.featured ? 'featured' : ''}`}>
              {plan.featured && <span className="pricing-featured-badge">Recommended</span>}
              <h2 className="pricing-tier-name">{plan.name}</h2>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', minHeight: '40px' }}>
                {plan.description}
              </p>

              <div className="pricing-price-box">
                <span className="pricing-currency">$</span>
                <span className="pricing-amount">{plan.price}</span>
                <span className="pricing-period">/ {plan.period}</span>
              </div>

              <Link
                to={plan.ctaLink}
                className={`btn ${plan.featured ? 'btn-primary' : 'btn-secondary'}`}
                style={{ width: '100%', marginBottom: '1.5rem' }}
              >
                {plan.ctaText}
              </Link>

              <ul className="pricing-feature-list">
                {plan.features.map((feat, fi) => (
                  <li key={fi} className="pricing-feature-item">
                    <Check size={16} style={{ color: 'var(--success)', flexShrink: 0 }} />
                    <span>{feat}</span>
                  </li>
                ))}
                {plan.notIncluded.map((feat, nfi) => (
                  <li key={nfi} className="pricing-feature-item" style={{ color: 'var(--text-light)', opacity: 0.65 }}>
                    <X size={16} style={{ color: 'var(--text-light)', flexShrink: 0 }} />
                    <span>{feat}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>

        {/* Feature Comparison Matrix */}
        <section id="feature-comparison-matrix" style={{ marginBottom: '5rem' }}>
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <h2 style={{ fontSize: '2rem', fontWeight: 800 }}>Complete Feature Comparison</h2>
            <p style={{ color: 'var(--text-secondary)' }}>Detailed breakdown of all tier entitlements</p>
          </div>

          <div className="data-table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th style={{ width: '40%' }}>Feature / Capability</th>
                  <th style={{ width: '20%' }}>Starter</th>
                  <th style={{ width: '20%' }}>Pro Team</th>
                  <th style={{ width: '20%' }}>Enterprise</th>
                </tr>
              </thead>
              <tbody>
                {featureMatrix.map((row, idx) => (
                  <tr key={idx}>
                    <td style={{ fontWeight: 600 }}>{row.feature}</td>
                    <td>
                      {typeof row.starter === 'boolean' ? (
                        row.starter ? <Check size={18} style={{ color: 'var(--success)' }} /> : <X size={18} style={{ color: 'var(--text-light)' }} />
                      ) : (
                        <span>{row.starter}</span>
                      )}
                    </td>
                    <td>
                      {typeof row.pro === 'boolean' ? (
                        row.pro ? <Check size={18} style={{ color: 'var(--success)' }} /> : <X size={18} style={{ color: 'var(--text-light)' }} />
                      ) : (
                        <span style={{ fontWeight: 600, color: 'var(--primary)' }}>{row.pro}</span>
                      )}
                    </td>
                    <td>
                      {typeof row.enterprise === 'boolean' ? (
                        row.enterprise ? <Check size={18} style={{ color: 'var(--success)' }} /> : <X size={18} style={{ color: 'var(--text-light)' }} />
                      ) : (
                        <span style={{ fontWeight: 700 }}>{row.enterprise}</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Pricing FAQ */}
        <section id="pricing-faq">
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Billing & Subscription FAQs</h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Can I switch plans later?</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                Yes, you can upgrade or downgrade anytime under <Link to="/app/billing">Billing Settings</Link>. Unused time will automatically be prorated.
              </p>
            </div>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.5rem' }}>What payment methods are supported?</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                We accept all major credit cards (Visa, MasterCard, American Express) via Stripe, as well as ACH and wire transfers for Enterprise contracts.
              </p>
            </div>
            <div className="card" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: '0.5rem' }}>Do you offer non-profit or educational discounts?</h3>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                Yes! Accredited educational institutions and 501(c)(3) non-profits receive an additional 30% discount. Contact our support team for details.
              </p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};
