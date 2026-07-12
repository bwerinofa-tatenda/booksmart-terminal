// knip wrapper: oxc-parser's experimental raw-transfer fast path virtual-allocates
// ~6.4 GB (BLOCK_SIZE + BLOCK_ALIGN) per parser; on this 16 GB machine that fails
// intermittently under memory pressure ("RangeError: Array buffer allocation failed").
// Disabling it makes knip use the standard parse path — deterministic, same findings.
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

process.env.KNIP_DISABLE_RAW_TRANSFER = '1';

// knip's exports map doesn't expose ./bin — resolve it from the package root.
const require = createRequire(import.meta.url);
const knipMain = require.resolve('knip'); // <pkg>/dist/index.js
const knipBin = path.join(path.dirname(knipMain), '..', 'bin', 'knip.js');
await import(pathToFileURL(knipBin).href);
