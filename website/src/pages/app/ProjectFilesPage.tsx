import React, { useState } from 'react';
import { useParams, Link, NavLink } from 'react-router-dom';
import { projects, projectFiles as initialFiles, currentUser } from '../../data/mockData';
import { ProjectFile } from '../../types';
import { Breadcrumbs } from '../../components/common/Breadcrumbs';
import {
  FolderKanban,
  CheckSquare,
  Users,
  Files,
  Upload,
  Download,
  FileCode,
  FileSpreadsheet,
  FileArchive,
  File,
  X
} from 'lucide-react';

export const ProjectFilesPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();
  const project = projects.find(p => p.slug === projectId || p.id === projectId);

  const [files, setFiles] = useState<ProjectFile[]>(initialFiles);
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [newFileName, setNewFileName] = useState('');
  const [newFileType, setNewFileType] = useState<ProjectFile['type']>('pdf');

  if (!project) {
    return (
      <div style={{ textAlign: 'center', padding: '4rem 1rem' }}>
        <h2>Project Not Found</h2>
        <Link to="/app/projects" className="btn btn-primary" style={{ marginTop: '1rem' }}>
          Back to Projects
        </Link>
      </div>
    );
  }

  const projFiles = files.filter(f => f.projectId === project.id);

  const handleUpload = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newFileName.trim()) return;

    const newF: ProjectFile = {
      id: `file-${Date.now()}`,
      projectId: project.id,
      name: newFileName,
      size: '2.4 MB',
      type: newFileType,
      uploadedBy: currentUser,
      uploadedAt: 'Just now',
      downloadUrl: '#'
    };

    setFiles([newF, ...files]);
    setIsUploadModalOpen(false);
    setNewFileName('');
  };

  const getFileIcon = (type: ProjectFile['type']) => {
    switch (type) {
      case 'figma': return <FileCode size={20} style={{ color: 'var(--accent)' }} />;
      case 'pdf': return <File size={20} style={{ color: 'var(--danger)' }} />;
      case 'sheet': return <FileSpreadsheet size={20} style={{ color: 'var(--success)' }} />;
      case 'archive': return <FileArchive size={20} style={{ color: 'var(--warning)' }} />;
      default: return <File size={20} style={{ color: 'var(--primary)' }} />;
    }
  };

  return (
    <div id="project-files-view">
      <Breadcrumbs items={[
        { label: 'Projects', path: '/app/projects' },
        { label: project.name, path: `/app/projects/${project.slug}` },
        { label: 'Files' }
      ]} />

      <div className="page-header" style={{ marginTop: '0.75rem', marginBottom: '1.25rem' }}>
        <div>
          <h1 className="page-title">{project.name} &bull; Project Asset Repository</h1>
          <p className="page-description">
            Where are project files stored? Access all <strong>{projFiles.length} specifications, Figma design tokens, and documents</strong> attached to {project.name}.
          </p>
        </div>

        <button
          className="btn btn-primary"
          onClick={() => setIsUploadModalOpen(true)}
          id="upload-file-button"
        >
          <Upload size={16} /> Upload New File
        </button>
      </div>

      {/* Tabs */}
      <nav className="tabs-nav" aria-label="Project Sub Navigation">
        <NavLink to={`/app/projects/${project.slug}`} end className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <FolderKanban size={16} /> Overview
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/tasks`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <CheckSquare size={16} /> Tasks
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/team`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <Users size={16} /> Team ({project.members.length})
        </NavLink>
        <NavLink to={`/app/projects/${project.slug}/files`} className={({ isActive }) => `tab-btn ${isActive ? 'active' : ''}`}>
          <Files size={16} /> Files ({projFiles.length})
        </NavLink>
      </nav>

      {/* Files Table / List */}
      <section className="card" id="project-files">
        <div className="card-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Files size={18} style={{ color: 'var(--primary)' }} />
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Indexed Project Assets</h2>
          </div>
          <span style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
            Storage: 125.7 MB used / 100 GB available
          </span>
        </div>

        <div className="data-table-container" style={{ border: 'none', borderRadius: 0 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '40%' }}>Document / File Name</th>
                <th style={{ width: '15%' }}>Format</th>
                <th style={{ width: '15%' }}>File Size</th>
                <th style={{ width: '20%' }}>Uploaded By</th>
                <th style={{ width: '10%', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {projFiles.length > 0 ? (
                projFiles.map((file) => (
                  <tr key={file.id} id={`file-${file.id}`}>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                        {getFileIcon(file.type)}
                        <div>
                          <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{file.name}</div>
                          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Uploaded {file.uploadedAt}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className="badge badge-neutral" style={{ textTransform: 'uppercase' }}>
                        {file.type}
                      </span>
                    </td>
                    <td style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                      {file.size}
                    </td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <img src={file.uploadedBy.avatar} alt={file.uploadedBy.name} className="avatar avatar-sm" />
                        <span style={{ fontSize: '0.8125rem', fontWeight: 600 }}>{file.uploadedBy.name}</span>
                      </div>
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      <a href={file.downloadUrl} className="btn btn-ghost btn-sm" download title="Download file">
                        <Download size={14} /> Download
                      </a>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
                    No assets uploaded for this project yet. Click "Upload New File" to add Figma specs or PRDs.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Upload File Modal */}
      {isUploadModalOpen && (
        <div className="modal-overlay" onClick={() => setIsUploadModalOpen(false)}>
          <div className="modal-container" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 480 }}>
            <div className="card-header">
              <h2 style={{ fontSize: '1.25rem', fontWeight: 800 }}>Upload Project Asset</h2>
              <button className="btn-ghost btn-icon" onClick={() => setIsUploadModalOpen(false)}>
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleUpload} style={{ padding: '1.5rem' }}>
              <div className="form-group">
                <label className="form-label">Asset Title / File Name *</label>
                <input
                  type="text"
                  required
                  className="form-input"
                  placeholder="e.g. Design-Tokens-Specification.fig"
                  value={newFileName}
                  onChange={(e) => setNewFileName(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">File Type</label>
                <select
                  className="form-select"
                  value={newFileType}
                  onChange={(e) => setNewFileType(e.target.value as ProjectFile['type'])}
                >
                  <option value="figma">Figma Canvas (.fig)</option>
                  <option value="pdf">PDF Document (.pdf)</option>
                  <option value="sheet">Spreadsheet (.xlsx / .csv)</option>
                  <option value="archive">Zip Archive (.zip / .tar.gz)</option>
                  <option value="doc">Text Document (.docx / .md)</option>
                </select>
              </div>

              <div style={{ backgroundColor: 'var(--bg-subtle)', border: '2px dashed var(--border-strong)', borderRadius: 'var(--radius-md)', padding: '2rem 1rem', textAlign: 'center', marginBottom: '1.5rem' }}>
                <Upload size={28} style={{ color: 'var(--primary)', margin: '0 auto 0.5rem' }} />
                <div style={{ fontSize: '0.875rem', fontWeight: 600 }}>Drag and drop asset here, or browse files</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>Up to 100MB per file</div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsUploadModalOpen(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Attach to Project
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
