/**
 * API client for the WorkFlowHub AI Assistant.
 * Connects to the FastAPI /chat endpoint with SQLite conversation memory
 * and turn limit error handling.
 */

import { ChatResponse, ApiErrorResponse } from '../types/chat';

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  'http://localhost:8000'
).replace(/\/+$/, '');

export class ChatApiError extends Error {
  code: string;
  requestId?: string;

  constructor(message: string, code: string = 'CHAT_API_ERROR', requestId?: string) {
    super(message);
    this.name = 'ChatApiError';
    this.code = code;
    this.requestId = requestId;
  }
}

/**
 * Sends a query to the backend FastAPI /chat endpoint.
 *
 * Request:
 * POST http://localhost:8000/chat
 * {
 *   "conversation_id": "...",  // optional
 *   "message": "..."
 * }
 */
export async function sendChatMessage(
  message: string,
  conversationId?: string | null,
  signal?: AbortSignal
): Promise<ChatResponse> {
  const cleanMessage = message.trim();
  if (!cleanMessage) {
    throw new ChatApiError('Please enter a question to ask.', 'EMPTY_QUERY');
  }
  if (cleanMessage.length > 1000) {
    throw new ChatApiError('Question cannot exceed 1000 characters.', 'MESSAGE_TOO_LONG');
  }

  const endpoint = `${API_BASE_URL}/chat`;

  const payload: { message: string; conversation_id?: string } = {
    message: cleanMessage,
  };
  if (conversationId && conversationId.trim()) {
    payload.conversation_id = conversationId.trim();
  }

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
      signal,
    });

    if (!response.ok) {
      let errorMessage = "Sorry, I couldn't process that request right now. Please try again.";
      let errorCode = `HTTP_${response.status}`;

      if (response.status === 422) {
        errorMessage = 'Please enter a valid question.';
      } else if (response.status === 404) {
        errorMessage = 'Conversation session expired or not found. A new session will be created.';
      } else if (response.status === 429) {
        errorCode = 'CONVERSATION_LIMIT_REACHED';
        errorMessage =
          'This conversation has reached its 20-request limit. Start a new conversation to continue.';
      }

      try {
        const errorData: any = await response.json();
        if (response.status === 429) {
          errorCode = errorData?.detail?.code || 'CONVERSATION_LIMIT_REACHED';
          errorMessage =
            errorData?.detail?.message ||
            'This conversation has reached its 20-request limit. Start a new conversation to continue.';
        } else if (response.status === 422 && errorData?.detail) {
          errorMessage = 'Please enter a valid question.';
        }
      } catch {
        // Fallback to defaults
      }

      throw new ChatApiError(errorMessage, errorCode);
    }

    const data: ChatResponse = await response.json();
    return data;
  } catch (error: any) {
    if (error instanceof ChatApiError) {
      throw error;
    }

    if (error.name === 'AbortError') {
      throw new ChatApiError('Request was canceled.', 'ABORTED');
    }

    // Network disconnection or server unreachable
    throw new ChatApiError(
      "Sorry, I couldn't process that request right now. Please try again.",
      'NETWORK_ERROR'
    );
  }
}

export interface StreamStartData {
  conversation_id: string;
  turn_count: number;
  remaining_turns: number;
}

export interface StreamHandlers {
  onStart?: (data: StreamStartData) => void;
  onToken?: (text: string) => void;
  onComplete?: (data: ChatResponse) => void;
  onError?: (error: ChatApiError) => void;
}

/**
 * Streams a query to the backend FastAPI /chat/stream SSE endpoint.
 * Progressive tokens are delivered via handlers.onToken.
 * Completion metadata is delivered via handlers.onComplete.
 */
