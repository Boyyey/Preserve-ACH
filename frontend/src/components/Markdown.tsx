export function inline(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g);
  return parts.map((p, i) => {
    if (p.startsWith("**") && p.endsWith("**")) return <strong key={i}>{p.slice(2, -2)}</strong>;
    if (p.startsWith("*") && p.endsWith("*")) return <em key={i}>{p.slice(1, -1)}</em>;
    return p;
  });
}

export default function Markdown({ content }: { content: string }) {
  return (
    <div className="text-sm">
      {content.split(/\n{2,}/).map((block, i) => {
        const lines = block.split("\n");
        if (lines[0].startsWith("# ")) {
          return <h3 key={i} className="text-xl font-bold mt-4 mb-2">{inline(lines[0].slice(2))}</h3>;
        }
        if (lines[0].startsWith("## ")) {
          return <h4 key={i} className="text-lg font-semibold mt-4 mb-1">{inline(lines[0].slice(3))}</h4>;
        }
        if (lines.every((l) => /^\s*[-*\d]+\.\s/.test(l))) {
          return (
            <ul key={i} className="list-disc pl-6 my-2 space-y-1">
              {lines.map((l, j) => <li key={j}>{inline(l.replace(/^\s*[-*\d]+\.\s*/, ""))}</li>)}
            </ul>
          );
        }
        return (
          <p key={i} className="my-2 leading-relaxed">
            {lines.map((l, j) => <span key={j}>{inline(l)}{j < lines.length - 1 && <br />}</span>)}
          </p>
        );
      })}
    </div>
  );
}
