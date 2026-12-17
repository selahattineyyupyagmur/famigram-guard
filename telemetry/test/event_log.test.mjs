import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { TARGETS, TYPES, buildEvent, pseudonym, targetClass } from "../src/event_log.mjs";

const KEY = "test-key-only-for-unit-tests-0123456789";
const base = { type: "comment_create", target: "family_content", userId: "alice", familyId: "fam1", deviceId: "dev1",
  targetId: "post9", targetKind: "object", time: new Date("2026-12-17T10:00:00Z"), eventId: "e1" };

test("types and targets are exactly those of the frozen schema", () => {
  const md = readFileSync(new URL("../../schema/event_schema_v0.md", import.meta.url), "utf8");
  for (const x of [...TYPES, ...TARGETS]) assert.ok(md.includes(`\`${x}\``), x);
  assert.equal(TYPES.size, 31);
});

test("content and raw ids never reach the record", () => {
  const { id, record } = buildEvent(KEY, { ...base, text: "secret text", userName: "Alice A.", mediaUrl: "https://x/y.jpg" });
  const dump = JSON.stringify({ id, record });
  for (const bad of ["secret", "Alice", "alice", "fam1", "dev1", "post9", "https", "e1\""]) assert.ok(!dump.includes(bad), bad);
  assert.deepEqual(Object.keys(record).sort(), ["d", "expireAt", "f", "n", "region", "t", "target", "tgt", "type", "u"]);
});

test("pseudonyms are stable per key, differ per key and per kind", () => {
  assert.equal(pseudonym(KEY, "user", "a"), pseudonym(KEY, "user", "a"));
  assert.notEqual(pseudonym(KEY, "user", "a"), pseudonym(KEY + "x", "user", "a"));
  assert.notEqual(pseudonym(KEY, "user", "a"), pseudonym(KEY, "family", "a"));
  assert.equal(pseudonym(KEY, "device", ""), "");
  assert.throws(() => pseudonym("short", "user", "a"));
});

test("an actor and a target get the same pseudonym, so fan-out and peers can be computed", () => {
  const sent = buildEvent(KEY, { ...base, type: "dm_send", target: "family_member", targetId: "bob", targetKind: "user" }).record;
  const own = buildEvent(KEY, { ...base, userId: "bob" }).record;
  assert.equal(sent.tgt, own.u);
});

test("records expire after 30 days and a retried trigger keeps its id", () => {
  const a = buildEvent(KEY, base), b = buildEvent(KEY, base);
  assert.equal(a.record.expireAt.toISOString(), "2027-01-16T10:00:00.000Z");
  assert.equal(a.id, b.id);
});

test("invalid input is rejected", () => {
  for (const bad of [{ type: "message_text" }, { target: "friend" }, { userId: "" }, { time: "now" }, { n: 0 }]) {
    assert.throws(() => buildEvent(KEY, { ...base, ...bad }));
  }
  assert.equal(buildEvent(KEY, { ...base, region: "Istanbul, Kadikoy" }).record.region, "");
});

test("target class follows shared families", () => {
  assert.equal(targetClass("a", ["f1"], "a", ["f1"]), "self");
  assert.equal(targetClass("a", ["f1", "f2"], "b", ["f2"]), "family_member");
  assert.equal(targetClass("a", ["f1"], "b", ["f3"]), "stranger");
});
