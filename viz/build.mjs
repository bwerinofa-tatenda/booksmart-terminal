/* Build the single-file Atlas page.
 *
 *   node viz/build.mjs
 *
 * Reads viz/src/{shell.html,atlas.css,model.json,city.js,app.js} and writes
 * viz/booksmart-atlas.html. Node built-ins only. It fails loudly rather than
 * write a page that would load blank: a missing placeholder, a model that does
 * not parse, or model text that would close the script element early.
 */
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "src");
const read = name => readFileSync(join(SRC, name), "utf8");

function fail(msg){
  console.error("build failed: " + msg);
  process.exit(1);
}

let shell = read("shell.html");
const css = read("atlas.css");
const modelText = read("model.json");
const city = read("city.js");
const app = read("app.js");

try { JSON.parse(modelText); }
catch (e) { fail("model.json does not parse: " + e.message); }
if (/<\/script/i.test(modelText)) fail("model.json contains </script");
for (const [name, text] of [["city.js", city], ["app.js", app]])
  if (/<\/script/i.test(text)) fail(name + " contains </script");

const parts = {
  "<!--@CSS-->": "<style>\n" + css + "\n</style>",
  "<!--@MODEL-->": '<script type="application/json" id="model">\n' + modelText.trim() + "\n</script>",
  "<!--@CITY-->": "<script>\n" + city + "\n</script>",
  "<!--@APP-->": "<script>\n" + app + "\n</script>",
};
for (const [token, html] of Object.entries(parts)){
  const at = shell.split(token).length - 1;
  if (at !== 1) fail("placeholder " + token + " must appear exactly once in shell.html, found " + at);
  shell = shell.replace(token, () => html);
}

const out = join(HERE, "booksmart-atlas.html");
writeFileSync(out, shell);
console.log("wrote " + out + " (" + Buffer.byteLength(shell) + " bytes)");
