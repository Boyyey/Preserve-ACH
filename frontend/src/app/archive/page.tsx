"use client";

import { useEffect, useState } from "react";
import { api, Dialect, Recording } from "@/lib/api";
import { useLang } from "@/lib/use-lang";
import { t } from "@/lib/i18n";

export default function ArchivePage() {
  const lang = useLang();
  const [recordings, setRecordings] = useState<Recording[]>([]);
  const [dialects, setDialects] = useState<Dialect[]>([]);
  const [q, setQ] = useState("");
  const [kind, setKind] = useState("");

  useEffect(() => {
    api.dialects().then(setDialects).catch(() => {});
  }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      api.recordings({ q: q || undefined, kind: kind || undefined, limit: 100 })
        .then(setRecordings)
        .catch(() => setRecordings([]));
    }, 250);
    return () => clearTimeout(t);
  }, [q, kind]);

  const dialectName = (id: number | null) =>
    dialects.find((d) => d.id === id)?.name ?? (id ? `Dialect #${id}` : "Unknown");

  const fmtDuration = (s: number | null) =>
    s == null ? "—" : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "archive.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {lang === "fa"
            ? "گفتار واقعی اچمی — گفت‌وگو، قصه‌های مردمی، ترانه و خاطره‌ها — با رونوشت، برچسب گویش و پیگیری رضایت. ضبط‌ها فقط با اجازه منتشر می‌شوند."
            : "Real Achomi speech — conversations, folktales, songs, and memories — preserved with transcripts, dialect labels, and consent tracking. Recordings publish only with granted permission."}
        </p>
      </div>

      <div className="flex flex-wrap gap-3">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder={lang === "fa" ? "جست‌وجو در عنوان و رونوشت…" : "Search titles and transcripts…"}
          className="flex-1 min-w-64 rounded-lg border border-achomi-clay/30 bg-white px-4 py-2"
        />
        <select value={kind} onChange={(e) => setKind(e.target.value)} className="rounded-lg border border-achomi-clay/30 bg-white px-4 py-2">
          <option value="">{lang === "fa" ? "همه انواع" : "All kinds"}</option>
          {["conversation", "folktale", "song", "interview", "proverb", "teaching", "other"].map((k) => (
            <option key={k} value={k}>{k}</option>
          ))}
        </select>
      </div>

      <div className="space-y-4">
        {recordings.map((r) => (
          <article key={r.id} className="rounded-xl border border-achomi-clay/20 bg-white/70 p-5">
            <div className="flex flex-wrap items-baseline gap-3">
              <h2 className="text-lg font-bold">{r.title}</h2>
              <span className="rounded-full bg-achomi-ocean/10 px-2 py-0.5 text-xs font-medium text-achomi-ocean">{r.kind}</span>
              <span className="rounded-full bg-achomi-clay/10 px-2 py-0.5 text-xs text-achomi-clay">{dialectName(r.dialect_id)}</span>
              <span className="text-xs text-achomi-ink/40">{fmtDuration(r.duration_seconds)}</span>
            </div>
            {r.context && <p className="mt-1 text-sm text-achomi-ink/60">{r.context}</p>}
            {r.audio_web_path && (
              <audio controls src={`/media/${r.audio_web_path}`} className="mt-3 w-full max-w-lg" />
            )}
            {r.transcript_achomi && (
              <details className="mt-3 text-sm">
                <summary className="cursor-pointer text-achomi-ink/60 hover:text-achomi-ink">{t(lang, "archive.transcript")}</summary>
                <div className="mt-2 space-y-1">
                  <p><span className="text-achomi-ink/40">Achomi: </span>{r.transcript_achomi}</p>
                  {r.transcript_persian && <p><span className="text-achomi-ink/40">فارسی: </span>{r.transcript_persian}</p>}
                  {r.transcript_english && <p><span className="text-achomi-ink/40">English: </span>{r.transcript_english}</p>}
                </div>
              </details>
            )}
          </article>
        ))}
        {recordings.length === 0 && (
          <p className="text-achomi-ink/50">
            {lang === "fa"
              ? "هنوز ضبط عمومی نیست. این بایگانی از طریق مشارکت‌های جامعه رشد می‌کند — هر ضبط با نسخه اصلی آرشیوی جدا از نسخه وب نگهداری می‌شود."
              : "No public recordings yet. This archive grows through community contributions — every recording is stored with archival masters kept separately from web derivatives."}
          </p>
        )}
      </div>
    </div>
  );
}
