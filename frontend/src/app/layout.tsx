import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Travuide — AI Travel Planner",
  description: "AI-powered travel planning for India",
};

import NavBar from "../components/NavBar";
import { AuthProvider } from "../context/AuthContext";

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased font-sans`}
      >
        <AuthProvider>
          <div className="min-h-dvh flex flex-col pt-14">
            <NavBar />
            <main className="flex-1 flex flex-col min-h-0">{children}</main>
          </div>
        </AuthProvider>
      </body>
    </html>
  );
}