export async function streamChatMessage(
  message: string,
  conversationId?: string | null,
  handlers: StreamHandlers = {},
  signal?: AbortSignal
): Promise<ChatResponse> {
  const cleanMessage = message.trim();
  if (!cleanMessage) {
    throw new ChatApiError('Please enter a question to ask.', 'EMPTY_QUERY');
  }
  if (cleanMessage.length > 1000) {
    throw new ChatApiError('Question cannot exceed 1000 characters.', 'MESSAGE_TOO_LONG');
  }

  const endpoint = `${API_BASE_URL}/chat/stream`;

  const payload: { message: string; conversation_id?: string } = {
    message: cleanMessage,
  };
  if (conversationId && conversationId.trim()) {
    payload.conversation_id = conversationId.trim();
  }

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
      signal,
    });

    if (!response.ok) {
      let errorMessage = "Sorry, I couldn't process that request right now. Please try again.";
      let errorCode = `HTTP_${response.status}`;

      if (response.status === 422) {
        errorMessage = 'Please enter a valid question.';
      } else if (response.status === 404) {
        errorMessage = 'Conversation session expired or not found. A new session will be created.';
      } else if (response.status === 429) {
        errorCode = 'CONVERSATION_LIMIT_REACHED';
        errorMessage =
          'This conversation has reached its 20-request limit. Start a new conversation to continue.';
      }

      try {
        const errorData: any = await response.json();
        if (response.status === 429) {
          errorCode = errorData?.detail?.code || 'CONVERSATION_LIMIT_REACHED';
          errorMessage =
            errorData?.detail?.message ||
            'This conversation has reached its 20-request limit. Start a new conversation to continue.';
        } else if (response.status === 422 && errorData?.detail) {
          errorMessage = 'Please enter a valid question.';
        }
      } catch {
        // Fallback to defaults
      }

      throw new ChatApiError(errorMessage, errorCode);
    }

    if (!response.body) {
      throw new ChatApiError('No response stream received from server.', 'STREAM_ERROR');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';
    let currentEvent = 'message';
    let finalResponse: ChatResponse | null = null;

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const rawLine of lines) {
          const line = rawLine.replace(/\r$/, '');
          if (!line) {
            currentEvent = 'message';
            continue;
          }
          if (line.startsWith('event: ')) {
            currentEvent = line.slice(7).trim();
          } else if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            try {
              const parsed = JSON.parse(dataStr);
              if (currentEvent === 'start') {
                handlers.onStart?.(parsed);
              } else if (currentEvent === 'token') {
                handlers.onToken?.(parsed.text || '');
              } else if (currentEvent === 'complete') {
                finalResponse = parsed as ChatResponse;
                handlers.onComplete?.(finalResponse);
              } else if (currentEvent === 'error') {
                const streamErr = new ChatApiError(
                  parsed.message || 'Stream error occurred.',
                  parsed.code || 'STREAM_ERROR'
                );
                handlers.onError?.(streamErr);
                throw streamErr;
              }
            } catch (err: any) {
              if (err instanceof ChatApiError) throw err;
            }
          }
        }
      }

      // Process any trailing buffered data
      if (buffer.trim()) {
        const line = buffer.trim();
        if (line.startsWith('data: ')) {
          try {
            const parsed = JSON.parse(line.slice(6));
            if (currentEvent === 'complete') {
              finalResponse = parsed as ChatResponse;
              handlers.onComplete?.(finalResponse);
            }
          } catch {}
        }
      }
    } finally {
      reader.releaseLock();
    }

    if (!finalResponse) {
      throw new ChatApiError('Stream closed before response was completed.', 'INCOMPLETE_STREAM');
    }

    return finalResponse;
  } catch (error: any) {
    if (error instanceof ChatApiError) {
      throw error;
    }

    if (error.name === 'AbortError') {
      throw new ChatApiError('Request was canceled.', 'ABORTED');
    }

    throw new ChatApiError(
      "Sorry, I couldn't process that request right now. Please try again.",
      'NETWORK_ERROR'
    );
  }
}

/**
 * Dedicated chat service object for clean abstraction.
 */
export const chatService = {
  sendMessage: sendChatMessage,
  streamMessage: streamChatMessage,
};
