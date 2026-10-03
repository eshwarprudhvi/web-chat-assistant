import React from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { teamMembers } from '../../data/mockData';
import { TrendingUp, Clock, CheckCircle2, Award, Download, Calendar } from 'lucide-react';

export const ProductivityReportPage: React.FC = () => {
  const memberThroughput = [
    { member: teamMembers[1], completed: 5, loggedHours: 38, efficiency: '98%', status: 'Top Contributor' },
    { member: teamMembers[3], completed: 4, loggedHours: 34, efficiency: '96%', status: 'High Throughput' },
    { member: teamMembers[0], completed: 4, loggedHours: 26, efficiency: '95%', status: 'Sprint Lead' },
    { member: teamMembers[2], completed: 3, loggedHours: 28, efficiency: '92%', status: 'Consistent' },
    { member: teamMembers[5], completed: 3, loggedHours: 20, efficiency: '94%', status: 'Consistent' }
  ];

  return (
    <div id="productivity-report-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[
            { label: 'Reports', path: '/app/reports' },
            { label: 'Productivity Report' }
          ]} />
          <h1 className="page-title">Team Productivity & Velocity Report</h1>
          <p className="page-description">
            Where can I find the productivity report? Comprehensive sprint telemetry, story points burndown, cycle times, and member throughput.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button className="btn btn-secondary btn-sm" onClick={() => window.print()} title="Export PDF">
            <Download size={14} /> Export Report
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <section className="stats-grid" id="productivity-kpis" style={{ marginBottom: '2rem' }}>
        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--primary-light)', color: 'var(--primary)' }}>
            <TrendingUp size={24} />
          </div>
          <div>
            <div className="stat-value">48 / 52</div>
            <div className="stat-label">Sprint Story Points (92.3%)</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--info-bg)', color: 'var(--info)' }}>
            <Clock size={24} />
          </div>
          <div>
            <div className="stat-value">2.4 days</div>
            <div className="stat-label">Average Task Cycle Time</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--success-bg)', color: 'var(--success)' }}>
            <CheckCircle2 size={24} />
          </div>
          <div>
            <div className="stat-value">186 hrs</div>
            <div className="stat-label">Productive Hours Logged</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon" style={{ backgroundColor: 'var(--warning-bg)', color: 'var(--warning)' }}>
            <Award size={24} />
          </div>
          <div>
            <div className="stat-value">96.8%</div>
            <div className="stat-label">Sprint On-Time Delivery</div>
          </div>
        </div>
      </section>

      {/* Burndown & Velocity Visual Representation */}
      <section className="card" id="burndown-chart" style={{ padding: '1.75rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.15rem', fontWeight: 800 }}>Sprint 4 Burndown Velocity</h2>
            <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Target vs actual story point burn rate across 10-day sprint cycle</p>
          </div>
          <span className="badge badge-success">On Schedule</span>
        </div>

        {/* Visual Bar Progression */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(10, 1fr)', gap: '0.75rem', height: 160, alignItems: 'end', paddingBottom: '0.5rem', borderBottom: '1px solid var(--border-subtle)' }}>
          {[52, 48, 43, 38, 32, 27, 21, 15, 8, 4].map((points, day) => (
            <div key={day} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', height: '100%', justifyContent: 'flex-end' }}>
              <span style={{ fontSize: '0.7rem', fontWeight: 700, marginBottom: '4px', color: 'var(--text-muted)' }}>{points}pt</span>
              <div
                style={{
                  width: '100%',
                  height: `${(points / 52) * 100}%`,
                  background: day < 8 ? 'var(--accent-gradient)' : 'var(--bg-subtle)',
                  borderRadius: '4px 4px 0 0'
                }}
              />
              <span style={{ fontSize: '0.6875rem', color: 'var(--text-light)', marginTop: '4px' }}>D{day + 1}</span>
            </div>
          ))}
        </div>
      </section>

      {/* Member Throughput Table */}
      <section className="card" id="team-throughput">
        <div className="card-header">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Individual Contributor Velocity & Hours</h2>
          <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Updated 1 hour ago</span>
        </div>

        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Team Member</th>
                <th>Role & Department</th>
                <th>Tasks Completed</th>
                <th>Logged Hours</th>
                <th>Efficiency Ratio</th>
                <th>Performance Status</th>
              </tr>
            </thead>
            <tbody>
              {memberThroughput.map((row, idx) => (
                <tr key={idx}>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                      <img src={row.member.avatar} alt={row.member.name} className="avatar avatar-sm" />
                      <span style={{ fontWeight: 700, fontSize: '0.875rem' }}>{row.member.name}</span>
                    </div>
                  </td>
                  <td>
                    <div style={{ fontSize: '0.8125rem' }}>{row.member.role}</div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{row.member.department}</div>
                  </td>
                  <td style={{ fontWeight: 600 }}>{row.completed} tasks</td>
                  <td>{row.loggedHours} hrs</td>
                  <td style={{ fontWeight: 700, color: 'var(--primary)' }}>{row.efficiency}</td>
                  <td>
                    <span className="badge badge-success">{row.status}</span>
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
