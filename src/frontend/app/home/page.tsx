
import Link from "next/link";
import { Card } from "@/component/card";
import { books } from "@/demo_data/books";

const last3Books = [...books].slice(-3).reverse();

const currentBook = books.find((book) => book.progress > 0 && book.progress < 100);

const totalPages = books.reduce((total, book) => total + book.pages_done, 0);

const currentlyReading = books.filter(
  (book) => book.progress > 0 && book.progress < 100
).length;

export default function Home() {
  return (
    <div className="mx-auto flex w-full max-w-7xl flex-col gap-12 py-4">

      <section className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
        <div className="space-y-3">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-emerald-700 dark:text-emerald-400">
            Your Reading Space
          </p>
          <h1 className="font-instrument text-5xl tracking-tight sm:text-6xl">
            Welcome to Readro.
          </h1>
          <p className="max-w-xl text-base leading-relaxed text-muted-foreground">
            Every book opens a new perspective. Continue exploring,
            understanding and collecting the ideas that matter.
          </p>
        </div>

        <Link
          href="/my_library"
          className="inline-flex w-fit items-center gap-2 rounded-full bg-emerald-900 px-6 py-3 text-sm font-medium text-white transition-all hover:bg-emerald-800 dark:bg-emerald-500 dark:text-black dark:hover:bg-emerald-400"
        >
          Explore Library
          <span aria-hidden="true">↗</span>
        </Link>
      </section>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border bg-card p-6">
          <p className="text-sm text-muted-foreground">Total Books</p>
          <div className="mt-4 flex items-end justify-between">
            <h2 className="text-4xl font-semibold tracking-tight">
              {books.length.toString().padStart(2, "0")}
            </h2>
            <span className="text-2xl text-emerald-700 dark:text-emerald-400">▤</span>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Books in your collection
          </p>
        </div>

        <div className="rounded-2xl border bg-card p-6">
          <p className="text-sm text-muted-foreground">In Progress</p>
          <div className="mt-4 flex items-end justify-between">
            <h2 className="text-4xl font-semibold tracking-tight">
              {currentlyReading.toString().padStart(2, "0")}
            </h2>
            <span className="text-2xl text-emerald-700 dark:text-emerald-400">◷</span>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Books waiting to be completed
          </p>
        </div>

        <div className="rounded-2xl border bg-card p-6">
          <p className="text-sm text-muted-foreground">Pages Explored</p>
          <div className="mt-4 flex items-end justify-between">
            <h2 className="text-4xl font-semibold tracking-tight">
              {totalPages.toLocaleString()}
            </h2>
            <span className="text-2xl text-emerald-700 dark:text-emerald-400">⌁</span>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Pages completed across your books
          </p>
        </div>
      </section>

      {currentBook && (
        <section className="space-y-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-700 dark:text-emerald-400">
                Pick up where you left off
              </p>
              <h2 className="mt-2 font-instrument text-3xl">
                Continue Reading
              </h2>
            </div>
            <Link
              href="/current"
              className="text-sm font-medium text-muted-foreground transition-colors hover:text-foreground"
            >
              View all ↗
            </Link>
          </div>

          <div className="group relative overflow-hidden rounded-3xl border bg-[#F2F0E9] p-6 text-[#25291F] dark:bg-[#20251F] dark:text-[#F4F1E9] sm:p-10">
            <div className="pointer-events-none absolute -right-20 -top-24 h-80 w-80 rounded-full border border-current/10" />
            <div className="pointer-events-none absolute -right-8 -top-12 h-56 w-56 rounded-full border border-current/10" />

            <div className="relative flex flex-col gap-8 sm:flex-row sm:items-center">

              <div className="flex h-56 w-40 shrink-0 items-center justify-center self-center rounded-lg bg-[#D9D4C5] shadow-xl shadow-black/10 sm:h-64 sm:w-48 dark:bg-[#394536]">
                <div className="flex h-[88%] w-[86%] flex-col items-center justify-center border border-[#827E6D]/50 p-4 text-center dark:border-white/20">
                  <span className="text-[10px] uppercase tracking-[0.3em] opacity-60">
                    A journey within
                  </span>
                  <span className="mt-5 font-instrument text-4xl">
                    {currentBook.book_name}
                  </span>
                  <span className="mt-5 text-[9px] uppercase tracking-[0.2em] opacity-60">
                    Readro Edition
                  </span>
                </div>
              </div>

              <div className="flex flex-1 flex-col gap-6">
                <div className="space-y-3">
                  <span className="inline-flex rounded-full border border-current/20 px-3 py-1 text-[10px] font-semibold uppercase tracking-[0.18em]">
                    Currently Reading
                  </span>
                  <h3 className="font-instrument text-4xl leading-tight sm:text-5xl">
                    {currentBook.book_name}
                  </h3>
                  <p className="text-sm opacity-60">
                    Your next few pages are waiting.
                  </p>
                </div>

                <div className="space-y-3">
                  <div className="flex items-center justify-between text-sm">
                    <span className="opacity-70">Reading Progress</span>
                    <span className="font-semibold">
                      {currentBook.progress}%
                    </span>
                  </div>

                  <div className="h-1.5 overflow-hidden rounded-full bg-current/15">
                    <div
                      className="h-full rounded-full bg-emerald-700 transition-all dark:bg-emerald-400"
                      style={{ width: `${currentBook.progress}%` }}
                    />
                  </div>

                  <p className="text-xs opacity-60">
                    {currentBook.pages_done.toLocaleString()} pages completed
                  </p>
                </div>

                <Link
                  href="/current"
                  className="inline-flex w-fit items-center gap-3 rounded-full bg-[#25291F] px-7 py-3 text-sm font-medium text-white transition-transform hover:scale-[1.02] dark:bg-[#E7E8DB] dark:text-[#20251F]"
                >
                  Continue Reading
                  <span aria-hidden="true">→</span>
                </Link>
              </div>
            </div>
          </div>
        </section>
      )}

      <section className="space-y-5">
        <div className="flex items-end justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-700 dark:text-emerald-400">
              Your Collection
            </p>
            <h2 className="mt-2 font-instrument text-3xl">
              Recently Explored
            </h2>
          </div>

          <Link
            href="/my_library"
            className="text-sm font-medium text-muted-foreground transition-colors hover:text-foreground"
          >
            View Library ↗
          </Link>
        </div>

        {last3Books.length > 0 ? (
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {last3Books.map((book) => (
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
          <div className="rounded-2xl border border-dashed p-10 text-center">
            <p className="font-instrument text-2xl">Your library awaits.</p>
            <p className="mt-2 text-sm text-muted-foreground">
              Add your first book and begin your reading journey.
            </p>
          </div>
        )}
      </section>

      <section className="overflow-hidden rounded-2xl border bg-[#F2F0E9] p-8 text-[#25291F] dark:bg-[#20251F] dark:text-[#F4F1E9] sm:p-10">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] opacity-60">
          A thought worth keeping
        </p>
        <h2 className="mt-5 max-w-2xl font-instrument text-3xl leading-snug sm:text-4xl">
          "A reader lives a thousand lives before he dies. The man who never reads lives only one."
        </h2>
        <p className="mt-5 text-sm opacity-60">
          — George R. R. Martin
        </p>
      </section>

    </div>
  );
}