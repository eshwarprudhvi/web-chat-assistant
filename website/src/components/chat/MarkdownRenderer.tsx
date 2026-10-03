/**
 * Safe, lightweight Markdown Renderer for Assistant responses.
 * Renders paragraphs, headings, bullet/numbered lists, inline code,
 * fenced code blocks, links, and markdown tables without raw syntax or XSS risks.
 */

import React from 'react';

interface MarkdownRendererProps {
  content: string;
}

export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content }) => {
  if (!content) return null;

  // Split content into blocks by double newlines or code block boundaries
  const renderBlocks = () => {
    const lines = content.split('\n');
    const blocks: React.ReactNode[] = [];
    let currentLines: string[] = [];
    let inCodeBlock = false;
    let codeLanguage = '';
    let codeLines: string[] = [];

    const flushCurrentLines = (key: string) => {
      if (currentLines.length === 0) return;
      const text = currentLines.join('\n').trim();
      if (!text) {
        currentLines = [];
        return;
      }

      // Check if currentLines form a table
      if (currentLines.some(l => l.trim().startsWith('|')) && currentLines.length >= 2) {
        blocks.push(renderTable(currentLines, key));
      } else {
        blocks.push(renderParagraphOrList(currentLines, key));
      }
      currentLines = [];
    };

    lines.forEach((line, index) => {
      const trimmed = line.trim();

      // Fenced Code Block Boundary
      if (trimmed.startsWith('```')) {
        if (!inCodeBlock) {
          flushCurrentLines(`block-${index}`);
          inCodeBlock = true;
          codeLanguage = trimmed.slice(3).trim();
          codeLines = [];
        } else {
          inCodeBlock = false;
          blocks.push(
            <div key={`code-${index}`} className="chat-code-block-wrapper">
              {codeLanguage && <div className="chat-code-header">{codeLanguage}</div>}
              <pre className="chat-code-block">
                <code>{codeLines.join('\n')}</code>
              </pre>
            </div>
          );
          codeLines = [];
        }
        return;
      }

      if (inCodeBlock) {
        codeLines.push(line);
        return;
      }

      if (trimmed === '') {
        flushCurrentLines(`block-${index}`);
      } else {
        currentLines.push(line);
      }
    });

    flushCurrentLines(`block-end`);

    // In case code block wasn't closed
    if (inCodeBlock && codeLines.length > 0) {
      blocks.push(
        <div key="code-unclosed" className="chat-code-block-wrapper">
          <pre className="chat-code-block">
            <code>{codeLines.join('\n')}</code>
          </pre>
        </div>
      );
    }

    return blocks;
  };

  const renderTable = (lines: string[], key: string) => {
    const tableRows = lines.filter(l => l.trim().startsWith('|'));
    if (tableRows.length < 2) return renderParagraphOrList(lines, key);

    const parseCells = (row: string) =>
      row.split('|').slice(1, -1).map(c => c.trim());

    const headerCells = parseCells(tableRows[0]);
    // Skip separator line (|---|---|)
    const dataRows = tableRows.slice(1).filter(r => !r.includes('---'));

    return (
      <div key={key} className="chat-table-scroll-container">
        <table className="chat-table">
          <thead>
            <tr>
              {headerCells.map((h, i) => (
                <th key={i}>{renderInline(h)}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {dataRows.map((row, rIdx) => (
              <tr key={rIdx}>
                {parseCells(row).map((cell, cIdx) => (
                  <td key={cIdx}>{renderInline(cell)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  const renderParagraphOrList = (lines: string[], key: string) => {
    // Check for headings
    const firstLine = lines[0].trim();
    if (firstLine.startsWith('### ')) {
      return <h4 key={key} className="chat-heading-3">{renderInline(firstLine.slice(4))}</h4>;
    }
    if (firstLine.startsWith('## ')) {
      return <h3 key={key} className="chat-heading-2">{renderInline(firstLine.slice(3))}</h3>;
    }
    if (firstLine.startsWith('# ')) {
      return <h2 key={key} className="chat-heading-1">{renderInline(firstLine.slice(2))}</h2>;
    }

    // Check for bullet lists
    const isBulletList = lines.every(l => {
      const t = l.trim();
      return t.startsWith('* ') || t.startsWith('- ') || t === '';
    });
    if (isBulletList) {
      return (
        <ul key={key} className="chat-bullet-list">
          {lines
            .filter(l => l.trim().length > 0)
            .map((l, i) => {
              const itemText = l.trim().replace(/^[\*\-]\s+/, '');
              return <li key={i}>{renderInline(itemText)}</li>;
            })}
        </ul>
      );
    }

    // Check for numbered lists
    const isNumberedList = lines.every(l => {
      const t = l.trim();
      return /^\d+\.\s+/.test(t) || t === '';
    });
    if (isNumberedList) {
      return (
        <ol key={key} className="chat-numbered-list">
          {lines
            .filter(l => l.trim().length > 0)
            .map((l, i) => {
              const itemText = l.trim().replace(/^\d+\.\s+/, '');
              return <li key={i}>{renderInline(itemText)}</li>;
            })}
        </ol>
      );
    }

    // Regular paragraph
    return (
      <p key={key} className="chat-paragraph">
        {lines.map((l, i) => (
          <React.Fragment key={i}>
            {i > 0 && <br />}
            {renderInline(l)}
          </React.Fragment>
        ))}
      </p>
    );
  };

  // Parses inline Markdown elements (bold, italic, code, links, and [Source N] tags)
  const renderInline = (text: string): React.ReactNode => {
    // Tokenize text into components
    // Regex matches: [Source N], `code`, **bold**, *italic*, [text](url)
    const tokenRegex = /(\[Source\s*\d+\]|`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)]+\))/g;
    const parts = text.split(tokenRegex);

    return parts.map((part, index) => {
      if (!part) return null;

      // Source Tag [Source N]
      const sourceMatch = part.match(/^\[Source\s*(\d+)\]$/i);
      if (sourceMatch) {
        return (
          <span key={index} className="chat-source-tag" title={`Referenced Source ${sourceMatch[1]}`}>
            [{sourceMatch[1]}]
          </span>
        );
      }

      // Inline Code `...`
      if (part.startsWith('`') && part.endsWith('`') && part.length >= 2) {
        return <code key={index} className="chat-inline-code">{part.slice(1, -1)}</code>;
      }

      // Bold **...**
      if (part.startsWith('**') && part.endsWith('**') && part.length >= 4) {
        return <strong key={index} className="chat-bold">{part.slice(2, -2)}</strong>;
      }

      // Italic *...*
      if (part.startsWith('*') && part.endsWith('*') && part.length >= 2) {
        return <em key={index} className="chat-italic">{part.slice(1, -1)}</em>;
      }

      // Markdown Link [text](url)
      const linkMatch = part.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
      if (linkMatch) {
        const linkText = linkMatch[1];
        const linkHref = linkMatch[2];
        const isSafe = /^https?:\/\//i.test(linkHref) || linkHref.startsWith('/');
        if (isSafe) {
          return (
            <a
              key={index}
              href={linkHref}
              target="_blank"
              rel="noopener noreferrer"
              className="chat-link"
            >
              {linkText}
            </a>
          );
        }
      }

      // Plain Text
      return <span key={index}>{part}</span>;
    });
  };

  return <div className="chat-markdown-container">{renderBlocks()}</div>;
};
