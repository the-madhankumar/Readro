"use client";

import { useMemo, useState } from "react";
import { words } from "../../demo_data/words";

type WordEntry = {
    id: string | number;
    word: string;
    meaning: string;
    pos?: string;
    example?: string;
};

export default function Glossary() {
    const [search, setSearch] = useState("");

    const normalizedQuery = search.trim().toLowerCase();

    const filteredWords = useMemo(() => {
        const list = words as WordEntry[];
        if (!normalizedQuery) return list;

        return list.filter(
            (item) =>
                item.word.toLowerCase().includes(normalizedQuery) ||
                item.meaning.toLowerCase().includes(normalizedQuery) ||
                item.pos?.toLowerCase().includes(normalizedQuery) ||
                item.example?.toLowerCase().includes(normalizedQuery)
        );
    }, [normalizedQuery]);

    return (
        <div className="mx-auto flex max-w-7xl flex-col gap-10">
            {/* Hero */}
            <section className="relative overflow-hidden rounded-3xl bg-[#183D32] px-8 py-10 text-white sm:px-12 sm:py-14">
                <div className="relative z-10 max-w-2xl space-y-4">
                    <p className="text-sm font-medium uppercase tracking-[0.2em] text-[#C5D8B9]">
                        Your personal dictionary
                    </p>

                    <h1 className="font-instrument text-5xl leading-tight sm:text-6xl">
                        Words worth
                        <br />
                        remembering.
                    </h1>

                    <p className="max-w-lg text-sm leading-7 text-white/70 sm:text-base">
                        Every new word opens a door to a new idea. Collect,
                        revisit, and build your vocabulary one word at a time.
                    </p>
                </div>

                <div className="pointer-events-none absolute -bottom-24 -right-12 h-72 w-72 rounded-full border border-white/10 sm:h-96 sm:w-96" />
                <div className="pointer-events-none absolute -bottom-16 -right-4 h-56 w-56 rounded-full border border-white/10 sm:h-80 sm:w-80" />
            </section>

            {/* Dictionary */}
            <section className="space-y-6">
                {/* Section heading and search */}
                <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
                    <div>
                        <p className="text-sm font-medium uppercase tracking-[0.15em] text-muted-foreground">
                            Knowledge collection
                        </p>
                        <h2 className="mt-2 text-3xl font-semibold tracking-tight">
                            The word book
                        </h2>
                        <p className="mt-2 text-sm text-muted-foreground">
                            A place for every new word you discover.
                        </p>
                    </div>

                    <div className="relative w-full sm:max-w-sm">
                        <input
                            type="search"
                            value={search}
                            onChange={(event) => setSearch(event.target.value)}
                            onKeyDown={(event) => {
                                if (event.key === "Escape") setSearch("");
                            }}
                            placeholder="Find a word, tag, or definition..."
                            aria-label="Find a word, tag, or definition"
                            className="h-12 w-full rounded-xl border border-border/80 bg-card pl-4 pr-10 text-sm shadow-2xs outline-none transition placeholder:text-muted-foreground/70 focus:border-[#183D32] focus:ring-2 focus:ring-[#183D32]/15"
                        />
                        {search && (
                            <button
                                type="button"
                                onClick={() => setSearch("")}
                                className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-[#183D32]/10 hover:text-[#183D32]"
                            >
                                Clear
                            </button>
                        )}
                    </div>
                </div>

                {/* Premium Ledger Table Container */}
                <div className="overflow-hidden rounded-2xl border border-border/80 bg-card shadow-[0_12px_36px_-18px_rgba(24,61,50,0.22)]">
                    {/* Table top bar */}
                    <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border/70 bg-gradient-to-r from-[#183D32]/[0.04] via-transparent to-transparent px-6 py-5 sm:px-8">
                        <div className="flex items-center gap-3">
                            <span className="h-2.5 w-2.5 rounded-full bg-[#183D32]" />
                            <div>
                                <h3 className="text-sm font-semibold tracking-tight text-foreground sm:text-base">
                                    Dictionary entries
                                </h3>
                                <p className="mt-0.5 text-xs text-muted-foreground">
                                    Curated terms, parts of speech, and definitions
                                </p>
                            </div>
                        </div>

                        <div className="inline-flex items-center gap-2 rounded-full border border-[#183D32]/15 bg-[#183D32]/[0.06] px-3.5 py-1.5 text-xs font-semibold text-[#183D32]">
                            <span className="tabular-nums">{filteredWords.length}</span>
                            <span className="font-normal text-[#183D32]/75">
                                {filteredWords.length === 1 ? "entry" : "entries"}
                            </span>
                        </div>
                    </div>

                    {/* Table */}
                    <div className="overflow-x-auto">
                        <table className="w-full min-w-[700px] border-collapse text-left">
                            <thead className="sticky top-0 z-10 bg-card/95 backdrop-blur-sm">
                                <tr className="border-b border-border/80">
                                    <th className="w-20 py-3.5 pl-8 pr-3 text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">
                                        No.
                                    </th>
                                    <th className="w-[30%] px-6 py-3.5 text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">
                                        Vocabulary
                                    </th>
                                    <th className="py-3.5 pl-6 pr-8 text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">
                                        Meaning & Definition
                                    </th>
                                </tr>
                            </thead>

                            <tbody className="divide-y divide-border/60">
                                {filteredWords.length > 0 ? (
                                    filteredWords.map((item, index) => (
                                        <tr
                                            key={item.id}
                                            className="group relative transition-colors duration-150 hover:bg-[#183D32]/[0.03]"
                                        >
                                            {/* Index + accent rail */}
                                            <td className="relative py-5 pl-8 pr-3 align-top">
                                                <span
                                                    aria-hidden="true"
                                                    className="absolute inset-y-0 left-0 w-[3px] origin-center scale-y-0 bg-[#183D32] transition-transform duration-200 group-hover:scale-y-100"
                                                />
                                                <span className="inline-flex h-7 min-w-7 items-center justify-center rounded-md border border-border/70 bg-muted/50 px-1.5 font-mono text-[11px] font-medium tabular-nums text-muted-foreground transition-colors group-hover:border-[#183D32]/25 group-hover:bg-[#183D32] group-hover:text-[#C5D8B9]">
                                                    {String(index + 1).padStart(2, "0")}
                                                </span>
                                            </td>

                                            {/* Term & metadata */}
                                            <td className="px-6 py-5 align-top">
                                                <div className="flex flex-col gap-1.5">
                                                    <span className="font-instrument text-2xl leading-none tracking-tight text-foreground transition-colors group-hover:text-[#183D32]">
                                                        {item.word}
                                                    </span>
                                                    <div className="flex items-center gap-2">
                                                        <span className="inline-flex items-center rounded-md bg-[#183D32]/[0.06] px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-[#183D32]/80">
                                                            {item.pos ?? "Entry"}
                                                        </span>
                                                    </div>
                                                </div>
                                            </td>

                                            {/* Definition & optional example */}
                                            <td className="py-5 pl-6 pr-8 align-top">
                                                <div className="max-w-2xl space-y-2">
                                                    <p className="text-sm leading-relaxed text-foreground/85">
                                                        {item.meaning}
                                                    </p>
                                                    {item.example && (
                                                        <p className="border-l-2 border-[#183D32]/20 pl-3 text-xs italic leading-relaxed text-muted-foreground">
                                                            “{item.example}”
                                                        </p>
                                                    )}
                                                </div>
                                            </td>
                                        </tr>
                                    ))
                                ) : (
                                    <tr>
                                        <td colSpan={3} className="px-6 py-20 text-center">
                                            <div className="mx-auto max-w-sm space-y-3">
                                                <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full bg-[#183D32]/10 text-sm font-semibold text-[#183D32]">
                                                    ?
                                                </div>
                                                <h3 className="text-base font-semibold text-foreground">
                                                    No matching words
                                                </h3>
                                                <p className="text-sm text-muted-foreground">
                                                    Nothing matched{" "}
                                                    <span className="font-medium text-foreground">
                                                        “{search.trim()}”
                                                    </span>
                                                    . Try another term or definition.
                                                </p>
                                                <button
                                                    type="button"
                                                    onClick={() => setSearch("")}
                                                    className="mt-2 inline-flex items-center justify-center rounded-xl bg-[#183D32] px-4 py-2 text-xs font-semibold text-white transition hover:bg-[#183D32]/90"
                                                >
                                                    Reset search
                                                </button>
                                            </div>
                                        </td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>

                    {/* Table footer */}
                    <div className="flex flex-col gap-2 border-t border-border/70 bg-muted/25 px-6 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-8">
                        <p className="text-xs text-muted-foreground">
                            Showing{" "}
                            <span className="font-semibold tabular-nums text-foreground">
                                {filteredWords.length}
                            </span>{" "}
                            of{" "}
                            <span className="font-semibold tabular-nums text-foreground">
                                {words.length}
                            </span>{" "}
                            words
                        </p>

                        <p className="text-xs text-muted-foreground">
                            Tip: Press <kbd className="rounded border bg-card px-1.5 py-0.5 font-mono text-[10px]">Esc</kbd> to clear search
                        </p>
                    </div>
                </div>
            </section>
        </div>
    );
}
