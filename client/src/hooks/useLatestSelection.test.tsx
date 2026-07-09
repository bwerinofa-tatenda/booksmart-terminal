import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { act, useEffect } from "react";
import { createRoot, type Root } from "react-dom/client";
import { useLatestSelection } from "./useLatestSelection";

// A thin harness component: it renders the hook's current selection + pin state
// into the DOM and exposes the latest `select` callback via an effect (not a
// render-time side effect, which the lint rules forbid).
let lastSelect: ((id: string) => void) | null = null;

function Harness({ ids }: { ids: string[] }) {
  const { selectedId, isPinned, select } = useLatestSelection(ids);
  useEffect(() => {
    lastSelect = select;
  });
  return (
    <div>
      <span data-testid="selected">{selectedId ?? "none"}</span>
      <span data-testid="pinned">{String(isPinned)}</span>
    </div>
  );
}

let container: HTMLDivElement;
let root: Root;

beforeEach(() => {
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
  lastSelect = null;
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
});

function render(ids: string[]) {
  act(() => {
    root.render(<Harness ids={ids} />);
  });
}

function selectedText() {
  return container.querySelector('[data-testid="selected"]')?.textContent;
}
function pinnedText() {
  return container.querySelector('[data-testid="pinned"]')?.textContent;
}

describe("useLatestSelection", () => {
  it("auto-selects the newest (first) item", () => {
    render(["c", "b", "a"]);
    expect(selectedText()).toBe("c");
    expect(pinnedText()).toBe("false");
  });

  it("tracks the newest item as the list grows while unpinned", () => {
    render(["b", "a"]);
    expect(selectedText()).toBe("b");
    render(["c", "b", "a"]); // newer "c" arrives at the front
    expect(selectedText()).toBe("c");
  });

  it("pins a non-newest selection and stops tracking", () => {
    render(["b", "a"]);
    act(() => lastSelect!("a"));
    expect(selectedText()).toBe("a");
    expect(pinnedText()).toBe("true");
    // A newer item arrives — the pin holds.
    render(["c", "b", "a"]);
    expect(selectedText()).toBe("a");
    expect(pinnedText()).toBe("true");
  });

  it("re-selecting the newest clears the pin", () => {
    render(["b", "a"]);
    act(() => lastSelect!("a"));
    expect(pinnedText()).toBe("true");
    act(() => lastSelect!("b")); // newest
    expect(pinnedText()).toBe("false");
    expect(selectedText()).toBe("b");
  });

  it("RESETS the pin on section-switch (unmount → remount)", () => {
    // Mount, pin an older item.
    render(["b", "a"]);
    act(() => lastSelect!("a"));
    expect(selectedText()).toBe("a");
    expect(pinnedText()).toBe("true");

    // Switch away: unmount the section.
    act(() => root.unmount());

    // Switch back: a fresh mount of the same section.
    container.remove();
    container = document.createElement("div");
    document.body.appendChild(container);
    root = createRoot(container);
    render(["c", "b", "a"]);

    // The returning user lands on the newest item, NOT the stale pin.
    expect(selectedText()).toBe("c");
    expect(pinnedText()).toBe("false");
  });
});
