"use client";

import { usePathname } from "next/navigation";
import type { Lang } from "@/lib/i18n";

export default function LangToggle({ lang }: { lang: Lang }) {
  const pathname = usePathname();
  const next: Lang = lang === "fa" ? "en" : "fa";

  function switchLang() {
    document.cookie = `lang=${next}; path=/; max-age=31536000; samesite=lax`;
    // Full reload so both server- and client-rendered pages pick up the
    // new language and the correct dir="rtl"/"ltr".
    window.location.href = pathname || "/";
  }

  return (
    <button
      onClick={switchLang}
      className="rounded-md border border-achomi-clay/30 px-2.5 py-1 text-xs font-semibold text-achomi-ink/70 hover:bg-achomi-clay/10 transition-colors"
      aria-label="Switch language / تغییر زبان"
    >
      {lang === "fa" ? "English" : "فارسی"}
    </button>
  );
}
