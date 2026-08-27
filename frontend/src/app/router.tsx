import { lazy, Suspense } from 'react';
import { BrowserRouter, Navigate, Route, Routes, useParams } from 'react-router';
import { App } from './App';
import { SectionRoute } from './SectionRoute';
import { DetailRoute } from './DetailRoute';
import { SettingsPage } from '../shell/SettingsPage';
import { isRoutableProduct } from '../products/registry';

// Dev-only kitchen sink (§3.3): the guard is statically replaced at build time,
// so the route AND the chunk are excluded from the production bundle.
const KitchenSink = import.meta.env.DEV
  ? lazy(() =>
      import('../components/KitchenSink').then((m) => ({ default: m.KitchenSink })),
    )
  : null;

// Dev-only golden-frame harness (§5 P4a golden gate) — excluded from prod.
const GoldenChartPage = import.meta.env.DEV
  ? lazy(() =>
      import('../features/chart/GoldenChartPage').then((m) => ({ default: m.GoldenChartPage })),
    )
  : null;

// Dev-only heatmap mount (D19, Phase 3 step 3.5). A route and not a section, so
// that F12 stays open on which surface finally hosts it — excluded from prod.
const HeatmapDevPage = import.meta.env.DEV
  ? lazy(() =>
      import('../features/heatmap/HeatmapDevPage').then((m) => ({ default: m.HeatmapDevPage })),
    )
  : null;

// Dev-only tape virtualization perf harness (§5 P6 perf gate) — excluded from prod.
const TapePerfPage = import.meta.env.DEV
  ? lazy(() =>
      import('../features/orderflow/TapePerfPage').then((m) => ({ default: m.TapePerfPage })),
    )
  : null;

/** `/{product}/settings` (D18) — validates the product, else redirects. */
function SettingsRoute() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/settings" replace />;
  return <SettingsPage />;
}

export function AppRoutes() {
  return (
    <Routes>
      {GoldenChartPage !== null && (
        <Route
          path="/dev/golden"
          element={
            <Suspense fallback={null}>
              <GoldenChartPage />
            </Suspense>
          }
        />
      )}
      {TapePerfPage !== null && (
        <Route
          path="/dev/tape-perf"
          element={
            <Suspense fallback={null}>
              <TapePerfPage />
            </Suspense>
          }
        />
      )}
      <Route element={<App />}>
        <Route path="/:product/settings" element={<SettingsRoute />} />
        <Route path="/:product/:section" element={<SectionRoute />} />
        <Route path="/:product/:section/:detail" element={<DetailRoute />} />
        {HeatmapDevPage !== null && (
          <Route
            path="/dev/heatmap"
            element={
              <Suspense fallback={null}>
                <HeatmapDevPage />
              </Suspense>
            }
          />
        )}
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
