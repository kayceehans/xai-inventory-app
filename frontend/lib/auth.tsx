"use client";

import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import { useRouter } from "next/navigation";
import { api } from "./api";

interface AuthContextValue {
  isAuthenticated: boolean;
  displayName: string | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [displayName, setDisplayName] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const token = window.localStorage.getItem("xai_token");
    const storedName = window.localStorage.getItem("xai_display_name");
    if (token) {
      setIsAuthenticated(true);
      setDisplayName(storedName);
    }
    setLoading(false);
  }, []);

  async function login(username: string, password: string) {
    const res = await api.login(username, password);
    window.localStorage.setItem("xai_token", res.access_token);
    window.localStorage.setItem("xai_display_name", res.display_name);
    setDisplayName(res.display_name);
    setIsAuthenticated(true);
  }

  function logout() {
    window.localStorage.removeItem("xai_token");
    window.localStorage.removeItem("xai_display_name");
    setIsAuthenticated(false);
    setDisplayName(null);
    router.push("/login");
  }

  return (
    <AuthContext.Provider value={{ isAuthenticated, displayName, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
