import { api, Dialect } from "@/lib/api";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";

export const dynamic = "force-dynamic";

export default async function DialectsPage() {
  const lang = await getLang();
  let dialects: Dialect[] = [];
  let error = false;
  try {
    dialects = await api.dialects();
  } catch {
    error = true;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t(lang, "dialects.title")}</h1>
        <p className="mt-1 max-w-2xl text-achomi-ink/60">
          {t(lang, "dialects.subtitle")}
        </p>
      </div>
      {error && <p className="text-achomi-ink/50">{t(lang, "api.down")} {t(lang, "dialects.title").toLowerCase()}.</p>}
      <div className="grid gap-4 md:grid-cols-2">
        {dialects.map((d) => (
          <div key={d.id} className="rounded-xl border border-achomi-clay/20 bg-white/70 p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold">{d.name}</h2>
              <span className="rounded-full bg-achomi-clay/10 px-2 py-0.5 text-xs font-medium text-achomi-clay">
                {d.status}
              </span>
            </div>
            {d.region && <p className="mt-1 text-sm text-achomi-ink/60">{d.region}</p>}
            {d.description && <p className="mt-2 text-sm text-achomi-ink/70">{d.description}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}
