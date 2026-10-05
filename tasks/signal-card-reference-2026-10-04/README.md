# Signal card design reference

The terminal stops showing signals with the removal planned in
`tasks/terminal-signal-removal-plan-2026-10-04.md`. The operator likes the design of the signal
cards and asked for it to be kept somewhere (ruling of 2026-10-04, recorded in
`tasks/operator-rulings.md`). This folder is that copy: a picture of every card state, and the
address of the source that drew them. Nothing in this folder is built, tested, or served.

## Where the source is

The pictures were taken on 2026-10-05 at commit `15ce7af2c2d1103047ac1a415108d493c5a14f1c`, the
commit on `main` that the removal branch starts from. The source stays on `main` until the
removal merges, so that commit is a safe address for all of it.

| Part | Path at that commit |
|---|---|
| The board, its columns, and the card | `frontend/src/features/intel/SignalBoard.tsx` |
| The Decision section | `frontend/src/features/intel/DecisionPanel.tsx` and `decision.ts` beside it |
| The Placement section | `frontend/src/features/intel/PlacementSection.tsx` and `placementPath.ts` beside it |
| The blocked attempts table | `frontend/src/features/intel/GatedAttempts.tsx` |
| The card's data shape and its parser | `frontend/src/features/intel/signalCard.ts` |
| The styles | `frontend/src/features/intel/intel.css` |
| The store the board reads | `frontend/src/store/signals.ts` |

Read one file with `git show 15ce7af2:<path>`. List the folder with
`git ls-tree --name-only 15ce7af2 frontend/src/features/intel/`; the tests beside each file show
how to put a card into each state.

A second copy of the same components, made for Tower, is at
`fd70f529:frontend/apps/tower/src/case/`.

## The chart's marks, which have no picture here

The chart drew the same signals as two marks, and each opened a small card on hover. This folder
holds no picture of them. The source is at the same commit:

| Part | Path at that commit |
|---|---|
| The signal arrow: up for a buy, down for a sell, at the signal's price, and dimmed once invalidated | `frontend/src/features/chart/overlays/pins.ts`, `drawSignalPins` |
| The bias capsule: a fixed capsule in the band under the bars, filled from the bottom to the conviction, with a side chevron | `frontend/src/features/chart/overlays/pins.ts`, `drawBiasPins` |
| What the two hover cards say | `frontend/src/features/chart/markerCardContent.ts`, the `signal` and `bias` cases |
| The hover card, with its note line and its conviction meter with a gate tick | `frontend/src/features/chart/MarkerInfoCard.tsx` |
| The meter's styles | `frontend/src/features/chart/chart.css`, the `.mk-meter` rules |
| How a stored card became a mark | `frontend/src/features/chart/useOverlayData.ts`, `deriveSignalPins` |

## The pictures

Each picture comes in a dark and a light theme, named `<name>-dark.png` and `<name>-light.png`.

| Card state | Picture | What to look at |
|---|---|---|
| A collapsed card | `board-with-bias` | Most cards on the board: the direction chip, confidence, archetype tag, entry, stop, and targets, the decision source, and the closed Decision and reasoning rows. |
| A card with the Decision section open | `card-decision` | The verdict and tier, the net score, the gate chips, one bar per component, and the scale with its floor, medium, and high marks. |
| A card with the Placement section | `card-decision`, `board-with-bias` | `card-decision` shows a pending entry. The HIT column of `board-with-bias` shows a finished placement with its path, MFE, MAE, and T1 capture. |
| A card in each status column | `board-with-bias` | The four columns: BIAS, ACTIVE and WAITING, HIT, INVALIDATED. |
| A bias row | `bias-column` | The direction chip, the conviction bar, the BIAS tag, and the level. The BIAS switch that shows the column is at the right of the range bar in `board-with-bias`. |
| The blocked attempts table with one row open | `gated-attempts` | The row head with its time, direction, reason, and net score, and the same Decision panel at full width under the first row. |
| The whole Intel page | `p9-intel`, `p13-intel`, `p15-intel` | The summary strip, the board, the blocked attempts module, and the briefs reader together, as the page stood. |

## How the pictures were made

Every number in every picture is mock data from the frontend's mock feed (`VITE_USE_MOCK=true`),
not market data.

- `p9-intel`, `p13-intel` and `p15-intel` are the pictures that `npm run headless:p9`,
  `npm run headless:p13` and `npm run headless:p15` write, run in `frontend/` at the commit above.
  The removal plan deletes the second and third of those scripts and trims the first.
- The other four pictures come from `extra-pictures.mjs` in this folder, at a viewport 1920 pixels
  wide. It opens the Decision section of the first card that has one, opens the blocked attempts
  module and its first row, and turns on the BIAS switch.
- The mock feed carries no bias row. The script puts two into the store the board reads, through
  the app's own parser, with values made up for the picture.
- The mock feed added cards while the script ran, so `card-decision` can include the card above
  the one it was aimed at.
