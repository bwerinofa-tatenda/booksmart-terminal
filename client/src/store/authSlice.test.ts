import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { create } from "zustand";
import { createAuthSlice, type AuthSlice } from "./authSlice";

const TOKEN_KEY = "booksmart:session-token";

function newStore() {
  return create<AuthSlice>()((set, get, store) => ({
    ...createAuthSlice(set, get, store),
  }));
}

beforeEach(() => {
  sessionStorage.clear();
  localStorage.clear();
});

afterEach(() => {
  sessionStorage.clear();
  localStorage.clear();
});

describe("authSlice", () => {
  it("starts anon with no token when nothing persisted", () => {
    const s = newStore().getState();
    expect(s.authStatus).toBe("anon");
    expect(s.sessionToken).toBeNull();
  });

  it("loginSuccess stores the token in sessionStorage (NOT localStorage)", () => {
    const store = newStore();
    store.getState().loginSuccess("tok-abc");
    expect(store.getState().sessionToken).toBe("tok-abc");
    expect(store.getState().authStatus).toBe("authed");
    expect(sessionStorage.getItem(TOKEN_KEY)).toBe("tok-abc");
    // Must never land in localStorage.
    expect(localStorage.getItem(TOKEN_KEY)).toBeNull();
  });

  it("never persists the passphrase anywhere", () => {
    const store = newStore();
    store.getState().startAuthing();
    store.getState().loginSuccess("tok-xyz");
    const dumpHas = (storage: Storage, needle: string) => {
      for (let i = 0; i < storage.length; i++) {
        const k = storage.key(i)!;
        if ((storage.getItem(k) ?? "").includes(needle) || k.includes(needle)) {
          return true;
        }
      }
      return false;
    };
    expect(dumpHas(sessionStorage, "passphrase")).toBe(false);
    expect(dumpHas(localStorage, "passphrase")).toBe(false);
  });

  it("startAuthing flips to authing, loginFailed returns to anon", () => {
    const store = newStore();
    store.getState().startAuthing();
    expect(store.getState().authStatus).toBe("authing");
    store.getState().loginFailed();
    expect(store.getState().authStatus).toBe("anon");
  });

  it("logout clears the token and returns to anon (handles expiry)", () => {
    const store = newStore();
    store.getState().loginSuccess("tok-1");
    store.getState().logout();
    expect(store.getState().sessionToken).toBeNull();
    expect(store.getState().authStatus).toBe("anon");
    expect(sessionStorage.getItem(TOKEN_KEY)).toBeNull();
  });

  it("restores a persisted token from sessionStorage as authed", () => {
    sessionStorage.setItem(TOKEN_KEY, "tok-restored");
    const s = newStore().getState();
    expect(s.sessionToken).toBe("tok-restored");
    expect(s.authStatus).toBe("authed");
  });
});
