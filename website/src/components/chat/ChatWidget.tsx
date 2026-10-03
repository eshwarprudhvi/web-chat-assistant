/**
 * Floating ChatWidget Component.
 * Provides a floating launcher button at the bottom-right corner of the website,
 * expanding into the ChatInterface popup window on click.
 */

import React, { useState, useEffect } from 'react';
import { MessageSquare, X, Sparkles } from 'lucide-react';
import { ChatInterface } from './ChatInterface';

export const ChatWidget: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);

  // Close on Escape key
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        setIsOpen(false);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen]);

  return (
    <div className="chat-widget-container">
      {/* Floating Chat Modal */}
      {isOpen && (
        <div className="chat-widget-window-wrapper">
          <ChatInterface
            onClose={() => setIsOpen(false)}
            className="chat-widget-window"
            title="Website Assistant"
          />
        </div>
      )}

      {/* Floating Launcher Toggle Button */}
      <button
        type="button"
        onClick={() => setIsOpen((prev) => !prev)}
        className={`chat-widget-launcher-btn ${isOpen ? 'chat-launcher-open' : ''}`}
        aria-label={isOpen ? 'Close Website Assistant' : 'Open Website Assistant'}
        aria-expanded={isOpen}
      >
        <span className="chat-launcher-icon-wrapper">
          {isOpen ? <X size={22} aria-hidden="true" /> : <MessageSquare size={22} aria-hidden="true" />}
        </span>
        {!isOpen && (
          <span className="chat-launcher-badge">
            <Sparkles size={11} aria-hidden="true" />
            <span>Ask AI</span>
          </span>
        )}
      </button>
    </div>
  );
};
