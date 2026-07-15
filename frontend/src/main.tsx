// Self-hosted fonts (D21): JetBrains Mono Variable + Inter 400/500/600.
import '@fontsource-variable/jetbrains-mono/index.css';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import './theme/tokens.css';
import './theme/base.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { AppRouter } from './app/router';
import { applyStoredTheme } from './theme/theme';
import { applyStoredUiScale } from './theme/uiScale';

// Apply the persisted theme + UI scale before first paint (no flash of defaults).
applyStoredTheme();
applyStoredUiScale();

const rootEl = document.getElementById('root');
if (!rootEl) throw new Error('#root element missing');

createRoot(rootEl).render(
  <StrictMode>
    <AppRouter />
  </StrictMode>,
);
