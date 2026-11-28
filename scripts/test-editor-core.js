#!/usr/bin/env node
/* Round-trip guard for scripts/editor-core.js.
 *
 *     node scripts/test-editor-core.js
 *
 * Parses the committed README, re-renders it from the model and diffs the two.
 * Exit code 1 means the editor would rewrite content nobody edited.
 */
"use strict";

const fs = require("fs");
const path = require("path");
const core = require("./editor-core.js");

const readme = path.join(__dirname, "..", "README.md");
const text = fs.readFileSync(readme, "utf8").replace(/\r\n/g, "\n");
const model = core.parse(text);
const rendered = core.applyModel(model, text);

if (rendered === text) {
  console.log(
    "round-trip OK · " + model.projects.length + " projects, " +
    model.contact.length + " contact links parsed and re-rendered identically"
  );
  process.exit(0);
}

const before = text.split("\n");
const after = rendered.split("\n");
const shown = [];
for (let i = 0; i < Math.max(before.length, after.length) && shown.length < 80; i++) {
  if (before[i] !== after[i]) {
    shown.push("line " + (i + 1) + "\n  - " + (before[i] ?? "") + "\n  + " + (after[i] ?? ""));
  }
}
console.error("round-trip DIFFERS — the editor would rewrite untouched content:");
console.error(shown.join("\n"));
process.exit(1);
