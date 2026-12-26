import { api, Document, Dialect } from "@/lib/api";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";

export const dynamic = "force-dynamic";

const KIND_LABELS: Record<string, string> = {
  book: "Book", poem: "Poem", manuscript: "Manuscript", research: "Research",
  recipe: "Recipe", recording: "Recording", other: "Other",
};

export default async function LibraryPage() {
  const lang = await getLang();
  let documents: Document[] = [];
  let dialects: Dialect[] = [];
  let error = false;
  try {
    [documents, dialects] = await Promise.all([api.documents({ limit: 100 }), api.dialects()]);
  } catch {
    error = true;
  }
  const dialectName = (id: number | null) =>
    dialects.find((d) => d.id === id)?.name ?? null;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "library.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {lang === "fa"
            ? "کتاب‌ها، اشعار، دست‌نوشته‌ها، پژوهش‌ها و رسانه‌های مربوط به زبان اچمی — اسناد اصلی حفظ‌شده، نه فقط رونوشت. موارد فقط با اجازه منتشر می‌شوند."
            : "Achomi books, poems, manuscripts, research, recipes, and oral literature — original documents preserved, not just transcriptions. Items appear here only with granted permission."}
        </p>
      </div>
      {error && <p className="text-achomi-ink/50">{t(lang, "api.down")} {t(lang, "library.title")}.</p>}
      <div className="grid gap-4 md:grid-cols-2">
        {documents.map((d) => (
          <article key={d.id} className="rounded-xl border border-achomi-clay/20 bg-white/70 p-5">
            <div className="flex flex-wrap items-baseline gap-2">
              <h2 className="text-lg font-bold">{d.title}</h2>
              <span className="rounded-full bg-achomi-clay/10 px-2 py-0.5 text-xs font-medium text-achomi-clay">
                {KIND_LABELS[d.kind] ?? d.kind}
              </span>
              {dialectName(d.dialect_id) && (
                <span className="rounded-full bg-achomi-ocean/10 px-2 py-0.5 text-xs text-achomi-ocean">
                  {dialectName(d.dialect_id)}
                </span>
              )}
            </div>
            {d.description && (
              <p className="mt-2 text-sm text-achomi-ink/70 whitespace-pre-line">
                {d.description.split(/(https?:\/\/[^\s)]+)/g).map((part, i) =>
                  part.startsWith("http") ? (
                    <a key={i} href={part} target="_blank" rel="noreferrer" className="text-achomi-ocean hover:underline break-all">{part}</a>
                  ) : (
                    <span key={i}>{part}</span>
                  )
                )}
              </p>
            )}
            <div className="mt-3 flex gap-3 text-sm">
              {d.file_web_path && (
                <a href={`/media/${d.file_web_path}`} target="_blank" rel="noreferrer" className="text-achomi-ocean hover:underline">
                  {lang === "fa" ? "باز کردن سند ↗" : "Open document ↗"}
                </a>
              )}
              {d.transcription && (
                <details className="flex-1">
                  <summary className="cursor-pointer text-achomi-ink/50 hover:text-achomi-ink">{t(lang, "library.transcription")}</summary>
                  <p className="mt-2 max-h-64 overflow-y-auto whitespace-pre-line rounded-lg bg-achomi-sand/50 p-3 text-xs leading-relaxed text-achomi-ink/70">
                    {d.transcription}
                  </p>
                </details>
              )}
            </div>
          </article>
        ))}
      </div>
      {documents.length === 0 && !error && (
        <div className="rounded-xl border border-dashed border-achomi-clay/40 bg-white/50 p-8 text-center text-achomi-ink/50">
          {lang === "fa"
            ? "هنوز سند عمومی نیست. مجموعه از طریق مشارکت‌های بازبینی‌شده جامعه رشد می‌کند."
            : "No public documents yet. The collection grows through reviewed community submissions."}
        </div>
      )}
    </div>
  );
}
