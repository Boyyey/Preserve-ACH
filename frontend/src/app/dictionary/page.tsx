"use client";

import { useEffect, useMemo, useState } from "react";
import { api, AskResponse, Dialect, Lexeme } from "@/lib/api";
import { useLang } from "@/lib/use-lang";
import { t } from "@/lib/i18n";

export default function DictionaryPage() {
  const lang = useLang();
  const [dialects, setDialects] = useState<Dialect[]>([]);
  const [q, setQ] = useState("");
  const [dialectId, setDialectId] = useState("");
  const [words, setWords] = useState<Lexeme[]>([]);
  const [compareResults, setCompareResults] = useState<Lexeme[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const [asking, setAsking] = useState(false);

  useEffect(() => {
    api.dialects().then(setDialects).catch(() => {});
  }, []);

  const dialectName = useMemo(() => {
    const map = new Map(dialects.map((d) => [d.id, d.name]));
    return (id: number) => map.get(id) ?? `Dialect #${id}`;
  }, [dialects]);

  async function search(e?: React.FormEvent) {
    e?.preventDefault();
    setLoading(true);
    setCompareResults(null);
    try {
      setWords(await api.words({ q: q || undefined, dialect_id: dialectId || undefined, limit: 100 }));
    } finally {
      setLoading(false);
    }
  }

  async function ask(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    setAsking(true);
    try {
      setAnswer(await api.ask(question.trim(), dialectId ? Number(dialectId) : undefined));
    } catch {
      setAnswer(null);
    } finally {
      setAsking(false);
    }
  }

  async function compare() {
    if (!q.trim()) return;
    setLoading(true);
    try {
      setCompareResults(await api.compare(q.trim()));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "dict.title")}</h1>
        <p className="mt-1 text-achomi-ink/60">{t(lang, "dict.subtitle")}</p>
      </div>

      <form onSubmit={search} className="flex flex-wrap gap-3">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder={t(lang, "dict.search.placeholder")}
          className="flex-1 min-w-64 rounded-lg border border-achomi-clay/30 bg-white px-4 py-2"
        />
        <select
          value={dialectId}
          onChange={(e) => setDialectId(e.target.value)}
          className="rounded-lg border border-achomi-clay/30 bg-white px-4 py-2"
        >
          <option value="">{t(lang, "dict.all")}</option>
          {dialects.map((d) => (
            <option key={d.id} value={d.id}>{d.name}</option>
          ))}
        </select>
        <button className="rounded-lg bg-achomi-clay px-5 py-2 font-semibold text-white">{t(lang, "dict.search")}</button>
        <button type="button" onClick={compare} className="rounded-lg border border-achomi-ocean px-5 py-2 font-semibold text-achomi-ocean">
          {t(lang, "dict.compare")}
        </button>
      </form>

      {compareResults && (
        <section className="rounded-xl border border-achomi-ocean/40 bg-white/70 p-5">
          <h2 className="font-bold mb-3">{lang === "fa" ? "مقایسه گویش‌ها" : "Dialect comparison"} — “{q}”</h2>
          {compareResults.length === 0 ? (
            <p className="text-sm text-achomi-ink/60">{lang === "fa" ? "هنوز صورت مستندی برای این مفهوم ثبت نشده." : "No forms recorded yet for this concept."}</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left border-b border-achomi-clay/20">
                    <th className="py-2 pr-4">Dialect</th><th className="pr-4">Form</th>
                    <th className="pr-4">IPA</th><th className="pr-4">Persian</th>
                    <th className="pr-4">English</th><th>Verified</th>
                  </tr>
                </thead>
                <tbody>
                  {compareResults.map((w) => (
                    <tr key={w.id} className="border-b border-achomi-clay/10">
                      <td className="py-2 pr-4 font-medium">{dialectName(w.dialect_id)}</td>
                      <td className="pr-4">{w.lemma}{w.transliteration ? ` (${w.transliteration})` : ""}</td>
                      <td className="pr-4 text-achomi-ink/60">{w.ipa ?? "—"}</td>
                      <td className="pr-4">{w.persian_gloss ?? "—"}</td>
                      <td className="pr-4">{w.english_gloss ?? "—"}</td>
                      <td>{w.verified ? "✓" : "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {loading && <p className="text-sm text-achomi-ink/50">{t(lang, "dict.loading")}</p>}

      <section className="space-y-3">
        {words.map((w) => (
          <article key={w.id} className="rounded-xl border border-achomi-clay/20 bg-white/70 p-4">
            <div className="flex flex-wrap items-baseline gap-3">
              <h3 className="text-xl font-bold">{w.lemma}</h3>
              {w.transliteration && <span className="text-achomi-ink/50">/{w.transliteration}/</span>}
              <span className="rounded-full bg-achomi-ocean/10 px-2 py-0.5 text-xs font-medium text-achomi-ocean">
                {dialectName(w.dialect_id)}
              </span>
              {w.pos && <span className="text-xs uppercase tracking-wide text-achomi-ink/50">{w.pos}</span>}
              {w.ipa && <span className="text-sm text-achomi-ink/50">[{w.ipa}]</span>}
              {!w.verified && <span className="text-xs text-amber-600">{t(lang, "dict.unverified")}</span>}
            </div>
            <div className="mt-2 flex flex-wrap gap-6 text-sm">
              {w.persian_gloss && <span><span className="text-achomi-ink/40">فارسی: </span>{w.persian_gloss}</span>}
              {w.english_gloss && <span><span className="text-achomi-ink/40">English: </span>{w.english_gloss}</span>}
            </div>
            {w.examples.length > 0 && (
              <ul className="mt-3 space-y-1 text-sm text-achomi-ink/70">
                {w.examples.map((ex) => (
                  <li key={ex.id}>
                    {ex.text_achomi}
                    {ex.text_english && <span className="text-achomi-ink/40"> — {ex.text_english}</span>}
                  </li>
                ))}
              </ul>
            )}
            {w.pronunciations.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-2">
                {w.pronunciations.filter((p) => p.audio_web_path).map((p) => (
                  <span key={p.id} className="inline-flex items-center gap-2 text-xs text-achomi-ink/60">
                    <audio controls preload="none" src={`/media/${p.audio_web_path}`} className="h-7 w-36" />
                    <span className="text-achomi-ink/40">{p.ipa}</span>
                  </span>
                ))}
              </div>
            )}
            {w.etymology && <p className="mt-2 text-xs text-achomi-ink/50">{lang === "fa" ? "ریشه‌شناسی" : "Etymology"}: {w.etymology}</p>}
          </article>
        ))}
        {!loading && words.length === 0 && (
          <p className="text-achomi-ink/50">{t(lang, "dict.noresults")}</p>
        )}
      </section>

      <section className="rounded-xl border border-achomi-ocean/30 bg-white/70 p-6">
        <h2 className="text-xl font-bold">{t(lang, "dict.ask.title")}</h2>
        <p className="mt-1 text-sm text-achomi-ink/60">
          {lang === "fa"
            ? "مربی بازیابی‌محور که فقط از مدخل‌های مستند و منبع‌دار پاسخ می‌دهد — هرگز اچمی جعل نمی‌کند."
            : "A retrieval-based tutor that answers only from documented, sourced entries — it never invents Achomi."}
        </p>
        <form onSubmit={ask} className="mt-3 flex gap-3">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={lang === "fa" ? "مثلاً «کلمه اوزی برای آب چه معنی دارد؟»" : 'e.g. "what does the Evazi word for water mean?"'}
            className="flex-1 rounded-lg border border-achomi-clay/30 bg-white px-4 py-2"
          />
          <button disabled={asking} className="rounded-lg bg-achomi-ocean px-5 py-2 font-semibold text-white disabled:opacity-50">
            {asking ? "…" : t(lang, "dict.ask.button")}
          </button>
        </form>
        {answer && (
          <div className="mt-4 rounded-lg bg-achomi-sand/60 p-4 text-sm whitespace-pre-wrap">{answer.answer}</div>
        )}
      </section>
    </div>
  );
}
