import Link from "next/link";
import { api } from "@/lib/api";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";

export const dynamic = "force-dynamic";

export default async function Home() {
  const lang = await getLang();
  let stats = null;
  try {
    stats = await api.stats();
  } catch {
    // backend may not be running yet
  }

  const pillars = [
    { title: t(lang, "p1.title"), href: "/dictionary", desc: t(lang, "p1.desc") },
    { title: t(lang, "p2.title"), href: "/archive", desc: t(lang, "p2.desc") },
    { title: t(lang, "p3.title"), href: "/academy", desc: t(lang, "p3.desc") },
    { title: t(lang, "p4.title"), href: "/atlas", desc: t(lang, "p4.desc") },
    { title: t(lang, "p5.title"), href: "/library", desc: t(lang, "p5.desc") },
    { title: t(lang, "p6.title"), href: "/community", desc: t(lang, "p6.desc") },
  ];

  return (
    <div className="space-y-16">
      <section className="pt-10 pb-6 text-center">
        <p className="text-sm uppercase tracking-[0.3em] text-achomi-clay">{t(lang, "home.tagline")}</p>
        <h1 className="mt-4 text-5xl font-bold">ACHOMI</h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-achomi-ink/70">
          {t(lang, "home.intro")}
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <Link href="/dictionary" className="rounded-lg bg-achomi-clay px-6 py-3 font-semibold text-white hover:opacity-90">
            {t(lang, "home.explore")}
          </Link>
          <Link href="/community" className="rounded-lg border border-achomi-clay px-6 py-3 font-semibold text-achomi-clay hover:bg-achomi-clay/10">
            {t(lang, "home.contribute")}
          </Link>
        </div>
      </section>

      {stats && (
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
          {[
            [stats.dialects, t(lang, "home.stats.dialects")],
            [stats.lexemes, t(lang, "home.stats.lexemes")],
            [stats.verified_lexemes, t(lang, "home.stats.verified")],
            [stats.public_recordings, t(lang, "home.stats.recordings")],
          ].map(([n, label]) => (
            <div key={String(label)} className="rounded-xl border border-achomi-clay/20 bg-white/60 p-6">
              <div className="text-3xl font-bold text-achomi-ocean">{n}</div>
              <div className="mt-1 text-sm text-achomi-ink/60">{label}</div>
            </div>
          ))}
        </section>
      )}

      <section>
        <h2 className="text-2xl font-bold mb-6">{t(lang, "home.platform")}</h2>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {pillars.map((p) => (
            <Link key={p.title} href={p.href} className="rounded-xl border border-achomi-clay/20 bg-white/60 p-5 hover:border-achomi-clay hover:shadow-sm transition">
              <h3 className="font-semibold text-lg text-achomi-ink">{p.title}</h3>
              <p className="mt-2 text-sm text-achomi-ink/60">{p.desc}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="rounded-xl border border-achomi-clay/30 bg-white/70 p-6">
        <h2 className="text-xl font-bold">{t(lang, "home.integrity.title")}</h2>
        <p className="mt-2 text-sm text-achomi-ink/70 leading-relaxed">
          {t(lang, "home.integrity.body")}
        </p>
      </section>
    </div>
  );
}
