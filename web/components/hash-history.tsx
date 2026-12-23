"use client";

import { useEffect } from "react";

/**
 * A click on a plain "#..." link makes the browser add a history entry that carries no state, and
 * Next's router does nothing on Back to such an entry (`handlePopState` in app-router.js): the
 * address changed and the page stayed. The new entry is still the same page, so it gets the state
 * of the entry the click started from. The link itself is left to the browser, which moves the
 * focus and sets `:target`.
 */
export function HashHistory() {
  useEffect(() => {
    function onClick(event: MouseEvent) {
      if (!(event.target instanceof Element) || !event.target.closest('a[href^="#"]')) return;
      const state: unknown = window.history.state;
      // The browser follows the link as soon as this event has been handled, before the timer runs.
      setTimeout(() => {
        if (state && window.history.state === null) window.history.replaceState(state, "");
      });
    }
    document.addEventListener("click", onClick, true);
    return () => document.removeEventListener("click", onClick, true);
  }, []);
  return null;
}
