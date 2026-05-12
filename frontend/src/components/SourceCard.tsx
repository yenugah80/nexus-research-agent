"use client";

interface Source {
  title: string;
  url: string;
  relevance?: string;
}

export function SourceCard({ source }: { source: Source }) {
  const domain = (() => {
    try {
      return new URL(source.url).hostname.replace("www.", "");
    } catch {
      return source.url;
    }
  })();

  return (
    <a
      href={source.url}
      target="_blank"
      rel="noopener noreferrer"
      className="block rounded-lg border border-[var(--border)] bg-[var(--surface)] p-3 hover:border-violet-500/50 transition-colors group"
    >
      <p className="text-sm font-medium text-[var(--text)] group-hover:text-violet-300 line-clamp-2 transition-colors">
        {source.title || domain}
      </p>
      <p className="text-xs text-[var(--muted)] mt-1 font-mono">{domain}</p>
      {source.relevance && (
        <p className="text-xs text-[var(--muted)] mt-1 italic line-clamp-1">{source.relevance}</p>
      )}
    </a>
  );
}
