import { cookies } from "next/headers";
import { isLang, Lang } from "./i18n";

export async function getLang(): Promise<Lang> {
  const store = await cookies();
  const v = store.get("lang")?.value;
  return isLang(v) ? v : "en";
}
