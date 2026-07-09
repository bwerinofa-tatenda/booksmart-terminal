import { useEffect, useRef, useState } from "react";

// useLatestSelection — auto-select the newest item unless the user has pinned
// an older one.
//
//   - `ids` is the newest-first list of selectable ids. `ids[0]` is "newest".
//   - While unpinned, the selection tracks the newest id as the list grows
//     (a freshly arrived live item becomes selected automatically).
//   - Calling `select(id)` for any NON-newest id pins it; selecting the newest
//     id (or re-selecting) clears the pin so tracking resumes.
//   - The pin RESETS when the hosting section unmounts (i.e. when the user
//     switches away and back) — sections mount/unmount on nav, so a remount
//     re-initializes hook state and the returning user lands on the newest
//     item, never a stale pinned one.
//
// NOTE: the hook deliberately relies on React's mount/unmount lifecycle for the
// "reset pin on section-switch" behaviour. The Labs render only when their
// section is active (App.tsx's plain switch), so leaving a section unmounts the
// Lab and discards this hook's state by construction.

export interface LatestSelection {
  /** The currently-selected id, or null when the list is empty. */
  selectedId: string | null;
  /** Whether the user has pinned a non-newest item. */
  isPinned: boolean;
  /** Select an id (pins it unless it is the newest). */
  select: (id: string) => void;
}

export function useLatestSelection(ids: readonly string[]): LatestSelection {
  // The user's explicit pin, or null when tracking the newest item.
  const [pinnedId, setPinnedId] = useState<string | null>(null);

  const newestId = ids.length > 0 ? ids[0] : null;

  // If a pinned id falls out of the list (e.g. it was never persisted), drop
  // the pin so we don't get stuck on a non-existent selection.
  const pinExists = pinnedId !== null && ids.includes(pinnedId);
  const effectivePinned = pinExists ? pinnedId : null;

  // Reset the pin when the section unmounts (switch away → unmount). On the
  // next mount the hook starts fresh with `pinnedId = null`, so this empty
  // cleanup is sufficient — but we keep an explicit ref-guard so a stale pin is
  // never carried across a remount even if React reuses anything.
  const mounted = useRef(false);
  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      setPinnedId(null);
    };
  }, []);

  const select = (id: string) => {
    if (id === newestId) {
      setPinnedId(null); // re-selecting newest resumes auto-tracking
    } else {
      setPinnedId(id);
    }
  };

  return {
    selectedId: effectivePinned ?? newestId,
    isPinned: effectivePinned !== null,
    select,
  };
}
