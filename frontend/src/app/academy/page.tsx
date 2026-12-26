import Link from "next/link";
import { api, Lesson } from "@/lib/api";
import Markdown from "@/components/Markdown";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";

export const dynamic = "force-dynamic";

const LEVEL_ORDER = ["beginner", "elementary", "intermediate", "advanced"];
const LEVEL_FA: Record<string, string> = {
  beginner: "مبتدی", elementary: "ابتدایی", intermediate: "متوسط", advanced: "پیشرفته",
};

export default async function AcademyPage() {
  const lang = await getLang();
  let lessons: Lesson[] = [];
  let error = false;
  try {
    lessons = await api.lessons();
  } catch {
    error = true;
  }

  const byLevel = LEVEL_ORDER
    .map((level) => ({ level, items: lessons.filter((l) => l.level === level) }))
    .filter((g) => g.items.length > 0);

  return (
    <div className="space-y-10">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "academy.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {t(lang, "academy.subtitle")}
        </p>
      </div>
      {error && <p className="text-achomi-ink/50">{t(lang, "api.down")} {t(lang, "academy.title")}.</p>}

      {byLevel.map((group) => (
        <section key={group.level}>
          <h2 className="text-xl font-bold capitalize mb-4">{lang === "fa" ? LEVEL_FA[group.level] ?? group.level : group.level}</h2>
          <div className="space-y-4">
            {group.items.map((l) => (
              <article key={l.id} className="rounded-xl border border-achomi-clay/20 bg-white/70 p-6">
                <div className="flex items-baseline gap-3">
                  <span className="text-sm text-achomi-clay font-semibold">#{l.order_index + 1}</span>
                  <Link href={`/academy/${l.id}`} className="text-lg font-bold hover:text-achomi-clay">
                    {l.title}
                  </Link>
                </div>
                {l.summary && <p className="mt-1 text-sm text-achomi-ink/60">{l.summary}</p>}
                {l.body_markdown && (
                  <details className="mt-3">
                    <summary className="cursor-pointer text-sm text-achomi-ink/50 hover:text-achomi-ink">{t(lang, "academy.preview")}</summary>
                    <div className="mt-2"><Markdown content={l.body_markdown} /></div>
                  </details>
                )}
                {l.lexeme_ids.length > 0 && (
                  <p className="mt-3 text-xs text-achomi-ink/40">
                    {t(lang, "academy.teaches")} {l.lexeme_ids.length} {t(lang, "academy.entries")}
                  </p>
                )}
              </article>
            ))}
          </div>
        </section>
      ))}

      {lessons.length === 0 && !error && (
        <div className="rounded-xl border border-dashed border-achomi-clay/40 bg-white/50 p-8 text-center text-achomi-ink/50">
          {lang === "fa"
            ? "درس‌های زبانی با گویشوران و زبان‌شناسان در حال آماده‌سازی است و پس از بازبینی جامعه اینجا منتشر می‌شوند."
            : "Language lessons are being prepared with native speakers and linguists. They will appear here once community-reviewed."}
        </div>
      )}

      <section className="rounded-xl border border-achomi-clay/30 bg-white/70 p-6">
        <h2 className="text-xl font-bold">{t(lang, "academy.grandparents.title")}</h2>
        <p className="mt-2 text-sm text-achomi-ink/70 leading-relaxed">
          {t(lang, "academy.grandparents.body")}
        </p>
      </section>
    </div>
  );
}
