// End-to-end check: test accounts act through the public REST interfaces, the triggers write the event log.
// Run through run.mjs. All people and texts are invented; nothing leaves this computer.
import assert from "node:assert/strict";
import { writeFileSync } from "node:fs";
import { test } from "node:test";
import { TYPES, pseudonym } from "../src/event_log.mjs";

const P = process.env.GCLOUD_PROJECT, KEY = process.env.TELEMETRY_HMAC_KEY;
const DB = `http://${process.env.FIRESTORE_EMULATOR_HOST}/v1/projects/${P}/databases/(default)/documents`;
const AUTH = `http://${process.env.FIREBASE_AUTH_EMULATOR_HOST}/identitytoolkit.googleapis.com/v1/accounts`;
const STORE = `http://${process.env.FIREBASE_STORAGE_EMULATOR_HOST}/v0/b/${P}.appspot.com/o`;
const NAME = `projects/${P}/databases/(default)/documents/`;
const SECRET = "SECRET-TEXT-do-not-log";
const enc = (v) => Array.isArray(v) ? { arrayValue: { values: v.map(enc) } } : typeof v === "number" ? { integerValue: String(v) } : { stringValue: v };
const dec = (v) => v.stringValue ?? v.timestampValue ?? (v.integerValue === undefined ? undefined : Number(v.integerValue));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function call(url, token, method = "GET", body, headers = {}) {
  const r = await fetch(url, { method, body: body === undefined ? undefined : typeof body === "string" ? body : JSON.stringify(body),
    headers: { ...(token ? { Authorization: token } : {}), "Content-Type": "application/json", ...headers } });
  return { status: r.status, json: await r.json().catch(() => ({})) };
}
async function sign(kind, email, agent) {
  const r = await call(`${AUTH}:${kind}?key=demo`, "", "POST", { email, password: "invented-pw-1", returnSecureToken: true }, { "User-Agent": agent });
  assert.equal(r.status, 200, JSON.stringify(r.json));
  return { uid: r.json.localId, token: `Bearer ${r.json.idToken}` };
}
const commit = async (token, ...writes) => {
  const r = await call(`${DB}:commit`, token, "POST", { writes });
  assert.equal(r.status, 200, JSON.stringify(r.json));
  return r.json;
};
const put = (path, o) => ({ update: { name: NAME + path, fields: Object.fromEntries(Object.entries(o).map(([k, v]) => [k, enc(v)])) } });
const del = (path) => ({ delete: NAME + path });

async function readLog() {
  const out = [];
  let page = "";
  do {
    const r = await call(`${DB}/event_log?pageSize=300${page && `&pageToken=${page}`}`, "Bearer owner");
    for (const d of r.json.documents ?? []) out.push({ created: d.createTime, raw: JSON.stringify(d), ...Object.fromEntries(Object.entries(d.fields).map(([k, v]) => [k, dec(v)])) });
    page = r.json.nextPageToken;
  } while (page);
  return out;
}
async function waitFor(n, ms = 60000) {
  const end = Date.now() + ms;
  let log = await readLog();
  while (log.length < n && Date.now() < end) { await sleep(250); log = await readLog(); }
  await sleep(1500);                                     // time for events that should NOT be there
  return readLog();
}

const PH = "DemoPhone/1.0", NEW = "OtherPhone/2.0";
const ana = await sign("signUp", "ana@example.test", PH), ben = await sign("signUp", "ben@example.test", PH);
const zoe = await sign("signUp", "zoe@example.test", PH);
// The demo families are created by the "server" (admin token): not user behaviour, so nothing of it may be logged.
await commit("Bearer owner", put(`users/${ana.uid}`, { families: ["fam-one"] }), put(`users/${ben.uid}`, { families: ["fam-one"] }),
  put(`users/${zoe.uid}`, { families: ["fam-two"] }), put("families/fam-one", { name: SECRET }), put("families/fam-two", { name: SECRET }),
  put(`families/fam-one/members/${ben.uid}`, { role: "member" }));

const a = ana.token, by = ana.uid, F = { by, family: "fam-one", text: SECRET };
const STEPS = [                                          // [expected type, target class, write]
  ["post_create", "family_content", put("posts/p1", F)], ["post_edit", "family_content", put("posts/p1", { ...F, text: SECRET + 2 })],
  ["story_create", "family_content", put("stories/s1", F)], ["story_delete", "family_content", del("stories/s1")],
  ["comment_create", "family_content", put("comments/c1", F)], ["comment_delete", "family_content", del("comments/c1")],
  ["reaction_set", "family_content", put("reactions/r1", F)], ["post_delete", "family_content", del("posts/p1")],
  ["dm_room_create", "family_member", put("rooms/o1", { by, to: ben.uid })], ["dm_send", "family_member", put("messages/m1", { by, to: ben.uid, text: SECRET })],
  ["dm_delete", "family_member", del("messages/m1")], ["active_ping", "self", put("heartbeats/h1", { by, v: 1 })],
  ["game_score_write", "self", put("scores/g1", { by, value: 10 })], ["game_room_create", "family_content", put("game_rooms/q1", { ...F, players: ["x"] })],
  ["game_room_join", "family_content", put("game_rooms/q1", { ...F, players: ["x", "y"] })],
  ["family_join_request", "other_family", put("join_requests/j1", { by, family: "fam-two" })], ["family_invite_send", "stranger", put("invites/i1", { by, to: zoe.uid })],
  ["family_settings_change", "family_content", put("families/fam-one", { by, name: SECRET + 3 })],
  ["family_role_change", "family_member", put(`families/fam-one/members/${ben.uid}`, { by, role: "admin" })],
  ["family_member_remove", "family_member", put(`families/fam-one/members/${ben.uid}`, { by, status: "removed" })],
  ["block_user", "family_member", put("blocks/b1", { by, to: ben.uid })], ["report_create", "system", put("reports/x1", { by, text: SECRET })],
];
for (const [, , w] of STEPS) await commit(a, w);
const file = `${STORE}/${encodeURIComponent(`uploads/${ana.uid}/holiday-photo.jpg`)}`, storeToken = a.replace("Bearer", "Firebase");
assert.equal((await call(`${STORE}?name=${encodeURIComponent(`uploads/${ana.uid}/holiday-photo.jpg`)}`, storeToken, "POST", "pixels", { "Content-Type": "image/jpeg" })).status, 200);
await call(file, storeToken, "DELETE");
await sign("signInWithPassword", "ana@example.test", PH);
await sign("signInWithPassword", "ana@example.test", NEW);

