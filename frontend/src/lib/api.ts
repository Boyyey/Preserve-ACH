// Server components need an absolute URL; browser calls go through the
// Next.js /api + /media rewrites so CORS never applies regardless of origin.
const API_BASE = `${(process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/+$/, "").replace(/\/api$/, "")}/api`;
const API = typeof window === "undefined" ? API_BASE : "/api";

export interface Dialect {
  id: number;
  name: string;
  iso_code: string | null;
  region: string | null;
  description: string | null;
  status: string;
}

export interface ExampleSentence {
  id: number;
  text_achomi: string;
  text_persian: string | null;
  text_english: string | null;
  verified: boolean;
  source: string | null;
}

export interface Pronunciation {
  id: number;
  ipa: string;
  audio_archival_path: string | null;
  audio_web_path: string | null;
  speaker_id: number | null;
  note: string | null;
}

export interface Lexeme {
  id: number;
  lemma: string;
  transliteration: string | null;
  dialect_id: number;
  pos: string | null;
  ipa: string | null;
  persian_gloss: string | null;
  english_gloss: string | null;
  etymology: string | null;
  source: string | null;
  verified: boolean;
  examples: ExampleSentence[];
  pronunciations: Pronunciation[];
}

export interface Exercise {
  id: number;
  lesson_id: number;
  kind: string;
  question: string;
  options: string[] | null;
  answer: string;
  lexeme_id: number | null;
  order_index: number;
}

export interface ContributorCreated {
  id: number;
  handle: string;
  display_name: string | null;
  role: string;
  dialect_id: number | null;
  verified: boolean;
  api_token: string;
}

export interface Recording {
  id: number;
  title: string;
  kind: string;
  dialect_id: number | null;
  audio_web_path: string | null;
  duration_seconds: number | null;
  transcript_achomi: string | null;
  transcript_persian: string | null;
  transcript_english: string | null;
  context: string | null;
  recorded_at: string | null;
  consent_status: string;
  access_level: string;
  verified: boolean;
}

export interface Contribution {
  id: number;
  type: string;
  payload: Record<string, unknown>;
  status: "pending" | "approved" | "rejected";
  submitted_by_id: number | null;
  review_note: string | null;
  created_at: string;
}

export interface CommunitySite {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  dialect_id: number | null;
  country: string;
  description: string | null;
  notes: string | null;
  verified: boolean;
}

export interface Document {
  id: number;
  title: string;
  kind: string;
  language: string;
  dialect_id: number | null;
  file_archival_path: string | null;
  file_web_path: string | null;
  mime_type: string | null;
  description: string | null;
  transcription: string | null;
  access_level: string;
  consent_status: string;
  verified: boolean;
  created_at: string;
}

export interface Lesson {
  id: number;
  title: string;
  level: string;
  order_index: number;
  summary: string | null;
  body_markdown: string | null;
  dialect_id: number | null;
  lexeme_ids: number[];
  published: boolean;
}

export interface AskResponse {
  answer: string;
  matches: Lexeme[];
  note: string;
}

export interface Stats {
  dialects: number;
  lexemes: number;
  verified_lexemes: number;
  recordings: number;
  public_recordings: number;
  lexemes_per_dialect: Record<number, number>;
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`, { next: { revalidate: 30 } });
  if (!res.ok) throw new Error(`API ${path} -> ${res.status}`);
  return res.json();
}

export const api = {
  stats: () => get<Stats>("/stats"),
  dialects: () => get<Dialect[]>("/dialects"),
  communitySites: () => get<CommunitySite[]>("/community-sites"),
  documents: (params: Record<string, string | number | undefined> = {}) => {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== "") qs.set(k, String(v));
    return get<Document[]>(`/documents?${qs}`);
  },
  lessons: () => get<Lesson[]>("/lessons"),
  lesson: (id: number) => get<Lesson>(`/lessons/${id}`),
  lessonVocabulary: (id: number) => get<Lexeme[]>(`/lessons/${id}/vocabulary`),
  lessonExercises: (id: number) => get<Exercise[]>(`/lessons/${id}/exercises`),
  registerContributor: async (handle: string, display_name?: string): Promise<ContributorCreated> => {
    const res = await fetch(`${API}/contributors`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ handle, display_name }),
    });
    if (!res.ok) throw new Error(`register -> ${res.status}`);
    return res.json();
  },
  ask: async (question: string, dialect_id?: number): Promise<AskResponse> => {
    const res = await fetch(`${API}/ai/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, dialect_id, limit: 5 }),
    });
    if (!res.ok) throw new Error(`ask -> ${res.status}`);
    return res.json();
  },
  words: (params: Record<string, string | number | boolean | undefined>) => {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== "") qs.set(k, String(v));
    return get<Lexeme[]>(`/words?${qs}`);
  },
  compare: (lemma: string) => get<Lexeme[]>(`/words/compare?lemma=${encodeURIComponent(lemma)}`),
  recordings: (params: Record<string, string | number | undefined> = {}) => {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== "") qs.set(k, String(v));
    return get<Recording[]>(`/recordings?${qs}`);
  },
  contributions: (status?: string) => get<Contribution[]>(`/contributions${status ? `?status=${status}` : ""}`),
};
