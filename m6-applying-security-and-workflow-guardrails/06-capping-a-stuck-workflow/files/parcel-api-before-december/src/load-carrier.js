import fs from "node:fs";

export function loadCarrier(name) {
  return JSON.parse(fs.readFileSync(new URL(`../data/${name}.json`, import.meta.url), "utf8"));
}
