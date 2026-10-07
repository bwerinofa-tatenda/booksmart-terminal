import { Outlet } from 'react-router';
import { Rail } from '../shell/Rail';
import { TopBar } from '../shell/TopBar';
import { AuthGate } from '../shell/AuthGate';
import { PeekDock } from '../shell/PeekDock';
import { useNotifier } from '../features/notify/useNotifier';
import { ProductProvider } from '../products/ProductProvider';
import { useProduct } from '../products/productContext';
import { peerOf } from '../products/registry';
import { usePeekStore } from '../store/peek';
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
  useNotifier();
  const { active } = useProduct();
  const peekTop = usePeekStore((s) => s.show && s.position === 'top');
  // Right-pad the section strips only when the TOP peek is actually visible
  // (a product with a peer, D5).
  const peekTopVisible = peekTop && peerOf(active) !== null;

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
