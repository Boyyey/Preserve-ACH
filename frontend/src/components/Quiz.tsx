"use client";

import { useState } from "react";
import { Exercise } from "@/lib/api";
import { useLang } from "@/lib/use-lang";

export default function Quiz({ exercises }: { exercises: Exercise[] }) {
  const lang = useLang();
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [checked, setChecked] = useState<Set<number>>(new Set());

  if (exercises.length === 0) return null;

  function check(id: number, given: string, expected: string) {
    setChecked((s) => new Set(s).add(id));
    setAnswers((a) => ({ ...a, [id]: given.trim().toLowerCase() === expected.trim().toLowerCase() ? "correct" : "incorrect" }));
  }

  return (
    <section className="mt-8 rounded-xl border border-achomi-ocean/30 bg-white/70 p-6">
      <h2 className="text-xl font-bold">{lang === "fa" ? "تمرین" : "Practice"}</h2>
      <div className="mt-4 space-y-6">
        {exercises.map((ex) => {
          const result = answers[ex.id];
          return (
            <div key={ex.id} className="rounded-lg border border-achomi-clay/15 p-4">
              <p className="font-medium">{ex.question}</p>
              {ex.kind === "multiple_choice" && ex.options ? (
                <div className="mt-3 flex flex-wrap gap-2">
                  {ex.options.map((opt) => (
                    <button
                      key={opt}
                      type="button"
                      disabled={!!result}
                      onClick={() => check(ex.id, opt, ex.answer)}
                      className={`rounded-md border px-3 py-1.5 text-sm ${
                        result && opt === ex.answer ? "border-green-500 bg-green-50 text-green-700"
                        : "border-achomi-clay/30 hover:border-achomi-clay"
                      }`}
                    >
                      {opt}
                      {result && opt === ex.answer && " ✓"}
                    </button>
                  ))}
                </div>
              ) : (
                <div className="mt-3 flex gap-2">
                  <input
                    disabled={!!result}
                    placeholder={lang === "fa" ? "پاسخ شما…" : "Your answer…"}
                    className="flex-1 rounded-lg border border-achomi-clay/30 bg-white px-3 py-1.5 text-sm"
                    onKeyDown={(e) => {
                      if (e.key === "Enter") {
                        const v = (e.target as HTMLInputElement).value;
                        check(ex.id, v, ex.answer);
                      }
                    }}
                    id={`ex-input-${ex.id}`}
                  />
                  <button
                    type="button"
                    disabled={!!result}
                    onClick={() => {
                      const el = document.getElementById(`ex-input-${ex.id}`) as HTMLInputElement;
                      check(ex.id, el?.value ?? "", ex.answer);
                    }}
                    className="rounded-lg bg-achomi-clay px-3 py-1.5 text-sm font-semibold text-white disabled:opacity-50"
                  >
                    {lang === "fa" ? "بررسی" : "Check"}
                  </button>
                </div>
              )}
              {result && (
                <p className={`mt-2 text-sm font-medium ${result === "correct" ? "text-green-700" : "text-red-600"}`}>
                  {result === "correct"
                    ? (lang === "fa" ? "آفرین!" : "Correct!")
                    : (lang === "fa" ? `نه دقیق — پاسخ: ${ex.answer}` : `Not quite — the answer is: ${ex.answer}`)}
                </p>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
