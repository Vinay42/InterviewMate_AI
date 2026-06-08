"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { authApi, storage, userApi } from "@/services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const bootstrap = async () => {
      if (!storage.accessToken) {
        setLoading(false);
        return;
      }
      try {
        const profile = await userApi.profile();
        setUser(profile);
      } catch {
        storage.clear();
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    bootstrap();
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: Boolean(user),
      async login(email, password) {
        const data = await authApi.login({ email, password });
        storage.setTokens(data.accessToken, data.refreshToken);
        setUser(data.user);
        return data;
      },
      async register(name, email, password) {
        const data = await authApi.register({ name, email, password });
        storage.setTokens(data.accessToken, data.refreshToken);
        setUser(data.user);
        return data;
      },
      async logout() {
        try {
          if (storage.refreshToken) {
            await authApi.logout({ refreshToken: storage.refreshToken });
          }
        } finally {
          storage.clear();
          setUser(null);
        }
      },
      async refreshProfile() {
        const profile = await userApi.profile();
        setUser(profile);
        return profile;
      },
    }),
    [loading, user]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
