import { Outlet } from 'react-router';
import { Rail } from '../shell/Rail';
import { TopBar } from '../shell/TopBar';
import { AuthGate } from '../shell/AuthGate';
import { PeekDock } from '../shell/PeekDock';
import { ProductProvider } from '../products/ProductProvider';
import { useProduct } from '../products/productContext';
import { peerOf } from '../products/registry';
import { usePeekStore } from '../store/peek';
import { useSignalFeed } from '../features/intel/useSignalFeed';
import { DataSourceProvider, Providers } from './providers';
import '../shell/shell.css';

/** Shell layout: top bar spanning, rail left, routed page in main, peek docked.
 *  AuthGate gates the shell (P2); DataSourceProvider supplies the live/mock feed;
 *  ProductProvider resolves the active product + drives route→topic subscribes. */
export function App() {
  return (
    <Providers>
      <AuthGate>
        <DataSourceProvider>
          <ProductProvider>
            <Shell />
          </ProductProvider>
        </DataSourceProvider>
      </AuthGate>
    </Providers>
  );
}

function Shell() {
  const { active, facts } = useProduct();
  const peekTop = usePeekStore((s) => s.show && s.position === 'top');
  // Right-pad the section strips only when the TOP peek is actually visible
  // (a product with a peer, D5).
  const peekTopVisible = peekTop && peerOf(active) !== null;

  // Populate the shared signal store at the PERSISTENT shell level (render-neutral
  // per its docstring) so the chart's P4b pins go live regardless of the active
  // section — not only while Intel is mounted. Product-scoped (re-subscribes +
  // re-loads on switch) and self-cleaning via its own effects. The active product's
  // root symbol (HELLO facts) scopes signals to this product on the shared DB (Fix 6).
  useSignalFeed(active, facts[active]?.root_symbol ?? null);

  return (
    <>
      <div className={`shell${peekTopVisible ? ' peek-top' : ''}`}>
        <TopBar />
        <Rail />
        <div className="main">
          <Outlet />
        </div>
      </div>
      <PeekDock />
    </>
  );
}
