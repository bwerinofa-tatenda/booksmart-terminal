import type { MarkerCardContent, MarkerCardPos } from './MarkerInfoCard';

/**
 * Fill the card, or clear it. Called on hover, not per frame, so it rebuilds the
 * body rather than diffing it: `replaceChildren` is what makes a second hover
 * REPLACE the first instead of growing the card a row at a time.
 */
export function writeMarkerCard(
  host: HTMLDivElement | null,
  content: MarkerCardContent | null,
  pos: MarkerCardPos | null,
): void {
  if (host === null) return;
  if (content === null || pos === null) {
    host.hidden = true;
    host.replaceChildren();
    return;
  }
  const doc = host.ownerDocument;
  const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, text?: string) => {
    const node = doc.createElement(tag);
    node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  const body = el('div', 'body');
  body.append(el('div', 'lbl', content.label));
  for (const row of content.rows) {
    const line = el('div', 'row');
    for (const span of row) {
      const s = doc.createElement('span');
      s.textContent = span.text;
      if (span.tone !== undefined) s.dataset.tone = span.tone;
      line.append(s);
    }
    body.append(line);
  }
  if (content.time !== undefined) body.append(el('div', 't', content.time));

  host.dataset.tone = content.accent;
  host.style.left = `${pos.x}px`;
  host.style.top = `${pos.y}px`;
  host.replaceChildren(el('i', 'bar'), body);
  host.hidden = false;
}
