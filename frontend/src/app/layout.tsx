import type { Metadata } from "next";
import Link from "next/link";
import { getLang } from "@/lib/lang-server";
import { t } from "@/lib/i18n";
import LangToggle from "@/components/LangToggle";
import "./globals.css";

export const metadata: Metadata = {
  title: "ACHOMI — The Living Language Project",
  description:
    "An open digital archive for the preservation, documentation, learning, and revitalization of the Achomi language.",
};

const NAV = [
  { href: "/dictionary", key: "nav.dictionary" },
  { href: "/dialects", key: "nav.dialects" },
  { href: "/archive", key: "nav.archive" },
  { href: "/academy", key: "nav.academy" },
  { href: "/library", key: "nav.library" },
  { href: "/atlas", key: "nav.atlas" },
  { href: "/community", key: "nav.community" },
];

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const lang = await getLang();
  return (
    <html lang={lang} dir={lang === "fa" ? "rtl" : "ltr"}>
      <body className="min-h-screen font-sans antialiased">
        <header className="border-b border-achomi-clay/20 bg-achomi-sand/80 backdrop-blur sticky top-0 z-10">
          <div className="mx-auto max-w-6xl px-4 py-3 flex items-center justify-between gap-6">
            <Link href="/" className="flex items-center gap-2 text-xl font-bold tracking-wide text-achomi-ink">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/achomi-logo.png" alt="Achomi" className="h-8 w-8 rounded" />
              ACHOMI
            </Link>
            <nav className="flex flex-wrap items-center gap-4 text-sm">
              {NAV.map((n) => (
                <Link key={n.href} href={n.href} className="hover:text-achomi-clay transition-colors">
                  {t(lang, n.key)}
                </Link>
              ))}
              <LangToggle lang={lang} />
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-8">{children}</main>
        <footer className="border-t border-achomi-clay/20 mt-16 py-6 text-center text-xs text-achomi-ink/60">
          {t(lang, "footer.rights")} · {t(lang, "footer.tagline")}
        </footer>
      </body>
    </html>
  );
}
