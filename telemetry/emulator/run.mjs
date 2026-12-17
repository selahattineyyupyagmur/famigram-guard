// node telemetry/emulator/run.mjs   (needs Java and the Firebase CLI; `npm install` once in telemetry/emulator/functions)
import { spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { copyFileSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
const key = randomBytes(32).toString("hex");             // a new key for every run; never stored in the repository
copyFileSync(`${here}../src/event_log.mjs`, `${here}functions/event_log.mjs`);
mkdirSync(`${here}../../results/telemetry_emulator`, { recursive: true });
writeFileSync(`${here}functions/.env.local`, `TELEMETRY_HMAC_KEY=${key}\n`);
const r = spawnSync("firebase", ["emulators:exec", "--project", "demo-fg-telemetry", "\"node --test e2e.test.mjs\""],
  { cwd: here, shell: true, stdio: "inherit", env: { ...process.env, TELEMETRY_HMAC_KEY: key } });
rmSync(`${here}functions/.env.local`);
if (process.platform === "win32") {                      // the CLI can leave its Firestore process behind on Windows
  spawnSync("powershell", ["-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"Name='java.exe'\" | " +
    "Where-Object { $_.CommandLine -match 'demo-fg-telemetry' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"]);
}
process.exit(r.status ?? 1);
