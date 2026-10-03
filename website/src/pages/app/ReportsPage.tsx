import React from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { TrendingUp, Activity, BarChart2, ArrowRight, ShieldCheck, CheckCircle2, Users } from 'lucide-react';

export const ReportsPage: React.FC = () => {
  return (
    <div id="reports-index-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[{ label: 'Reports & Analytics' }]} />
          <h1 className="page-title">Executive Reports & Workspace Analytics</h1>
          <p className="page-description">
            Where can I find the productivity report and project health analytics? Real-time operational intelligence across delivery cadence, throughput, and sprint health.
          </p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '2rem' }}>
        {/* Productivity Report Link Card */}
        <section className="card card-hoverable" id="card-productivity-report" style={{ padding: '2rem' }}>
          <div className="feature-icon-box">
            <TrendingUp size={26} />
          </div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.75rem' }}>Team Productivity & Velocity Report</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem', lineHeight: 1.6, marginBottom: '1.75rem' }}>
            Inspect sprint velocity, burndown progressions, individual team throughput, cycle times, and logged work hours.
          </p>
          <Link to="/app/reports/productivity" className="btn btn-primary" id="btn-view-productivity-report">
            Open Productivity Report <ArrowRight size={16} />
          </Link>
        </section>

        {/* Project Health Report Link Card */}
        <section className="card card-hoverable" id="card-project-health-report" style={{ padding: '2rem' }}>
          <div className="feature-icon-box">
            <Activity size={26} />
          </div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, marginBottom: '0.75rem' }}>Project Delivery & Health Report</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9375rem', lineHeight: 1.6, marginBottom: '1.75rem' }}>
            Comprehensive telemetry on budget utilization, deadline risks, active blocker counters, and on-time milestone delivery percentages.
          </p>
          <Link to="/app/reports/project" className="btn btn-secondary" id="btn-view-project-report">
            Open Project Health Report <ArrowRight size={16} />
          </Link>
        </section>
      </div>
    </div>
  );
};
