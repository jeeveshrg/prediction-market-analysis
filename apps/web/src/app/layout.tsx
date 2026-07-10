import type { Metadata } from "next";
import type { ReactNode } from "react";
import { TopBar } from "@/components/TopBar";
import { Footer } from "@/components/Footer";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "ForecastLab / ExchangeLens",
    template: "%s · ForecastLab / ExchangeLens",
  },
  description:
    "A research interface for studying how prediction markets price uncertainty: calibration, reliability, volatility, and cross-exchange structure. Not a trading product.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-paper font-sans text-ink">
        <TopBar />
        <main className="mx-auto max-w-6xl px-6 py-12">{children}</main>
        <Footer />
      </body>
    </html>
  );
}
