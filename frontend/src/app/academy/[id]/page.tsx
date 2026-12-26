import Link from "next/link";
import { notFound } from "next/navigation";
import { api, Dialect } from "@/lib/api";
import Markdown from "@/components/Markdown";
import Quiz from "@/components/Quiz";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";

export const dynamic = "force-dynamic";

export default async function LessonPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const lessonId = Number(id);
  if (!Number.isFinite(lessonId)) notFound();
  const lang = await getLang();

  let lesson, vocabulary, exercises, dialects: Dialect[] = [];
  try {
    [lesson, vocabulary, exercises, dialects] = await Promise.all([
      api.lesson(lessonId),
      api.lessonVocabulary(lessonId),
      api.lessonExercises(lessonId),
      api.dialects(),
    ]);
  } catch {
    notFound();
  }

  const dialectName = dialects.find((d) => d.id === lesson.dialect_id)?.name;

  return (
    <div className="space-y-8 max-w-3xl">
      <div>
        <Link href="/academy" className="text-sm text-achomi-ink/50 hover:text-achomi-clay">{lang === "fa" ? "→ همه درس‌ها" : "← Academy"}</Link>
        <div className="mt-2 flex items-baseline gap-3">
          <span className="rounded-full bg-achomi-clay/10 px-2 py-0.5 text-xs font-medium text-achomi-clay capitalize">{lesson.level}</span>
          {dialectName && <span className="rounded-full bg-achomi-ocean/10 px-2 py-0.5 text-xs text-achomi-ocean">{dialectName}</span>}
        </div>
        <h1 className="mt-2 text-3xl font-bold">{lesson.title}</h1>
        {lesson.summary && <p className="mt-2 text-achomi-ink/60">{lesson.summary}</p>}
      </div>

      {lesson.body_markdown && (
        <article className="rounded-xl border border-achomi-clay/20 bg-white/70 p-6">
          <Markdown content={lesson.body_markdown} />
        </article>
      )}

      {vocabulary.length > 0 && (
        <section>
          <h2 className="text-xl font-bold mb-3">{t(lang, "academy.vocabulary")}</h2>
          <div className="space-y-2">
            {vocabulary.map((w) => (
              <div key={w.id} className="flex flex-wrap items-baseline gap-3 rounded-lg border border-achomi-clay/15 bg-white/60 px-4 py-2 text-sm">
                <span className="font-bold">{w.lemma}</span>
                {w.transliteration && <span className="text-achomi-ink/50">/{w.transliteration}/</span>}
                {w.persian_gloss && <span>{w.persian_gloss}</span>}
                {w.english_gloss && <span className="text-achomi-ink/50">— {w.english_gloss}</span>}
                {w.pronunciations?.[0]?.audio_web_path && (
                  <audio controls preload="none" src={`/media/${w.pronunciations[0].audio_web_path}`} className="h-8 w-40" />
                )}
              </div>
            ))}
          </div>
        </section>
      )}

      <Quiz exercises={exercises} />
    </div>
  );
}
