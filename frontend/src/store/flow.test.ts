import { beforeEach, describe, expect, it } from 'vitest';
import { useFlowStore } from './flow';

function reset() {
  useFlowStore.setState({ priorSessionCvd: {}, lastSession: {}, latestFullCvd: {} });
}

describe('flow store — prior-session CVD capture', () => {
  beforeEach(reset);

  it('stays undefined until one rollover is observed', () => {
    const s = useFlowStore.getState();
    s.noteFullCvd('gc', 100);
    s.noteSession('gc', 'ASIA'); // first session seen — not a rollover
    expect(useFlowStore.getState().priorSessionCvd.gc).toBeUndefined();
  });

  it('captures the latest full_session_cvd at the session boundary crossing', () => {
    const s = useFlowStore.getState();
    s.noteFullCvd('gc', 100);
    s.noteSession('gc', 'ASIA');
    s.noteFullCvd('gc', 250); // running total of the ASIA session
    s.noteSession('gc', 'LONDON'); // rollover → capture 250
    expect(useFlowStore.getState().priorSessionCvd.gc).toBe(250);
  });

  it('does not recapture when the session name is unchanged', () => {
    const s = useFlowStore.getState();
    s.noteFullCvd('gc', 100);
    s.noteSession('gc', 'ASIA');
    s.noteFullCvd('gc', 250);
    s.noteSession('gc', 'LONDON'); // → 250
    s.noteFullCvd('gc', 999);
    s.noteSession('gc', 'LONDON'); // same session, no capture
    expect(useFlowStore.getState().priorSessionCvd.gc).toBe(250);
  });

  it('keys prior-session capture per product', () => {
    const s = useFlowStore.getState();
    s.noteFullCvd('gc', 10);
    s.noteSession('gc', 'ASIA');
    s.noteFullCvd('nq', 20);
    s.noteSession('nq', 'ASIA');
    s.noteFullCvd('gc', 30);
    s.noteSession('gc', 'LONDON'); // gc rollover → 30
    expect(useFlowStore.getState().priorSessionCvd.gc).toBe(30);
    expect(useFlowStore.getState().priorSessionCvd.nq).toBeUndefined();
  });
});
