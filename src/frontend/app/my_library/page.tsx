
"use client";

import { useMemo, useState } from "react";
import { Card } from "@/component/card";
import { books } from "@/demo_data/books";

const filters = ["All Books", "Currently Reading", "Completed", "Not Started"];

export default function MyLibrary() {
    const [activeFilter, setActiveFilter] = useState("All Books");
    const [search, setSearch] = useState("");

    const filteredBooks = useMemo(() => {
        return books.filter((book) => {
            const matchesSearch = book.book_name
                .toLowerCase()
                .includes(search.toLowerCase());

            const matchesFilter =
                activeFilter === "All Books" ||
                (activeFilter === "Currently Reading" &&
                    book.progress > 0 &&
                    book.progress < 100) ||
                (activeFilter === "Completed" && book.progress === 100) ||
                (activeFilter === "Not Started" && book.progress === 0);

            return matchesSearch && matchesFilter;
        });
    }, [activeFilter, search]);

    const currentlyReading = books.filter(
        (book) => book.progress > 0 && book.progress < 100
    ).length;

    const completed = books.filter((book) => book.progress === 100).length;

    return (
        <div className="mx-auto flex max-w-7xl flex-col gap-10">
            <section className="relative overflow-hidden rounded-3xl bg-[#183D32] px-8 py-10 text-white sm:px-12 sm:py-14">
                <div className="relative z-10 max-w-2xl space-y-4">
                    <p className="text-sm font-medium uppercase tracking-[0.2em] text-[#C5D8B9]">
                        Your personal collection
                    </p>

                    <h1 className="font-instrument text-5xl leading-tight sm:text-6xl">
                        A library of ideas,
                        <br />
                        waiting to be explored.
                    </h1>

                    <p className="max-w-lg text-sm leading-7 text-white/70 sm:text-base">
                        Every book holds a new perspective. Keep your reading
                        journey organized and pick up where you left off.
                    </p>
                </div>

                <div className="pointer-events-none absolute -bottom-24 -right-12 h-72 w-72 rounded-full border border-white/10 sm:h-96 sm:w-96" />
                <div className="pointer-events-none absolute -bottom-16 -right-4 h-56 w-56 rounded-full border border-white/10 sm:h-80 sm:w-80" />
            </section>

            <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                <div className="rounded-2xl border bg-card p-6">
                    <p className="text-sm text-muted-foreground">Total Books</p>
                    <p className="mt-3 text-3xl font-semibold">{books.length}</p>
                    <p className="mt-1 text-sm text-muted-foreground">
                        Books in your collection
                    </p>
                </div>

                <div className="rounded-2xl border bg-card p-6">
                    <p className="text-sm text-muted-foreground">
                        Currently Reading
                    </p>
                    <p className="mt-3 text-3xl font-semibold">
                        {currentlyReading}
                    </p>
                    <p className="mt-1 text-sm text-muted-foreground">
                        Books in progress
                    </p>
                </div>

                <div className="rounded-2xl border bg-card p-6">
                    <p className="text-sm text-muted-foreground">Completed</p>
                    <p className="mt-3 text-3xl font-semibold">{completed}</p>
                    <p className="mt-1 text-sm text-muted-foreground">
                        Books finished
                    </p>
                </div>
            </section>

            <section className="space-y-6">
                <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
                    <div>
                        <h2 className="text-2xl font-semibold tracking-tight">
                            Your collection
                        </h2>
                        <p className="mt-1 text-sm text-muted-foreground">
                            Explore and manage your books.
                        </p>
                    </div>

                    <div className="w-full sm:max-w-xs">
                        <input
                            type="search"
                            value={search}
                            onChange={(event) => setSearch(event.target.value)}
                            placeholder="Search your books..."
                            className="h-11 w-full rounded-xl border bg-background px-4 text-sm outline-none transition focus:border-primary"
                        />
                    </div>
                </div>

                <div className="flex gap-2 overflow-x-auto pb-2">
                    {filters.map((filter) => (
                        <button
                            key={filter}
                            onClick={() => setActiveFilter(filter)}
                            className={`shrink-0 rounded-full px-4 py-2 text-sm font-medium transition ${
                                activeFilter === filter
                                    ? "bg-[#183D32] text-white"
                                    : "bg-muted text-muted-foreground hover:bg-muted/70"
                            }`}
                        >
                            {filter}
                        </button>
                    ))}
                </div>

                {filteredBooks.length > 0 ? (
                    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
                        {filteredBooks.map((book) => (
                            <Card
                                key={book.id}
                                id={String(book.id)}
                                name={book.book_name}
                                progress={book.progress}
                                pages_done={book.pages_done}
                            />
                        ))}
                    </div>
                ) : (
                    <div className="rounded-2xl border border-dashed px-6 py-16 text-center">
                        <h3 className="text-lg font-semibold">
                            No books found
                        </h3>
                        <p className="mt-2 text-sm text-muted-foreground">
                            Try another search or choose a different filter.
                        </p>
                    </div>
                )}
            </section>
        </div>
    );
}
