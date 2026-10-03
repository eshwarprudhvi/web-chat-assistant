/**
 * CitationsList component.
 * Displays verified authentic citations returned by the RAG backend.
 * Provides source tag, document title, section breadcrumb, and verified links.
 */

import React from 'react';
import { ExternalLink, BookOpen } from 'lucide-react';
import { ChatCitation } from '../../types/chat';

interface CitationsListProps {
  citations: ChatCitation[];
}

export const CitationsList: React.FC<CitationsListProps> = ({ citations }) => {
  if (!citations || citations.length === 0) {
    return null;
  }

  return (
    <div className="chat-citations-wrapper">
      <div className="chat-citations-header">
        <BookOpen className="chat-citations-icon" size={13} aria-hidden="true" />
        <span>Sources ({citations.length})</span>
      </div>

      <div className="chat-citations-grid" role="list">
        {citations.map((citation, index) => {
          // Normalize source index: "[Source 1]" -> "1"
          const match = citation.source_id.match(/\d+/);
          const displayIdx = match ? match[0] : `${index + 1}`;
          const title = citation.title || 'Documentation';
          const section = citation.section_path || citation.heading || '';
          const url = citation.url;

          return (
            <div key={index} className="chat-citation-card" role="listitem">
              <span className="chat-citation-badge" aria-label={`Source ${displayIdx}`}>
                [{displayIdx}]
              </span>

              <div className="chat-citation-details">
                <span className="chat-citation-title" title={title}>
                  {title}
                </span>
                {section && (
                  <span className="chat-citation-section" title={section}>
                    {section}
                  </span>
                )}
              </div>

              {url && (
                <a
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="chat-citation-link"
                  aria-label={`View source page: ${title}`}
                  title={`Open source: ${url}`}
                >
                  <ExternalLink size={13} aria-hidden="true" />
                  <span>View</span>
                </a>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
