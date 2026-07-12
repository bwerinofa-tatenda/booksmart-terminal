import { Outlet } from 'react-router';
import { Rail } from '../shell/Rail';
import { TopBar } from '../shell/TopBar';
import { AuthGate } from '../shell/AuthGate';
import { DataSourceProvider, Providers } from './providers';
import '../shell/shell.css';

/** Shell layout: top bar spanning, rail left, routed page in main.
 *  AuthGate gates the shell (P2); DataSourceProvider supplies the live/mock feed. */
export function App() {
  return (
    <Providers>
      <AuthGate>
        <DataSourceProvider>
          <div className="shell">
            <TopBar />
            <Rail />
            <div className="main">
              <Outlet />
            </div>
          </div>
        </DataSourceProvider>
      </AuthGate>
    </Providers>
  );
}
