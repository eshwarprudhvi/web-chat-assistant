/**
 * Type definitions for the Website Chat Assistant.
 */

export interface NavigationTarget {
  route: string;
  url: string;
  section_title?: string | null;
  selector?: string | null;
}

export interface ChatResponse {
  conversation_id?: string;
  turn_count?: number;
  remaining_turns?: number;
  answer: string;
  grounded: boolean;
  navigation: NavigationTarget | null;
  source_chunk_ids: string[];
}

export type ChatApiResponse = ChatResponse;

export interface ChatCitation {
  source_id: string;
  title?: string | null;
  url?: string | null;
  section_path?: string | null;
  heading?: string | null;
}

export interface ChatMetadata {
  request_id?: string;
  latency_ms?: number;
  retrieval_latency_ms?: number | null;
  generation_latency_ms?: number | null;
  candidate_count?: number | null;
  context_count?: number | null;
  citation_count?: number | null;
}

export interface ApiErrorDetail {
  code: string;
  message: string;
}

export interface ApiErrorResponse {
  error?: ApiErrorDetail;
  detail?: string | any;
  request_id?: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  conversation_id?: string;
  turn_count?: number;
  remaining_turns?: number;
  grounded?: boolean;
  navigation?: NavigationTarget | null;
  source_chunk_ids?: string[];
  citations?: ChatCitation[];
  isRefusal?: boolean;
  metadata?: ChatMetadata;
  timestamp: number;
}
