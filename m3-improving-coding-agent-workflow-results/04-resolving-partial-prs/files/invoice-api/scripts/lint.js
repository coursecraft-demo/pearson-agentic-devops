import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const DOUBLE_QUOTE = '\u0022';
const issues = [];

function walk(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) return walk(full);
    return entry.name.endsWith('.js') ? [full] : [];
  });
}

for (const file of ['src', 'tests'].flatMap(walk)) {
  readFileSync(file, 'utf8').split(/\r?\n/).forEach((line, index) => {
    const column = line.indexOf(DOUBLE_QUOTE);
    if (column !== -1 && !line.trimStart().startsWith('//')) {
      issues.push(`${file}:${index + 1}:${column + 1}: Use single quotes instead of double quotes.`);
    }
  });
}

if (issues.length > 0) {
  for (const issue of issues) console.error(issue);
  process.exit(1);
}
console.log('Style check passed.');
