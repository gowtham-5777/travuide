"use client";

import { useState } from 'react';
import Link from 'next/link';
import { useAuth } from '../context/AuthContext';

export default function NavBar() {
  const { isAuthenticated, user, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);

  const navLinks = (
    <>
      <Link href="/chat" className="hover:underline" onClick={() => setMenuOpen(false)}>
        Chat
      </Link>
      <Link href="/itineraries" className="hover:underline" onClick={() => setMenuOpen(false)}>
        Itineraries
      </Link>
    </>
  );

  const authSection = isAuthenticated ? (
    <>
      <span className="text-sm truncate max-w-[140px] sm:max-w-[200px]">{user?.email}</span>
      <button onClick={logout} className="text-sm hover:underline whitespace-nowrap">
        Log out
      </button>
    </>
  ) : (
    <>
      <Link href="/login" className="hover:underline" onClick={() => setMenuOpen(false)}>
        Log in
      </Link>
      <Link href="/signup" className="hover:underline" onClick={() => setMenuOpen(false)}>
        Sign up
      </Link>
    </>
  );

  return (
    <nav className="fixed top-0 left-0 right-0 bg-gradient-to-r from-violet-700 to-purple-500 text-white py-3 px-4 sm:px-6 flex items-center justify-between z-30 h-14">
      <div className="flex items-center gap-4 sm:gap-6">
        <Link href="/" className="font-bold text-xl sm:text-2xl whitespace-nowrap">
          Travuide
        </Link>
        <div className="hidden md:flex items-center gap-6">{navLinks}</div>
      </div>

      <div className="hidden md:flex items-center gap-4">{authSection}</div>

      <button
        type="button"
        className="md:hidden p-2 rounded-lg hover:bg-white/10"
        onClick={() => setMenuOpen((o) => !o)}
        aria-label="Toggle menu"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          {menuOpen ? (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          ) : (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
          )}
        </svg>
      </button>

      {menuOpen && (
        <div className="absolute top-14 left-0 right-0 bg-violet-800 shadow-lg md:hidden flex flex-col gap-3 p-4">
          {navLinks}
          <hr className="border-violet-600" />
          <div className="flex flex-col gap-2">{authSection}</div>
        </div>
      )}
    </nav>
  );
}