// 3 sign-ups (session + new device each), 2 sign-ins, the steps, 2 storage events. The emulator gives every sign-in the same user
// agent, so the second phone is not seen as new: `device_new` on an existing account can be tested in the cloud only.
const EXPECTED = 3 * 2 + 2 + STEPS.length + 2;
const log = await waitFor(EXPECTED);
const A = pseudonym(KEY, "user", ana.uid);

test("every action becomes exactly one record with the right type, target class and actor", () => {
  for (const [type, target] of [...STEPS, ["upload_finalize", "self"], ["upload_delete", "self"]]) {
    const hit = log.filter((r) => r.type === type);
    assert.deepEqual(hit.map((r) => [r.target, r.u]), [[target, A]], type);
  }
  assert.equal(log.filter((r) => r.type === "session_start" && r.u === A).length, 3);
  assert.equal(log.filter((r) => r.type === "device_new" && r.u === A).length, 1);
  assert.equal(log.length, EXPECTED);
});

test("26 of the 31 event types are observed; the rest is known", () => {
  const missing = [...TYPES].filter((t) => !log.some((r) => r.type === t));
  assert.deepEqual(missing.sort(), ["family_view", "profile_view", "search_query", "signin_region_change", "wall_view"]);
});

test("no text, name, address, path or raw id reaches the log", () => {
  const dump = log.map((r) => r.raw).join("\n");
  for (const bad of ["SECRET", "example.test", "holiday", "fam-one", "fam-two", "Phone", ana.uid, ben.uid, zoe.uid]) assert.ok(!dump.includes(bad), bad);
  for (const r of log) assert.equal(Math.round((Date.parse(r.expireAt) - Date.parse(r.t)) / 864e5), 30);
});

test("a signed-in client can neither read nor write the event log", async () => {
  assert.equal((await call(`${DB}/event_log`, a)).status, 403);
  assert.equal((await call(`${DB}:commit`, a, "POST", { writes: [put("event_log/fake", { u: "x" })] })).status, 403);
  assert.equal((await call(`${DB}:commit`, a, "POST", { writes: [del(`event_log/${JSON.parse(log[0].raw).name.split("/").pop()}`)] })).status, 403);
});

test("a client cannot act in the name of somebody else", async () => {
  const r = await call(`${DB}:commit`, a, "POST", { writes: [put("comments/blame", { ...F, by: ben.uid })] });
  assert.equal(r.status, 403);
  assert.equal((await readLog()).length, EXPECTED);
});

test("a burst like S3 (150 comments) is recorded completely and once; export for the Python pipeline", async () => {
  const n = 150, before = (await readLog()).length, sent = Date.now();
  await Promise.all(Array.from({ length: n }, (_, i) => commit(ben.token, put(`comments/burst${i}`, { ...F, by: ben.uid }))));
  const took = Date.now() - sent, now = await waitFor(before + n);
  const burst = now.filter((r) => r.type === "comment_create" && r.u === pseudonym(KEY, "user", ben.uid));
  assert.equal(burst.length, n);
  assert.equal(new Set(burst.map((r) => r.tgt)).size, n);
  const lag = burst.map((r) => Date.parse(r.created) - Date.parse(r.t)).sort((x, y) => x - y);
  const result = { date: new Date().toISOString(), where: "Firebase emulator on a laptop, not the cloud", records: now.length, types_observed: new Set(now.map((r) => r.type)).size,
    types_in_schema: TYPES.size, burst_writes: n, burst_recorded: burst.length, burst_seconds: took / 1000, delay_ms: { median: lag[n / 2], p95: lag[Math.floor(n * 0.95)], max: lag[n - 1] } };
  writeFileSync(new URL("../../results/telemetry_emulator/run.json", import.meta.url), JSON.stringify(result, null, 1) + "\n");
  const cols = ["t", "u", "d", "f", "type", "target", "tgt", "n", "region"];
  writeFileSync(new URL("../../results/telemetry_emulator/events.csv", import.meta.url),
    [cols.join(","), ...now.sort((x, y) => (x.t < y.t ? -1 : 1)).map((r) => cols.map((c) => r[c]).join(","))].join("\n") + "\n");
  console.log(JSON.stringify(result));
});
