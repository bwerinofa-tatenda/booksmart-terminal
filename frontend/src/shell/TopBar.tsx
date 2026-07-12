/** Top bar — P0 renders the brand only; product switcher, hedging strip,
 *  clocks, status dot and settings land in P3. */
export function TopBar() {
  return (
    <div className="topbar">
      <div className="tb-seg brand">
        <div className="bx" />
        BOOKSMART <em>TERMINAL</em>
      </div>
    </div>
  );
}
