/**
 * ChatInterface Component.
 * The primary chat conversation UI connecting to the WorkFlowHub AI Assistant.
 * Implements message list, input controls, empty state suggestions,
 * automatic page & section navigation, 20-request conversation turn limit enforcement,
 * loading/error/refusal states, and accessibility attributes.
 */

import React, { useRef, useEffect, useState, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Send,
  Sparkles,
  RotateCcw,
  AlertCircle,
  Info,
  User,
  Bot,
  Trash2,
  ArrowRight,
  PlusCircle,
} from 'lucide-react';
import { useChat } from '../../hooks/useChat';
import { MarkdownRenderer } from './MarkdownRenderer';
import { CitationsList } from './CitationsList';
import { NavigationTarget } from '../../types/chat';

interface ChatInterfaceProps {
  onClose?: () => void;
  className?: string;
  title?: string;
}

const SUGGESTED_PROMPTS = [
  'How do I create a project?',
  'Where can I see all my projects?',
  'What is the refund policy?',
  'How do I configure Two-Factor Authentication?',
];

/**
 * Safely locates the target DOM element for section navigation.
 * Searches via selector, normalized slug ID, clean title ID, or matching heading text.
 */
function findTargetElement(target: NavigationTarget): HTMLElement | null {
  if (!target) return null;

  // 1. Selector lookup (ID or safe querySelector)
  if (target.selector) {
    if (target.selector.startsWith('#')) {
      const idMatch = target.selector.match(/^#([a-zA-Z0-9_\-]+)$/);
      if (idMatch && idMatch[1]) {
        const byId = document.getElementById(idMatch[1]);
        if (byId) return byId;
      }
    }

    try {
      const byQuery = document.querySelector(target.selector);
      if (byQuery instanceof HTMLElement) return byQuery;
    } catch {
      // Ignore invalid or too complex CSS selectors safely
    }
  }

  // 2. Normalized slug & clean ID lookup from section_title
  if (target.section_title) {
    const rawTitle = target.section_title.trim();
    const fullSlug = rawTitle.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
    const cleanSlug = rawTitle.replace(/^\d+[\.\s]+/, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');

    if (fullSlug) {
      const el = document.getElementById(fullSlug);
      if (el) return el;
    }

    if (cleanSlug) {
      const el = document.getElementById(cleanSlug);
      if (el) return el;
    }

    // 3. Search heading text containing section_title
    const headings = document.querySelectorAll('h1, h2, h3, h4, [role="heading"]');
    for (const h of headings) {
      if (h instanceof HTMLElement) {
        const text = (h.textContent || '').trim().toLowerCase();
        if (
          text &&
          (text.includes(rawTitle.toLowerCase()) ||
            (cleanSlug && text.includes(cleanSlug.replace(/-/g, ' '))))
        ) {
          return h;
        }
      }
    }
  }

  // 4. Route-specific component anchors (e.g. create project button on /app/projects)
  if (target.route === '/app/projects') {
    const btnCreate = document.getElementById('btn-create-project');
    if (btnCreate) return btnCreate;
  }

  return null;
}

/**
 * Bounded, deterministic scroll attempt after route transition.
 * Tries up to 10 times with 50ms intervals (max 500ms).
 * Gracefully stops if section cannot be found.
 */
function attemptScrollToTarget(target: NavigationTarget): void {
  let attempts = 0;
  const maxAttempts = 10;
  const interval = 50;

  const tryFindAndScroll = () => {
    attempts++;
    const element = findTargetElement(target);
    if (element) {
      element.scrollIntoView({
        behavior: 'smooth',
        block: 'start',
      });
      return;
    }

    if (attempts < maxAttempts) {
      setTimeout(tryFindAndScroll, interval);
    }
  };

  requestAnimationFrame(() => {
    tryFindAndScroll();
  });
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({
  onClose,
  className = '',
  title = 'Website Assistant',
}) => {
  const navigate = useNavigate();
  const location = useLocation();
  const [pendingTarget, setPendingTarget] = useState<NavigationTarget | null>(null);

  // Automatic navigation handler called when backend returns a valid navigation target
  const handleAutoNavigation = useCallback(
    (target: NavigationTarget) => {
      if (!target || !target.route || typeof target.route !== 'string' || !target.route.startsWith('/')) {
        return;
      }

      // If we are already on the destination route, scroll to target section immediately
      if (location.pathname === target.route) {
        attemptScrollToTarget(target);
      } else {
        // Store target so useEffect can scroll once destination component renders
        setPendingTarget(target);
        navigate(target.route);
      }
    },
    [navigate, location.pathname]
  );

  // Detect route change and perform section scrolling once destination page renders
  useEffect(() => {
    if (pendingTarget && location.pathname === pendingTarget.route) {
      attemptScrollToTarget(pendingTarget);
      setPendingTarget(null);
    }
  }, [location.pathname, pendingTarget]);

  const {
    messages,
    input,
    loading,
    error,
    turnCount,
    remainingTurns,
    setInput,
    sendMessage,
    retry,
    clearMessages,
  } = useChat([], handleAutoNavigation);

  const isLimitReached = remainingTurns === 0;

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to latest message on update
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading, error, isLimitReached]);

  const MAX_MESSAGE_LENGTH = 1000;

  // Handle form submission
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!loading && !isLimitReached && input.trim() && input.trim().length <= MAX_MESSAGE_LENGTH) {
      sendMessage();
    }
  };

  // Keyboard shortcut: Enter to submit, Shift+Enter for newline
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (!loading && !isLimitReached && input.trim() && input.trim().length <= MAX_MESSAGE_LENGTH) {
        sendMessage();
      }
    }
  };

  return (
    <div className={`chat-interface-root ${className}`} role="region" aria-label="Website Assistant Chat">
      {/* Header */}
      <header className="chat-header">
        <div className="chat-header-title-group">
          <div className="chat-header-avatar" aria-hidden="true">
            <Sparkles size={16} />
          </div>
          <div>
            <h2 className="chat-header-title">{title}</h2>
            <p className="chat-header-subtitle">
              {typeof turnCount === 'number' && turnCount > 0
                ? `Turn ${turnCount}/20 • Grounded in website docs`
                : 'Grounded in WorkFlowHub website documentation'}
            </p>
          </div>
        </div>

        <div className="chat-header-actions">
          {messages.length > 0 && (
            <button
              type="button"
              onClick={clearMessages}
              className="chat-header-btn"
              title="New conversation"
              aria-label="Start new conversation"
            >
              <Trash2 size={16} aria-hidden="true" />
            </button>
          )}
          {onClose && (
            <button
              type="button"
              onClick={onClose}
              className="chat-header-btn"
              title="Close assistant"
              aria-label="Close assistant"
            >
              ✕
            </button>
          )}
        </div>
      </header>

      {/* Messages Scroll Container */}
      <div className="chat-messages-container" tabIndex={0} aria-live="polite">
        {/* Empty State */}
        {messages.length === 0 && (
          <div className="chat-empty-state">
            <div className="chat-empty-icon" aria-hidden="true">
              <Sparkles size={28} />
            </div>
            <h3 className="chat-empty-title">Ask anything about this website</h3>
            <p className="chat-empty-description">
              I can help with project creation, pricing tiers, security settings, and documentation.
            </p>

            <div className="chat-suggested-prompts-label">Suggested Questions</div>
            <div className="chat-suggested-prompts-list">
              {SUGGESTED_PROMPTS.map((prompt, idx) => (
                <button
                  key={idx}
                  type="button"
                  className="chat-prompt-chip"
                  onClick={() => sendMessage(prompt)}
                  disabled={loading || isLimitReached}
                >
                  <span>{prompt}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Message Thread */}
        {messages.map((msg) => {
          const isUser = msg.role === 'user';

          return (
            <div
              key={msg.id}
              className={`chat-message-row ${isUser ? 'chat-row-user' : 'chat-row-assistant'}`}
            >
              <div className="chat-message-avatar" aria-hidden="true">
                {isUser ? <User size={15} /> : <Bot size={15} />}
              </div>

              <div className="chat-message-bubble-wrapper">
                <div
                  className={`chat-message-bubble ${
                    isUser
                      ? 'chat-bubble-user'
                      : msg.isRefusal
                      ? 'chat-bubble-refusal'
                      : 'chat-bubble-assistant'
                  }`}
                >
                  {/* Refusal / Ungrounded Notice Badge */}
                  {!isUser && msg.isRefusal && (
                    <div className="chat-refusal-badge">
                      <Info size={13} aria-hidden="true" />
                      <span>Limited Information Notice</span>
                    </div>
                  )}

                  {/* Message Content */}
                  <MarkdownRenderer content={msg.content} />

                  {/* Navigation Action Button (allows manual re-navigation) */}
                  {!isUser && msg.navigation && msg.navigation.route && (
                    <div className="chat-navigation-wrapper">
                      <button
                        type="button"
                        className="chat-navigation-btn"
                        onClick={() => handleAutoNavigation(msg.navigation!)}
                        title={`Navigate to ${msg.navigation.route}`}
                        aria-label={`Navigate to ${msg.navigation.section_title || msg.navigation.route}`}
                      >
                        <span className="chat-navigation-btn-text">
                          {msg.navigation.section_title
                            ? `Go to ${msg.navigation.section_title}`
                            : `Open ${msg.navigation.route}`}
                        </span>
                        <ArrowRight size={13} className="chat-navigation-icon" aria-hidden="true" />
                      </button>
                    </div>
                  )}

                  {/* Verified Citations List (if available) */}
                  {!isUser && msg.citations && msg.citations.length > 0 && (
                    <CitationsList citations={msg.citations} />
                  )}
                </div>
              </div>
            </div>
          );
        })}

        {/* Loading Indicator */}
        {loading && (messages.length === 0 || messages[messages.length - 1].role === 'user') && (
          <div className="chat-message-row chat-row-assistant" aria-live="polite">
            <div className="chat-message-avatar" aria-hidden="true">
              <Bot size={15} />
            </div>
            <div className="chat-message-bubble-wrapper">
              <div className="chat-message-bubble chat-bubble-assistant chat-loading-bubble">
                <span className="chat-loading-dots" aria-hidden="true">
                  <span className="dot dot-1" />
                  <span className="dot dot-2" />
                  <span className="dot dot-3" />
                </span>
                <span className="chat-loading-text">Assistant is thinking...</span>
              </div>
            </div>
          </div>
        )}

        {/* Error State with Retry */}
        {error && (
          <div className="chat-error-banner" role="alert">
            <div className="chat-error-content">
              <AlertCircle size={16} className="chat-error-icon" aria-hidden="true" />
              <span>{error}</span>
            </div>
            {!isLimitReached && (
              <button
                type="button"
                onClick={retry}
                className="chat-error-retry-btn"
                disabled={loading}
                aria-label="Retry query"
              >
                <RotateCcw size={13} aria-hidden="true" />
                <span>Retry</span>
              </button>
            )}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Conversation Limit Banner */}
      {isLimitReached && (
        <div className="chat-limit-banner" role="status">
          <div className="chat-limit-content">
            <Info size={15} className="chat-limit-icon" aria-hidden="true" />
            <span>
              This conversation has reached its 20-request limit. Start a new conversation to continue.
            </span>
          </div>
          <button
            type="button"
            onClick={clearMessages}
            className="chat-limit-reset-btn"
            aria-label="Start new conversation"
          >
            <PlusCircle size={13} aria-hidden="true" />
            <span>New Conversation</span>
          </button>
        </div>
      )}

      {/* Input Composer Form */}
      <form onSubmit={handleSubmit} className="chat-composer-form">
        <div className={`chat-composer-wrapper ${isLimitReached ? 'chat-composer-disabled' : ''}`}>
          <textarea
            ref={textareaRef}
            rows={1}
            value={input}
            maxLength={MAX_MESSAGE_LENGTH}
            onChange={(e) => {
              const val = e.target.value;
              if (val.length <= MAX_MESSAGE_LENGTH) {
                setInput(val);
              }
            }}
            onKeyDown={handleKeyDown}
            placeholder={
              isLimitReached
                ? 'Conversation limit reached (20/20 requests). Start a new conversation.'
                : 'Ask a question about WorkFlowHub...'
            }
            aria-label="Type your question for the Website Assistant"
            className="chat-composer-textarea"
            disabled={loading || isLimitReached}
          />

          <button
            type="submit"
            disabled={loading || isLimitReached || !input.trim() || input.trim().length > MAX_MESSAGE_LENGTH}
            className="chat-composer-send-btn"
            aria-label="Send question"
            title={isLimitReached ? 'Conversation limit reached' : 'Send (Enter)'}
          >
            <Send size={16} aria-hidden="true" />
          </button>
        </div>

        <div className="chat-composer-footnote">
          {isLimitReached ? (
            <span>
              Conversation limit reached. Click <strong>New Conversation</strong> to continue chatting.
            </span>
          ) : typeof remainingTurns === 'number' && remainingTurns <= 5 ? (
            <span style={{ color: 'var(--warning-text, #b45309)', fontWeight: 600 }}>
              {remainingTurns} request{remainingTurns === 1 ? '' : 's'} remaining in this session
            </span>
          ) : (
            <span>
              Press <strong>Enter</strong> to send, <strong>Shift + Enter</strong> for a new line
            </span>
          )}
          {input.length >= 800 && (
            <span
              style={{
                marginLeft: 'auto',
                fontSize: '0.75rem',
                color: input.length >= MAX_MESSAGE_LENGTH ? 'var(--error-text, #ef4444)' : 'var(--text-muted, #64748b)',
                fontWeight: input.length >= MAX_MESSAGE_LENGTH ? 600 : 400,
              }}
            >
              {input.length}/{MAX_MESSAGE_LENGTH}
            </span>
          )}
        </div>
      </form>
    </div>
  );
};
