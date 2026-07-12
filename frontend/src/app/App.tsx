import { Outlet } from 'react-router';
import { Rail } from '../shell/Rail';
import { TopBar } from '../shell/TopBar';
import { Providers } from './providers';
import '../shell/shell.css';

/** Shell layout: top bar spanning, rail left, routed page in main.
 *  (AuthGate wraps here in P2.) */
export function App() {
  return (
    <Providers>
      <div className="shell">
        <TopBar />
        <Rail />
        <div className="main">
          <Outlet />
        </div>
      </div>
    </Providers>
  );
}
