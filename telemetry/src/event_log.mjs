// Pseudonymised event log (schema/event_schema_v0.md). Pure functions, no Firebase import.
//
// Privacy rules enforced here and checked by tests:
//   1. An event is built from a fixed list of fields. Text, media, names and raw ids cannot get in.
//   2. Every id is replaced by HMAC-SHA-256(key, kind + ":" + id). `kind` keeps user, family and device ids apart.
//   3. Every record carries `expireAt` = event time + 30 days (Firestore TTL field).
import { createHmac } from "node:crypto";

export const RETENTION_DAYS = 30;
export const TYPES = new Set([
  "session_start", "device_new", "signin_region_change", "active_ping", "post_create", "post_edit", "post_delete",
  "story_create", "story_delete", "comment_create", "comment_delete", "reaction_set", "dm_send", "dm_delete",
  "dm_room_create", "profile_view", "wall_view", "family_view", "search_query", "family_join_request",
  "family_invite_send", "family_member_remove", "family_role_change", "family_settings_change", "game_score_write",
  "game_room_create", "game_room_join", "upload_finalize", "upload_delete", "report_create", "block_user",
]);
export const TARGETS = new Set(["self", "family_member", "family_content", "other_family", "stranger", "system"]);

export function pseudonym(key, kind, id) {
  if (!key || key.length < 32) throw new Error("HMAC key missing or shorter than 32 characters");
  if (id === undefined || id === null || id === "") return "";
  return createHmac("sha256", key).update(`${kind}:${id}`).digest("hex").slice(0, 32);
}

/** Relation between actor and target user, from the families of both (schema, Section 3). */
export function targetClass(actorId, actorFamilies, targetId, targetFamilies) {
  if (actorId === targetId) return "self";
  return targetFamilies.some((f) => actorFamilies.includes(f)) ? "family_member" : "stranger";
}

/**
 * Builds one record. `input` holds raw ids; unknown fields are ignored on purpose.
 * Returns {id, record}. `id` is derived from the trigger's event id, so a retried trigger writes the same document.
 */
export function buildEvent(key, input) {
  if (!TYPES.has(input.type)) throw new Error(`unknown event type: ${input.type}`);
  if (!TARGETS.has(input.target)) throw new Error(`unknown target class: ${input.target}`);
  if (!input.userId) throw new Error("userId missing");
  if (!(input.time instanceof Date) || Number.isNaN(input.time.getTime())) throw new Error("time missing");
  const n = input.n ?? 1;
  if (!Number.isInteger(n) || n < 1) throw new Error("n must be a positive integer");
  const targetKind = input.target === "other_family" ? "family" : input.targetKind ?? "user";
  return {
    id: pseudonym(key, "event", input.eventId ?? `${input.userId}|${input.type}|${input.time.getTime()}`),
    record: {
      t: input.time,
      u: pseudonym(key, "user", input.userId),
      d: pseudonym(key, "device", input.deviceId),
      f: pseudonym(key, "family", input.familyId),
      type: input.type,
      target: input.target,
      tgt: pseudonym(key, targetKind, input.targetId),
      n,
      region: /^[A-Z]{2}$/.test(input.region ?? "") ? input.region : "",
      expireAt: new Date(input.time.getTime() + RETENTION_DAYS * 86400000),
    },
  };
}
