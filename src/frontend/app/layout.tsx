import type { Metadata } from "next";
import {
  Geist,
  Geist_Mono,
  Instrument_Serif,
} from "next/font/google";
import "./globals.css";
import Link from "next/link";
import Image from "next/image";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const instrumentSerif = Instrument_Serif({
  variable: "--font-instrument-serif",
  subsets: ["latin"],
  weight: ["400"],
});

export const metadata: Metadata = {
  title: "Readro",
  description: "Your personal reading companion.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} ${instrumentSerif.variable} h-full antialiased`}
    >
      <body className="min-h-screen font-instrument bg-white text-black antialiased dark:bg-black dark:text-white">

        <div className="flex min-h-screen bg-white dark:bg-black">

          {/* Sidebar */}
          <aside className="sticky top-0 flex h-screen w-64 shrink-0 flex-col border-r bg-gray-50 p-5 text-gray-900 dark:bg-gray-950 dark:text-white">

            {/* Brand */}
            <Link href="/home" className="mb-10 flex items-center gap-3 px-2">
              <Image
                src="/logo.png"
                width={42}
                height={42}
                alt="Readro"
                priority
                className="rounded-xl object-contain"
              />
              <span className="text-2xl font-bold tracking-tight">
                Readro
              </span>
            </Link>

            {/* Navigation */}
            <nav className="flex flex-col gap-2">

              <Link
                href="/home"
                className="rounded-lg px-4 py-3 text-base font-medium transition-colors hover:bg-gray-200 dark:hover:bg-gray-800"
              >
                Home
              </Link>

              <Link
                href="/my_library"
                className="rounded-lg px-4 py-3 text-base font-medium transition-colors hover:bg-gray-200 dark:hover:bg-gray-800"
              >
                My Library
              </Link>

              <Link
                href="/current"
                className="rounded-lg px-4 py-3 text-base font-medium transition-colors hover:bg-gray-200 dark:hover:bg-gray-800"
              >
                Currently Reading
              </Link>

              <Link
                href="/glossary"
                className="rounded-lg px-4 py-3 text-base font-medium transition-colors hover:bg-gray-200 dark:hover:bg-gray-800"
              >
                Glossary
              </Link>

            </nav>

            {/* Footer */}
            <div className="mt-auto border-t pt-5">
              <p className="px-2 text-sm text-gray-500">
                Readro — Read. Understand. Remember.
              </p>
            </div>

          </aside>

          {/* Main Content */}
          <main className="min-w-0 flex-1 p-6 lg:p-10">
            {children}
          </main>

        </div>
      </body>
    </html>
  );
}