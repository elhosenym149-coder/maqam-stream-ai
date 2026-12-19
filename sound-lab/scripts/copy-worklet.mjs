import { copyFile, mkdir } from "node:fs/promises";
import { resolve } from "node:path";
const source = resolve("node_modules/spessasynth_lib/dist/spessasynth_processor.min.js");
const destination = resolve("public/spessasynth_processor.min.js");
await mkdir("public", { recursive: true });
await copyFile(source, destination);
console.log("Copied SpessaSynth AudioWorklet processor.");