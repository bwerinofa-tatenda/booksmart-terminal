import { lazy, Suspense } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router';
import { App } from './App';
import { SectionRoute } from './SectionRoute';

// Dev-only kitchen sink (§3.3): the guard is statically replaced at build time,
// so the route AND the chunk are excluded from the production bundle.
const KitchenSink = import.meta.env.DEV
  ? lazy(() =>
      import('../components/KitchenSink').then((m) => ({ default: m.KitchenSink })),
    )
  : null;

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<App />}>
        <Route path="/:product/:section" element={<SectionRoute />} />
        {KitchenSink !== null && (
          <Route
            path="/dev/kitchen-sink"
            element={
              <Suspense fallback={null}>
                <KitchenSink />
              </Suspense>
            }
          />
        )}
        <Route path="*" element={<Navigate to="/gc/chart" replace />} />
      </Route>
    </Routes>
  );
}

export function AppRouter() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
