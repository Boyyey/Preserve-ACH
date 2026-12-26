"use client";

import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import type { Lang } from "@/lib/i18n";

function readCookieLang(): Lang {
  if (typeof document === "undefined") return "en";
  const m = document.cookie.match(/(?:^|;\s*)lang=(en|fa)/);
  return m?.[1] === "fa" ? "fa" : "en";
}

/** Client-side language hook: reads the `lang` cookie and re-reads on
 *  navigation/focus so client pages stay in sync with the toggle. */
export function useLang(): Lang {
  const [lang, setLang] = useState<Lang>("en");
  const pathname = usePathname();
  useEffect(() => {
    setLang(readCookieLang());
  }, [pathname]);
  return lang;
}
