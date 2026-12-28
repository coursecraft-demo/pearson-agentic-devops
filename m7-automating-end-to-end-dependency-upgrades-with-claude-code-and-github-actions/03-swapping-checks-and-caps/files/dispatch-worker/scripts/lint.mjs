import fs from "node:fs";
import path from "node:path";

const dirs = ["src", "test"];
let checked = 0;
for (const dir of dirs) {
  for (const entry of fs.readdirSync(dir)) {
    const content = fs.readFileSync(path.join(dir, entry), "utf8");
    if (content.includes("\t")) {
      console.error(`Tab character found in ${dir}/${entry}`);
      process.exit(1);
    }
    checked += 1;
  }
}
console.log(`lint passed (${checked} files checked)`);
