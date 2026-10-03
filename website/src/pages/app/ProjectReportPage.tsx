import React from 'react';
import { Link } from 'react-router-dom';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import { projects } from '../../data/mockData';
import { Activity, AlertTriangle, CheckCircle, Clock, ExternalLink } from 'lucide-react';

export const ProjectReportPage: React.FC = () => {
  const projectHealthData = [
    { project: projects[0], health: 'Healthy', onTimeRisk: 'Low', budgetUtil: '68%', blockers: 0 },
    { project: projects[1], health: 'Attention Needed', onTimeRisk: 'Medium', budgetUtil: '42%', blockers: 1 },
    { project: projects[2], health: 'Healthy', onTimeRisk: 'Low', budgetUtil: '90%', blockers: 0 },
    { project: projects[3], health: 'Planning Phase', onTimeRisk: 'Low', budgetUtil: '18%', blockers: 0 },
    { project: projects[4], health: 'Completed', onTimeRisk: 'None', budgetUtil: '100%', blockers: 0 },
    { project: projects[5], health: 'Healthy', onTimeRisk: 'Low', budgetUtil: '54%', blockers: 0 }
  ];

  return (
    <div id="project-health-report-root">
      <div className="page-header">
        <div>
          <Breadcrumbs items={[
            { label: 'Reports', path: '/app/reports' },
            { label: 'Project Health' }
          ]} />
          <h1 className="page-title">Project Delivery Health & Portfolio Telemetry</h1>
          <p className="page-description">
            Portfolio monitoring across all <strong>{projects.length} workspace projects</strong>, budget burn rates, delivery risk indicators, and active blockers.
          </p>
        </div>
      </div>

      <section className="card" id="project-health-report">
        <div className="card-header">
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Portfolio Health Matrix</h2>
          <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>Real-time telemetry</span>
        </div>

        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '30%' }}>Project Name</th>
                <th style={{ width: '15%' }}>Project Manager</th>
                <th style={{ width: '15%' }}>Health Status</th>
                <th style={{ width: '15%' }}>Completion %</th>
                <th style={{ width: '15%' }}>Budget Used</th>
                <th style={{ width: '10%', textAlign: 'right' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {projectHealthData.map((row, idx) => (
                <tr key={idx}>
                  <td>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>{row.project.name}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Due {row.project.dueDate}</div>
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <img src={row.project.manager.avatar} alt={row.project.manager.name} className="avatar avatar-sm" />
                      <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{row.project.manager.name}</span>
                    </div>
                  </td>
                  <td>
                    <span className={`badge ${row.health === 'Healthy' || row.health === 'Completed' ? 'badge-success' : 'badge-warning'}`}>
                      {row.health}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <div className="progress-bar-container" style={{ width: 80 }}>
                        <div className="progress-bar-fill" style={{ width: `${row.project.progress}%` }} />
                      </div>
                      <span style={{ fontSize: '0.75rem', fontWeight: 700 }}>{row.project.progress}%</span>
                    </div>
                  </td>
                  <td style={{ fontWeight: 600 }}>
                    {row.budgetUtil} ({row.project.budget})
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    <Link to={`/app/projects/${row.project.slug}`} className="btn btn-ghost btn-sm" title="View Project">
                      <ExternalLink size={14} />
                    </Link>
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
