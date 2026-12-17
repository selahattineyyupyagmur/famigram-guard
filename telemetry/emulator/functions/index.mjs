// Event log, connected end to end on the Firebase emulator.
//
// This is a DEMO project with its own small data model. It is not the app and contains no code, rule or path of the app.
// Every trigger turns one write into one record of schema/event_schema_v0.md through buildEvent(), and nothing else.
import { initializeApp } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";
import { onDocumentWrittenWithAuthContext } from "firebase-functions/v2/firestore";
import { beforeUserSignedIn } from "firebase-functions/v2/identity";
import { setGlobalOptions } from "firebase-functions/v2";
import { onObjectDeleted, onObjectFinalized } from "firebase-functions/v2/storage";
import { createHash } from "node:crypto";
import { buildEvent, targetClass } from "./event_log.mjs";

initializeApp();
setGlobalOptions({ region: "europe-west1" });
const db = getFirestore();
const key = () => process.env.TELEMETRY_HMAC_KEY;

async function log(input) {
  const { id, record } = buildEvent(key(), input);
  await db.doc(`event_log/${id}`).set(record);           // same event id -> same document, so a retry adds nothing
}
const familiesOf = async (uid) => (await db.doc(`users/${uid}`).get()).data()?.families ?? [];

async function person(actor, target) {
  const [a, b] = await Promise.all([familiesOf(actor), familiesOf(target)]);
  return { target: targetClass(actor, a, target, b), targetId: target, targetKind: "user", familyId: a.find((f) => b.includes(f)) };
}
async function family(actor, fid) {
  const inside = (await familiesOf(actor)).includes(fid);
  return { target: inside ? "family_content" : "other_family", targetId: fid, targetKind: "family", familyId: fid };
}

// Who did it? In the cloud the trigger receives the signed-in account (auth context). The emulator does not: it reports the type
// "unknown" and a placeholder id (measured with firebase-tools 15.17). On the emulator the actor is therefore the field `by`, and
// firestore.rules forces `by` to be the signed-in account. Consequence: a deletion by somebody who is not the author (an admin, S7)
// can be tested in the cloud only.
function actorOf(e, before, after) {
  if (e.authType === "app_user") return e.authId;
  return process.env.FUNCTIONS_EMULATOR === "true" ? (after ?? before).by : undefined;
}

// collection -> event type for create / update / delete, and how the target is found.
const inFamily = (type) => async (e, actor, d) => ({ type, ...(await family(actor, d.family)), targetId: e.params.id, targetKind: "object" });
const toPerson = (type) => async (e, actor, d) => ({ type, ...(await person(actor, d.to)) });
const own = (type) => async (e) => ({ type, target: "self", targetId: e.params.id, targetKind: "object" });
const SPEC = {
  posts: { create: inFamily("post_create"), update: inFamily("post_edit"), delete: inFamily("post_delete") },
  stories: { create: inFamily("story_create"), delete: inFamily("story_delete") },
  comments: { create: inFamily("comment_create"), delete: inFamily("comment_delete") },
  reactions: { create: inFamily("reaction_set"), update: inFamily("reaction_set") },
  messages: { create: toPerson("dm_send"), delete: toPerson("dm_delete") },
  rooms: { create: toPerson("dm_room_create") },
  heartbeats: { create: own("active_ping") },
  scores: { create: own("game_score_write"), update: own("game_score_write") },
  game_rooms: {
    create: inFamily("game_room_create"),
    update: async (e, a, d, before) => (d.players.length > before.players.length ? inFamily("game_room_join")(e, a, d) : null),
  },
  join_requests: { create: async (e, a, d) => ({ type: "family_join_request", ...(await family(a, d.family)) }) },
  invites: { create: toPerson("family_invite_send") },
  blocks: { create: toPerson("block_user") },
  reports: { create: async (e) => ({ type: "report_create", target: "system", targetId: e.params.id, targetKind: "object" }) },
  families: { update: async (e, a) => ({ type: "family_settings_change", ...(await family(a, e.params.id)) }) },
};

async function handle(e, spec) {
  const before = e.data.before.data(), after = e.data.after.data();
  const make = spec[!before ? "create" : after ? "update" : "delete"];
  if (!make) return;
  const actor = actorOf(e, before, after);
  if (!actor) return;                                    // server jobs and the console are not user behaviour
  const input = await make(e, actor, after ?? before, before);
  if (input) await log({ ...input, userId: actor, time: new Date(e.time), eventId: e.id });
}

export const onwrite = Object.fromEntries(Object.entries(SPEC).map(([name, spec]) =>
  [name, onDocumentWrittenWithAuthContext(`${name}/{id}`, (e) => handle(e, spec))]));

const member = async (e, actor, d) => ({ type: d.status === "removed" ? "family_member_remove" : "family_role_change",
  ...(await person(actor, e.params.user)), familyId: e.params.family });
export const onmember = onDocumentWrittenWithAuthContext("families/{family}/members/{user}", (e) =>
  handle(e, { update: member }));

const upload = (type) => async (e) => {
  const [, uid] = /^uploads\/([^/]+)\//.exec(e.data.name) ?? [];
  if (uid) await log({ type, target: "self", targetId: e.data.name, targetKind: "object", userId: uid, time: new Date(e.time), eventId: e.id });
};
export const onupload = onObjectFinalized(upload("upload_finalize"));
export const onuploaddelete = onObjectDeleted(upload("upload_delete"));

// Sign-in. A device is recognised by a keyed hash of the user agent: weak, but nothing readable is stored.
export const onsignin = beforeUserSignedIn(async (e) => {
  const userId = e.data.uid, time = new Date(e.timestamp);
  const deviceId = createHash("sha256").update(e.userAgent ?? "").digest("hex");
  const seen = db.doc(`devices/${userId}`);
  const known = (await seen.get()).data()?.ids ?? [];
  const base = { target: "self", targetId: userId, userId, deviceId, time };
  await log({ ...base, type: "session_start", eventId: `${e.eventId}|s` });
  if (!known.includes(deviceId)) {
    await seen.set({ ids: [...known, deviceId] });
    await log({ ...base, type: "device_new", eventId: `${e.eventId}|d` });
  }
});
