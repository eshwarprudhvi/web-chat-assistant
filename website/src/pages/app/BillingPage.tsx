import React from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { invoices } from '../../data/mockData';
import { CreditCard, Download, ShieldCheck, CheckCircle2, ArrowRight, Sparkles } from 'lucide-react';

export const BillingPage: React.FC = () => {
  return (
    <div id="billing-page-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Billing & Subscriptions' }]} />
          <h1 className="page-title">Workspace Subscription & Billing</h1>
          <p className="page-description">
            Where can I check my billing information? Manage active subscription tiers, licensed seats, payment methods, and invoice receipts.
          </p>
        </div>
      </div>

      {/* Current Plan Overview Card */}
      <section className="card" id="billing-overview" style={{ padding: '2rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
              <span className="badge badge-indigo">Active Subscription</span>
              <span className="badge badge-success">Auto-Renewing</span>
            </div>
            <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Pro Enterprise Business Tier</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              Unlimited projects, advanced velocity analytics, 100GB file storage, and priority 24/7 support.
            </p>
          </div>

          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-primary)' }}>$240.00</div>
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>12 seats &bull; Renews Oct 01, 2026</div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', borderTop: '1px solid var(--border-subtle)', paddingTop: '1.5rem' }}>
          <button className="btn btn-primary btn-sm" onClick={() => alert('Seat expansion dialog')}>
            Add Team Seats (+ $20/mo)
          </button>
          <Link to="/pricing" className="btn btn-secondary btn-sm">
            Compare Enterprise Tiers
          </Link>
        </div>
      </section>

      {/* Payment Method Card */}
      <section className="card" id="payment-methods" style={{ padding: '2rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <CreditCard size={20} style={{ color: 'var(--primary)' }} />
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800 }}>Payment Method on File</h2>
          </div>
          <button className="btn btn-secondary btn-sm" onClick={() => alert('Update card modal')}>
            Update Card
          </button>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', backgroundColor: 'var(--bg-subtle)', padding: '1rem 1.25rem', borderRadius: 'var(--radius-md)' }}>
          <div style={{ width: 44, height: 30, backgroundColor: '#ffffff', border: '1px solid var(--border-subtle)', borderRadius: '4px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: '0.8125rem', color: '#1e3a8a' }}>
            VISA
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Visa ending in &bull;&bull;&bull;&bull; 4242</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Expires 08/2029 &bull; Default payment source</div>
          </div>
          <span className="badge badge-neutral">Primary</span>
        </div>
      </section>

      {/* Invoice History Table */}
      <section className="card" id="invoice-history">
        <div className="card-header">
          <h2 style={{ fontSize: '1.15rem', fontWeight: 800 }}>Billing & Invoice History</h2>
          <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Download official VAT receipts</span>
        </div>

        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '25%' }}>Invoice Reference</th>
                <th style={{ width: '20%' }}>Billing Date</th>
                <th style={{ width: '25%' }}>Plan Description</th>
                <th style={{ width: '15%' }}>Amount</th>
                <th style={{ width: '15%', textAlign: 'right' }}>Receipt</th>
              </tr>
            </thead>
            <tbody>
              {invoices.map((inv) => (
                <tr key={inv.id} id={`invoice-${inv.id}`}>
                  <td style={{ fontWeight: 700 }}>{inv.id}</td>
                  <td style={{ fontSize: '0.875rem' }}>{inv.date}</td>
                  <td style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>{inv.plan}</td>
                  <td style={{ fontWeight: 700 }}>
                    <span className="badge badge-success" style={{ marginRight: '6px' }}>{inv.status}</span>
                    {inv.amount}
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    <a
                      href={inv.pdfUrl}
                      className="btn btn-ghost btn-sm"
                      download
                      onClick={(e) => {
                        e.preventDefault();
                        alert(`Downloading tax invoice PDF for ${inv.id}`);
                      }}
                      title="Download PDF Invoice"
                    >
                      <Download size={14} /> PDF
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
