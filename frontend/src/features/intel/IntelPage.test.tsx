import { describe, expect, it } from 'vitest';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { IntelPage } from './IntelPage';

function renderIntel() {
  return renderShell(<IntelPage />, {
    ds: createFakeDataSource(),
    product: { active: 'gc', section: 'intel' },
  });
}

describe('IntelPage carries briefs and nothing signal-related', () => {
  it('renders the briefs reader and no signal module', () => {
    const { container } = renderIntel();
    expect(container.querySelector('#m-briefs')).not.toBeNull();
    expect(container.querySelector('#m-signals')).toBeNull();
    expect(container.querySelector('#m-gated')).toBeNull();
  });

  it('keeps the brief chip on the strip and drops the two signal chips', () => {
    const { container } = renderIntel();
    const keys = [...container.querySelectorAll('.chip .k')].map((e) => e.textContent);
    expect(keys).toContain('LATEST BRIEF');
    expect(keys).not.toContain('ACTIVE');
    expect(keys).not.toContain('LAST OUTCOME');
  });
});
