/**
 * Custom React hook managing Chat Assistant state, persistent conversation ID,
 * turn counts, and turn limit enforcement.
 */

import { useState, useCallback, useRef } from 'react';
import { ChatMessage, NavigationTarget } from '../types/chat';
import { streamChatMessage, ChatApiError } from '../api/chatApi';

const SESSION_STORAGE_KEY = 'workflowhub_chat_conv_id';
const REMAINING_TURNS_KEY = 'workflowhub_chat_remaining_turns';

export interface UseChatReturn {
  messages: ChatMessage[];
  input: string;
  loading: boolean;
  error: string | null;
  conversationId: string | null;
  turnCount: number | null;
  remainingTurns: number | null;
  setInput: (value: string) => void;
  sendMessage: (customText?: string) => Promise<void>;
  retry: () => Promise<void>;
  clearMessages: () => void;
}

export type OnNavigationCallback = (target: NavigationTarget, message: ChatMessage) => void;

export function useChat(
  initialMessages: ChatMessage[] = [],
  onNavigation?: OnNavigationCallback
): UseChatReturn {
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);
  const [input, setInput] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Persistent conversation ID tracking across turns and browser refresh
  const [conversationId, setConversationId] = useState<string | null>(() => {
    try {
      return sessionStorage.getItem(SESSION_STORAGE_KEY);
    } catch {
      return null;
    }
  });

  // Track turn count and remaining turns
  const [turnCount, setTurnCount] = useState<number | null>(null);
  const [remainingTurns, setRemainingTurns] = useState<number | null>(() => {
    try {
      const stored = sessionStorage.getItem(REMAINING_TURNS_KEY);
      return stored !== null ? parseInt(stored, 10) : null;
    } catch {
      return null;
    }
  });

  const lastQueryRef = useRef<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const onNavigationRef = useRef<OnNavigationCallback | undefined>(onNavigation);
  onNavigationRef.current = onNavigation;

  const sendMessage = useCallback(
    async (customText?: string) => {
      const textToSend = (customText !== undefined ? customText : input).trim();
      // Prevent empty input, oversized input, duplicate submissions while loading, or submissions when turn limit reached
      if (!textToSend || textToSend.length > 1000 || loading || remainingTurns === 0) {
        return;
      }

      // Record query for potential retry
      lastQueryRef.current = textToSend;
      setError(null);

      // 1. Create and append user message
      const userMessage: ChatMessage = {
        id: `user-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        role: 'user',
        content: textToSend,
        conversation_id: conversationId || undefined,
        timestamp: Date.now(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setInput('');
      setLoading(true);

      // Cancel any ongoing request
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
      abortControllerRef.current = new AbortController();

      const assistantMsgId = `assistant-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
      let assistantMessageCreated = false;

      try {
        // 2. Send streaming request to backend with current conversationId
        await streamChatMessage(
          textToSend,
          conversationId,
          {
            onStart: (data) => {
              if (data.conversation_id) {
                setConversationId(data.conversation_id);
                try {
                  sessionStorage.setItem(SESSION_STORAGE_KEY, data.conversation_id);
                } catch {}
              }
              if (typeof data.remaining_turns === 'number') {
                setRemainingTurns(data.remaining_turns);
                try {
                  sessionStorage.setItem(REMAINING_TURNS_KEY, data.remaining_turns.toString());
                } catch {}
              }
              if (typeof data.turn_count === 'number') {
                setTurnCount(data.turn_count);
              }
            },
            onToken: (token) => {
              if (!assistantMessageCreated) {
                assistantMessageCreated = true;
                const initialAssistantMessage: ChatMessage = {
                  id: assistantMsgId,
                  role: 'assistant',
                  content: token,
                  timestamp: Date.now(),
                };
                setMessages((prev) => [...prev, initialAssistantMessage]);
              } else {
                setMessages((prev) =>
                  prev.map((msg) =>
                    msg.id === assistantMsgId ? { ...msg, content: msg.content + token } : msg
                  )
                );
              }
            },
            onComplete: (response) => {
              if (response.conversation_id) {
                setConversationId(response.conversation_id);
                try {
                  sessionStorage.setItem(SESSION_STORAGE_KEY, response.conversation_id);
                } catch {}
              }

              if (typeof response.remaining_turns === 'number') {
                setRemainingTurns(response.remaining_turns);
                try {
                  sessionStorage.setItem(REMAINING_TURNS_KEY, response.remaining_turns.toString());
                } catch {}
              }

              if (typeof response.turn_count === 'number') {
                setTurnCount(response.turn_count);
              }

              const completedMessage: ChatMessage = {
                id: assistantMsgId,
                role: 'assistant',
                content: response.answer,
                conversation_id: response.conversation_id,
                turn_count: response.turn_count,
                remaining_turns: response.remaining_turns,
                grounded: response.grounded,
                navigation: response.navigation,
                source_chunk_ids: response.source_chunk_ids,
                isRefusal: response.grounded === false,
                timestamp: Date.now(),
              };

              setMessages((prev) => {
                const exists = prev.some((m) => m.id === assistantMsgId);
                if (exists) {
                  return prev.map((m) => (m.id === assistantMsgId ? completedMessage : m));
                } else {
                  return [...prev, completedMessage];
                }
              });

              // Trigger automatic navigation if valid internal route target exists
              if (
                response.navigation &&
                typeof response.navigation.route === 'string' &&
                response.navigation.route.startsWith('/') &&
                (response.grounded !== false || response.navigation !== null)
              ) {
                onNavigationRef.current?.(response.navigation, completedMessage);
              }
            },
          },
          abortControllerRef.current.signal
        );
      } catch (err: any) {
        if (err.name === 'ChatApiError' && err.code === 'ABORTED') {
          return;
        }

        // If generation failed mid-stream, remove partial assistant message
        if (assistantMessageCreated) {
          setMessages((prev) => prev.filter((m) => m.id !== assistantMsgId));
        }

        if (err instanceof ChatApiError && err.code === 'HTTP_404') {
          // Stale or deleted conversation session: reset to start fresh on next query
          setConversationId(null);
          setRemainingTurns(null);
          setTurnCount(null);
          try {
            sessionStorage.removeItem(SESSION_STORAGE_KEY);
            sessionStorage.removeItem(REMAINING_TURNS_KEY);
          } catch {}
        } else if (err instanceof ChatApiError && err.code === 'CONVERSATION_LIMIT_REACHED') {
          // 20-request limit reached
          setRemainingTurns(0);
          try {
            sessionStorage.setItem(REMAINING_TURNS_KEY, '0');
          } catch {}
        }

        const friendlyMessage =
          err instanceof ChatApiError
            ? err.message
            : "Sorry, I couldn't process that request right now. Please try again.";
        setError(friendlyMessage);
      } finally {
        setLoading(false);
      }
    },
    [input, loading, conversationId, remainingTurns]
  );

  const retry = useCallback(async () => {
    if (lastQueryRef.current && remainingTurns !== 0) {
      await sendMessage(lastQueryRef.current);
    }
  }, [sendMessage, remainingTurns]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
    setInput('');
    setConversationId(null);
    setRemainingTurns(null);
    setTurnCount(null);
    lastQueryRef.current = null;
    try {
      sessionStorage.removeItem(SESSION_STORAGE_KEY);
      sessionStorage.removeItem(REMAINING_TURNS_KEY);
    } catch {}
  }, []);

  return {
    messages,
    input,
    loading,
    error,
    conversationId,
    turnCount,
    remainingTurns,
    setInput,
    sendMessage,
    retry,
    clearMessages,
  };
}
