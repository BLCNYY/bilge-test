import {readFile, readdir, writeFile} from "node:fs/promises";
import {dirname, join} from "node:path";
import {fileURLToPath} from "node:url";
import {build} from "esbuild";

const root = dirname(fileURLToPath(import.meta.url));
const fromRoot = (...parts) => join(root, ...parts);
const katexDist = fromRoot("node_modules", "katex", "dist");

const result = await build({
  entryPoints: [fromRoot("renderer.js")],
  bundle: true,
  format: "iife",
  globalName: "reviewRenderer",
  target: "es2022",
  minify: true,
  legalComments: "none",
  write: false,
});
const bundle = result.outputFiles[0].text;
if (/<\/script/i.test(bundle)) throw new Error("Unsafe inline JavaScript delimiter.");
await writeFile(fromRoot("renderer.bundle.js"), bundle);

let css = await readFile(join(katexDist, "katex.min.css"), "utf8");
for (const entry of css.matchAll(/src:url\((fonts\/[^)]+\.woff2)\)[^}]+/g)) {
  const [original, filename] = entry;
  const font = await readFile(join(katexDist, filename));
  css = css.replace(original, 'src:url(data:font/woff2;base64,' + font.toString("base64") + ') format("woff2")');
}
if (/url\((?!data:)|@import|<\/style/i.test(css)) throw new Error("Unexpected KaTeX CSS resource.");
await writeFile(fromRoot("katex.inline.css"), css.trimEnd() + "\n");

const lock = JSON.parse(await readFile(fromRoot("package-lock.json"), "utf8"));
const notices = [await readFile(fromRoot("OFL-KaTeX.txt"), "utf8")];
for (const [location, entry] of Object.entries(lock.packages)) {
  if (!location || entry.dev) continue;
  const dir = fromRoot(location);
  const files = (await readdir(dir)).filter(file => /^licen[cs]e/i.test(file) && file !== "LICENSE-MPL");
  for (const file of files.sort()) {
    const name = location.split("node_modules/").at(-1);
    notices.push(name + " " + entry.version + "\n\n" + await readFile(join(dir, file), "utf8"));
  }
}
const noticeText = notices.map(notice => notice.trimEnd()).join("\n\n") + "\n";
if (/<\/script/i.test(noticeText)) throw new Error("Unsafe inline notice delimiter.");
await writeFile(fromRoot("THIRD_PARTY_NOTICES.txt"), noticeText);
