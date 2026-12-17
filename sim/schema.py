"""Event types and target classes of schema/event_schema_v0.md (frozen)."""

TYPES = [
    # session
    "session_start", "device_new", "signin_region_change",
    # usage
    "active_ping",
    # content write
    "post_create", "post_edit", "post_delete", "story_create", "story_delete",
    "comment_create", "comment_delete", "reaction_set",
    # messaging
    "dm_send", "dm_delete", "dm_room_create",
    # reads
    "profile_view", "wall_view", "family_view", "search_query",
    # family
    "family_join_request", "family_invite_send", "family_member_remove",
    "family_role_change", "family_settings_change",
    # games
    "game_score_write", "game_room_create", "game_room_join",
    # media
    "upload_finalize", "upload_delete",
    # safety
    "report_create", "block_user",
]
T = {name: i for i, name in enumerate(TYPES)}
READS = ["profile_view", "wall_view", "family_view", "search_query"]
READ_IDS = [T[x] for x in READS]

TARGETS = ["self", "family_member", "family_content", "other_family", "stranger", "system"]
G = {name: i for i, name in enumerate(TARGETS)}

# Target class of each event type in normal behaviour.
DEFAULT_TARGET = {
    "session_start": "self", "device_new": "self", "signin_region_change": "self", "active_ping": "self",
    "post_create": "family_content", "post_edit": "family_content", "post_delete": "family_content",
    "story_create": "family_content", "story_delete": "family_content", "comment_create": "family_content",
    "comment_delete": "family_content", "reaction_set": "family_content",
    "dm_send": "family_member", "dm_delete": "family_member", "dm_room_create": "family_member",
    "profile_view": "family_member", "wall_view": "family_member", "family_view": "family_content",
    "search_query": "stranger",
    "family_join_request": "other_family", "family_invite_send": "stranger",
    "family_member_remove": "family_member", "family_role_change": "family_member",
    "family_settings_change": "family_content",
    "game_score_write": "self", "game_room_create": "family_content", "game_room_join": "family_content",
    "upload_finalize": "self", "upload_delete": "self", "report_create": "system", "block_user": "family_member",
}
# Event types whose `tgt` is a person.
PERSON_TARGET = ["profile_view", "wall_view", "dm_send", "dm_delete", "dm_room_create", "family_invite_send",
                 "family_member_remove", "family_role_change", "block_user"]
