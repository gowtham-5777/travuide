"use client";

import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { apiFetch } from "../lib/api";

export interface User {
  id: string;
  email: string;
}

export interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<string | undefined>;
  verify: (token: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const STORAGE_KEY = "travuide_auth";

function readStorage() {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as { token: string; user: User };
  } catch {
    return null;
  }
}

function writeStorage(value: { token: string; user: User } | null) {
  if (typeof window === "undefined") return;
  if (!value) {
    localStorage.removeItem(STORAGE_KEY);
  } else {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(value));
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const stored = readStorage();
    if (stored) {
      setToken(stored.token);
      setUser(stored.user);
    }
  }, []);

  const setAuth = (token: string | null, user: User | null) => {
    setToken(token);
    setUser(user);
    writeStorage(token && user ? { token, user } : null);
  };

  const login = async (email: string, password: string) => {
    const data = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    const tokenValue = data?.access_token;
    const userInfo = data?.user as User | undefined;
    if (!tokenValue || !userInfo) {
      throw new Error("Login failed");
    }
    setAuth(tokenValue, userInfo);
  };

  const signup = async (email: string, password: string) => {
    const data = await apiFetch("/auth/signup", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    const tokenValue = data?.access_token;
    const userInfo = data?.user as User | undefined;
    const verificationToken = data?.verification_token as string | undefined;
    if (!tokenValue || !userInfo) {
      throw new Error("Signup failed");
    }
    setAuth(tokenValue, userInfo);
    return verificationToken;
  };

  const verify = async (token: string) => {
    const data = await apiFetch(`/auth/verify?token=${encodeURIComponent(token)}`, {
      method: "POST",
    });
    const tokenValue = data?.access_token;
    const userInfo = data?.user as User | undefined;
    if (!tokenValue || !userInfo) {
      throw new Error("Verification failed");
    }
    setAuth(tokenValue, userInfo);
  };

  const logout = () => {
    setAuth(null, null);
  };

  const value = useMemo(
    () => ({
      user,
      token,
      login,
      signup,
      verify,
      logout,
      isAuthenticated: Boolean(token),
    }),
    [user, token]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
