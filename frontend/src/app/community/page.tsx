"use client";

import { useEffect, useState } from "react";
import { api, Contribution, Dialect } from "@/lib/api";
import { useLang } from "@/lib/use-lang";
import { t } from "@/lib/i18n";

const API = process.env.NEXT_PUBLIC_API_URL || "/api";

export default function CommunityPage() {
  const lang = useLang();
  const [dialects, setDialects] = useState<Dialect[]>([]);
  const [contributions, setContributions] = useState<Contribution[]>([]);
  const [form, setForm] = useState({ lemma: "", dialect_id: "", transliteration: "", persian_gloss: "", english_gloss: "", ipa: "" });
  const [message, setMessage] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [handle, setHandle] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [registering, setRegistering] = useState(false);

  useEffect(() => {
    const saved = typeof window !== "undefined" ? localStorage.getItem("achomi_token") : null;
    if (saved) setToken(saved);
  }, []);

  useEffect(() => {
    api.dialects().then(setDialects).catch(() => {});
    api.contributions().then(setContributions).catch(() => {});
  }, []);

  async function register(e: React.FormEvent) {
    e.preventDefault();
    setRegistering(true);
    try {
      const c = await api.registerContributor(handle);
      setToken(c.api_token);
      localStorage.setItem("achomi_token", c.api_token);
      setMessage(`Registered as @${c.handle}. Your contributions will be attributed to you.`);
    } catch (err) {
      setMessage(`Registration failed: ${String(err)}`);
    } finally {
      setRegistering(false);
    }
  }

  async function submitWord(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setMessage(null);
    try {
      const res = await fetch(`${API}/contributions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          type: "word",
          payload: {
            lemma: form.lemma,
            dialect_id: Number(form.dialect_id),
            transliteration: form.transliteration || null,
            persian_gloss: form.persian_gloss || null,
            english_gloss: form.english_gloss || null,
            ipa: form.ipa || null,
          },
        }),
      });
      if (!res.ok) throw new Error(await res.text());
      setMessage("Contribution submitted for community review.");
      setForm({ lemma: "", dialect_id: "", transliteration: "", persian_gloss: "", english_gloss: "", ipa: "" });
      api.contributions().then(setContributions).catch(() => {});
    } catch (err) {
      setMessage(`Submission failed: ${String(err)}`);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-10">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "community.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {lang === "fa"
            ? "اَچُمی با گویشورانش زنده می‌ماند. واژه، جمله، ضبط و اصلاحات را مشارکت کنید — همه‌چیز پیش از تبدیل به مرجع از بررسی جامعه می‌گذرد."
            : "Achomi survives through its speakers. Contribute words, sentences, recordings, and corrections — everything passes through community review before becoming canonical."}
        </p>
      </div>

      <section className="rounded-xl border border-achomi-clay/20 bg-white/70 p-6">
        <h2 className="text-xl font-bold">{lang === "fa" ? "هویت مشارکت‌کننده" : "Contributor identity"}</h2>
        <p className="mt-1 text-sm text-achomi-ink/60">
          {lang === "fa"
            ? "برای انتساب مشارکت‌هایتان یک نام کاربری ثبت کنید. توکن شما فقط در همین مرورگر نگهداری می‌شود."
            : "Register a handle to attribute your contributions. Your token is stored only in this browser."}
        </p>
        <form onSubmit={register} className="mt-3 flex gap-3">
          <input
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            placeholder={lang === "fa" ? "یک نام کاربری انتخاب کنید" : "choose a handle"}
            className="flex-1 rounded-lg border border-achomi-clay/30 bg-white px-3 py-2 text-sm"
          />
          <button disabled={registering || !handle.trim()} className="rounded-lg bg-achomi-ocean px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">
            {registering ? "…" : token ? (lang === "fa" ? "ثبت مجدد" : "Re-register") : (lang === "fa" ? "ثبت نام" : "Register")}
          </button>
        </form>
        {token && <p className="mt-2 text-xs text-green-700">{lang === "fa" ? "✓ به‌عنوان مشارکت‌کننده احراز شد" : "✓ Authenticated as a contributor"}</p>}
      </section>

      <section className="rounded-xl border border-achomi-clay/20 bg-white/70 p-6">
        <h2 className="text-xl font-bold">{lang === "fa" ? "مشارکت یک واژه" : "Contribute a word"}</h2>
        <form onSubmit={submitWord} className="mt-4 grid gap-3 md:grid-cols-2">
          <label className="text-sm">
            <span className="block font-medium mb-1">{lang === "fa" ? "صورت اچمی *" : "Achomi form *"}</span>
            <input required value={form.lemma} onChange={(e) => setForm({ ...form, lemma: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2" />
          </label>
          <label className="text-sm">
            <span className="block font-medium mb-1">{t(lang, "dict.dialect")} *</span>
            <select required value={form.dialect_id} onChange={(e) => setForm({ ...form, dialect_id: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2">
              <option value="">{lang === "fa" ? "انتخاب…" : "Select…"}</option>
              {dialects.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
            </select>
          </label>
          <label className="text-sm">
            <span className="block font-medium mb-1">{t(lang, "dict.translit")}</span>
            <input value={form.transliteration} onChange={(e) => setForm({ ...form, transliteration: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2" />
          </label>
          <label className="text-sm">
            <span className="block font-medium mb-1">IPA</span>
            <input value={form.ipa} onChange={(e) => setForm({ ...form, ipa: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2" />
          </label>
          <label className="text-sm">
            <span className="block font-medium mb-1">{lang === "fa" ? "معنی فارسی" : "Persian meaning"}</span>
            <input value={form.persian_gloss} onChange={(e) => setForm({ ...form, persian_gloss: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2" />
          </label>
          <label className="text-sm">
            <span className="block font-medium mb-1">{lang === "fa" ? "معنی انگلیسی" : "English meaning"}</span>
            <input value={form.english_gloss} onChange={(e) => setForm({ ...form, english_gloss: e.target.value })}
              className="w-full rounded-lg border border-achomi-clay/30 bg-white px-3 py-2" />
          </label>
          <div className="md:col-span-2">
            <button disabled={submitting} className="rounded-lg bg-achomi-clay px-6 py-2 font-semibold text-white disabled:opacity-50">
              {submitting ? (lang === "fa" ? "در حال ارسال…" : "Submitting…") : (lang === "fa" ? "ارسال برای بازبینی" : "Submit for review")}
            </button>
            {message && <p className="mt-2 text-sm text-achomi-ink/60">{message}</p>}
          </div>
        </form>
      </section>

      <section>
        <h2 className="text-xl font-bold mb-3">{lang === "fa" ? "مشارکت‌های اخیر" : "Recent contributions"}</h2>
        <div className="space-y-2">
          {contributions.slice(0, 20).map((c) => (
            <div key={c.id} className="flex items-center justify-between rounded-lg border border-achomi-clay/15 bg-white/60 px-4 py-2 text-sm">
              <span>
                <span className="font-medium">#{c.id}</span> · {c.type} ·{" "}
                {typeof c.payload.lemma === "string" ? c.payload.lemma : JSON.stringify(c.payload).slice(0, 80)}
              </span>
              <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                c.status === "approved" ? "bg-green-100 text-green-700"
                : c.status === "rejected" ? "bg-red-100 text-red-700"
                : "bg-amber-100 text-amber-700"
              }`}>{c.status}</span>
            </div>
          ))}
          {contributions.length === 0 && <p className="text-sm text-achomi-ink/50">{lang === "fa" ? "هنوز مشارکتی نیست." : "No contributions yet."}</p>}
        </div>
      </section>
    </div>
  );
}
