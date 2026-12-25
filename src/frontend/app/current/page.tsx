"use client";

import { books } from "@/demo_data/books";

export default function Current() {
    const currentBook = books.find(
        (book) => book.progress > 0 && book.progress < 100
    );

    if (!currentBook) {
        return (
            <div className="mx-auto flex max-w-7xl flex-col gap-10">
                <section className="rounded-3xl bg-[#183D32] px-8 py-12 text-white sm:px-12">
                    <p className="text-sm font-medium uppercase tracking-[0.2em] text-[#C5D8B9]">
                        Your reading space
                    </p>
                    <h1 className="mt-4 font-instrument text-5xl sm:text-6xl">
                        A little more
                        <br />
                        reading, a little more growth.
                    </h1>
                    <p className="mt-4 max-w-lg text-sm leading-7 text-white/70">
                        Your next chapter is waiting. Pick a book from your
                        library and begin your journey.
                    </p>
                </section>
            </div>
        );
    }

    return (
        <div className="mx-auto flex max-w-7xl flex-col gap-10">
            {/* Hero */}
            <section className="relative overflow-hidden rounded-3xl bg-[#183D32] px-8 py-10 text-white sm:px-12 sm:py-14">
                <div className="relative z-10 max-w-2xl space-y-4">
                    <p className="text-sm font-medium uppercase tracking-[0.2em] text-[#C5D8B9]">
                        Your reading space
                    </p>

                    <h1 className="font-instrument text-5xl leading-tight sm:text-6xl">
                        One book,
                        <br />
                        one chapter at a time.
                    </h1>

                    <p className="max-w-lg text-sm leading-7 text-white/70 sm:text-base">
                        Take a moment for yourself. Continue exploring the
                        ideas and perspectives in your current read.
                    </p>
                </div>

                <div className="pointer-events-none absolute -bottom-24 -right-12 h-72 w-72 rounded-full border border-white/10 sm:h-96 sm:w-96" />
                <div className="pointer-events-none absolute -bottom-16 -right-4 h-56 w-56 rounded-full border border-white/10 sm:h-80 sm:w-80" />
            </section>

            {/* Current book */}
            <section className="space-y-6">
                <div>
                    <p className="text-sm font-medium uppercase tracking-[0.15em] text-muted-foreground">
                        Picking up where you left off
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold tracking-tight">
                        Currently reading
                    </h2>
                </div>

                <div className="overflow-hidden rounded-3xl border bg-card">
                    <div className="grid grid-cols-1 md:grid-cols-[280px_1fr]">
                        {/* Book cover placeholder */}
                        <div className="flex items-center justify-center bg-[#E8E6DC] p-10">
                            <div className="flex aspect-[2/3] w-full max-w-[190px] flex-col justify-between rounded-lg bg-[#183D32] p-6 text-white shadow-xl">
                                <p className="text-xs uppercase tracking-[0.2em] text-[#C5D8B9]">
                                    Your current read
                                </p>
                                <p className="font-instrument text-3xl leading-tight">
                                    {currentBook.book_name}
                                </p>
                                <div className="h-px bg-white/30" />
                            </div>
                        </div>

                        {/* Book details */}
                        <div className="flex flex-col justify-center gap-8 p-7 sm:p-10">
                            <div>
                                <p className="text-sm text-muted-foreground">
                                    CURRENTLY READING
                                </p>
                                <h3 className="mt-3 text-3xl font-semibold tracking-tight">
                                    {currentBook.book_name}
                                </h3>
                                <p className="mt-2 text-sm text-muted-foreground">
                                    Your reading journey is in progress.
                                </p>
                            </div>

                            <div className="space-y-3">
                                <div className="flex items-center justify-between">
                                    <span className="text-sm font-medium">
                                        Reading progress
                                    </span>
                                    <span className="text-sm font-semibold">
                                        {currentBook.progress}%
                                    </span>
                                </div>

                                <div className="h-2.5 overflow-hidden rounded-full bg-muted">
                                    <div
                                        className="h-full rounded-full bg-[#183D32] transition-all"
                                        style={{
                                            width: `${currentBook.progress}%`,
                                        }}
                                    />
                                </div>

                                <p className="text-sm text-muted-foreground">
                                    {currentBook.pages_done} pages completed
                                </p>
                            </div>

                            <div className="flex flex-col gap-3 sm:flex-row">
                                <button className="rounded-xl bg-[#183D32] px-6 py-3 text-sm font-medium text-white transition hover:bg-[#245442]">
                                    Continue reading
                                </button>
                                <button className="rounded-xl border px-6 py-3 text-sm font-medium transition hover:bg-muted">
                                    View book details
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    );
}