# Auto-generated MTProto TL typing stubs for IDE autocomplete and mypy.
from __future__ import annotations

from typing import Any, Literal, TypedDict, overload

class BoolFalse(TypedDict, total=False):
    _: Literal["boolFalse"]

class BoolTrue(TypedDict, total=False):
    _: Literal["boolTrue"]

class Vector(TypedDict, total=False):
    _: Literal["vector"]

class Error(TypedDict, total=False):
    _: Literal["error"]
    code: int
    text: str

class Null(TypedDict, total=False):
    _: Literal["null"]

class InputPeerEmpty(TypedDict, total=False):
    _: Literal["inputPeerEmpty"]

class InputPeerSelf(TypedDict, total=False):
    _: Literal["inputPeerSelf"]

class InputPeerChat(TypedDict, total=False):
    _: Literal["inputPeerChat"]
    chat_id: int

class InputPeerUser(TypedDict, total=False):
    _: Literal["inputPeerUser"]
    user_id: int
    access_hash: int

class InputPeerChannel(TypedDict, total=False):
    _: Literal["inputPeerChannel"]
    channel_id: int
    access_hash: int

class InputPeerUserFromMessage(TypedDict, total=False):
    _: Literal["inputPeerUserFromMessage"]
    peer: dict[str, Any] | Any
    msg_id: int
    user_id: int

class InputPeerChannelFromMessage(TypedDict, total=False):
    _: Literal["inputPeerChannelFromMessage"]
    peer: dict[str, Any] | Any
    msg_id: int
    channel_id: int

class InputUserEmpty(TypedDict, total=False):
    _: Literal["inputUserEmpty"]

class InputUserSelf(TypedDict, total=False):
    _: Literal["inputUserSelf"]

class InputUser(TypedDict, total=False):
    _: Literal["inputUser"]
    user_id: int
    access_hash: int

class InputUserFromMessage(TypedDict, total=False):
    _: Literal["inputUserFromMessage"]
    peer: dict[str, Any] | Any
    msg_id: int
    user_id: int

class InputPhoneContact(TypedDict, total=False):
    _: Literal["inputPhoneContact"]
    client_id: int
    phone: str
    first_name: str
    last_name: str
    note: dict[str, Any] | Any

class InputFile(TypedDict, total=False):
    _: Literal["inputFile"]
    id: int
    parts: int
    name: str
    md5_checksum: str

class InputFileBig(TypedDict, total=False):
    _: Literal["inputFileBig"]
    id: int
    parts: int
    name: str

class InputFileStoryDocument(TypedDict, total=False):
    _: Literal["inputFileStoryDocument"]
    id: dict[str, Any] | Any

class InputMediaEmpty(TypedDict, total=False):
    _: Literal["inputMediaEmpty"]

class InputMediaUploadedPhoto(TypedDict, total=False):
    _: Literal["inputMediaUploadedPhoto"]
    spoiler: bool
    live_photo: bool
    file: dict[str, Any] | Any
    stickers: list[dict[str, Any] | Any]
    ttl_seconds: int
    video: dict[str, Any] | Any

class InputMediaPhoto(TypedDict, total=False):
    _: Literal["inputMediaPhoto"]
    spoiler: bool
    live_photo: bool
    id: dict[str, Any] | Any
    ttl_seconds: int
    video: dict[str, Any] | Any

class InputMediaGeoPoint(TypedDict, total=False):
    _: Literal["inputMediaGeoPoint"]
    geo_point: dict[str, Any] | Any

class InputMediaContact(TypedDict, total=False):
    _: Literal["inputMediaContact"]
    phone_number: str
    first_name: str
    last_name: str
    vcard: str

class InputMediaUploadedDocument(TypedDict, total=False):
    _: Literal["inputMediaUploadedDocument"]
    nosound_video: bool
    force_file: bool
    spoiler: bool
    file: dict[str, Any] | Any
    thumb: dict[str, Any] | Any
    mime_type: str
    attributes: list[dict[str, Any] | Any]
    stickers: list[dict[str, Any] | Any]
    video_cover: dict[str, Any] | Any
    video_timestamp: int
    ttl_seconds: int

class InputMediaDocument(TypedDict, total=False):
    _: Literal["inputMediaDocument"]
    spoiler: bool
    id: dict[str, Any] | Any
    video_cover: dict[str, Any] | Any
    video_timestamp: int
    ttl_seconds: int
    query: str

class InputMediaVenue(TypedDict, total=False):
    _: Literal["inputMediaVenue"]
    geo_point: dict[str, Any] | Any
    title: str
    address: str
    provider: str
    venue_id: str
    venue_type: str

class InputMediaPhotoExternal(TypedDict, total=False):
    _: Literal["inputMediaPhotoExternal"]
    spoiler: bool
    url: str
    ttl_seconds: int

class InputMediaDocumentExternal(TypedDict, total=False):
    _: Literal["inputMediaDocumentExternal"]
    spoiler: bool
    url: str
    ttl_seconds: int
    video_cover: dict[str, Any] | Any
    video_timestamp: int

class InputMediaGame(TypedDict, total=False):
    _: Literal["inputMediaGame"]
    id: dict[str, Any] | Any

class InputMediaInvoice(TypedDict, total=False):
    _: Literal["inputMediaInvoice"]
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    payload: bytes
    provider: str
    provider_data: dict[str, Any] | Any
    start_param: str
    extended_media: dict[str, Any] | Any

class InputMediaGeoLive(TypedDict, total=False):
    _: Literal["inputMediaGeoLive"]
    stopped: bool
    geo_point: dict[str, Any] | Any
    heading: int
    period: int
    proximity_notification_radius: int

class InputMediaPoll(TypedDict, total=False):
    _: Literal["inputMediaPoll"]
    poll: dict[str, Any] | Any
    correct_answers: list[int]
    attached_media: dict[str, Any] | Any
    solution: str
    solution_entities: list[dict[str, Any] | Any]
    solution_media: dict[str, Any] | Any

class InputMediaDice(TypedDict, total=False):
    _: Literal["inputMediaDice"]
    emoticon: str

class InputMediaStory(TypedDict, total=False):
    _: Literal["inputMediaStory"]
    peer: dict[str, Any] | Any
    id: int

class InputMediaWebPage(TypedDict, total=False):
    _: Literal["inputMediaWebPage"]
    force_large_media: bool
    force_small_media: bool
    optional: bool
    url: str

class InputMediaPaidMedia(TypedDict, total=False):
    _: Literal["inputMediaPaidMedia"]
    stars_amount: int
    extended_media: list[dict[str, Any] | Any]
    payload: str

class InputMediaTodo(TypedDict, total=False):
    _: Literal["inputMediaTodo"]
    todo: dict[str, Any] | Any

class InputMediaStakeDice(TypedDict, total=False):
    _: Literal["inputMediaStakeDice"]
    game_hash: str
    ton_amount: int
    client_seed: bytes

class InputMediaWidget(TypedDict, total=False):
    _: Literal["inputMediaWidget"]
    allow_queries: bool
    shared_widget: bool
    width: int
    height: int
    html: str
    public_data: str
    chat_data: str

class InputMediaWidgetId(TypedDict, total=False):
    _: Literal["inputMediaWidgetId"]
    widget_id: int
    chat_data: str

class InputChatPhotoEmpty(TypedDict, total=False):
    _: Literal["inputChatPhotoEmpty"]

class InputChatUploadedPhoto(TypedDict, total=False):
    _: Literal["inputChatUploadedPhoto"]
    file: dict[str, Any] | Any
    video: dict[str, Any] | Any
    video_start_ts: float
    video_emoji_markup: dict[str, Any] | Any

class InputChatPhoto(TypedDict, total=False):
    _: Literal["inputChatPhoto"]
    id: dict[str, Any] | Any

class InputGeoPointEmpty(TypedDict, total=False):
    _: Literal["inputGeoPointEmpty"]

class InputGeoPoint(TypedDict, total=False):
    _: Literal["inputGeoPoint"]
    lat: float
    long: float
    accuracy_radius: int

class InputPhotoEmpty(TypedDict, total=False):
    _: Literal["inputPhotoEmpty"]

class InputPhoto(TypedDict, total=False):
    _: Literal["inputPhoto"]
    id: int
    access_hash: int
    file_reference: bytes

class InputFileLocation(TypedDict, total=False):
    _: Literal["inputFileLocation"]
    volume_id: int
    local_id: int
    secret: int
    file_reference: bytes

class InputEncryptedFileLocation(TypedDict, total=False):
    _: Literal["inputEncryptedFileLocation"]
    id: int
    access_hash: int

class InputDocumentFileLocation(TypedDict, total=False):
    _: Literal["inputDocumentFileLocation"]
    id: int
    access_hash: int
    file_reference: bytes
    thumb_size: str

class InputSecureFileLocation(TypedDict, total=False):
    _: Literal["inputSecureFileLocation"]
    id: int
    access_hash: int

class InputTakeoutFileLocation(TypedDict, total=False):
    _: Literal["inputTakeoutFileLocation"]

class InputPhotoFileLocation(TypedDict, total=False):
    _: Literal["inputPhotoFileLocation"]
    id: int
    access_hash: int
    file_reference: bytes
    thumb_size: str

class InputPhotoLegacyFileLocation(TypedDict, total=False):
    _: Literal["inputPhotoLegacyFileLocation"]
    id: int
    access_hash: int
    file_reference: bytes
    volume_id: int
    local_id: int
    secret: int

class InputPeerPhotoFileLocation(TypedDict, total=False):
    _: Literal["inputPeerPhotoFileLocation"]
    big: bool
    peer: dict[str, Any] | Any
    photo_id: int

class InputStickerSetThumb(TypedDict, total=False):
    _: Literal["inputStickerSetThumb"]
    stickerset: dict[str, Any] | Any
    thumb_version: int

class InputGroupCallStream(TypedDict, total=False):
    _: Literal["inputGroupCallStream"]
    call: dict[str, Any] | Any
    time_ms: int
    scale: int
    video_channel: int
    video_quality: int

class PeerUser(TypedDict, total=False):
    _: Literal["peerUser"]
    user_id: int

class PeerChat(TypedDict, total=False):
    _: Literal["peerChat"]
    chat_id: int

class PeerChannel(TypedDict, total=False):
    _: Literal["peerChannel"]
    channel_id: int

class StorageFileUnknown(TypedDict, total=False):
    _: Literal["storage.fileUnknown"]

class StorageFilePartial(TypedDict, total=False):
    _: Literal["storage.filePartial"]

class StorageFileJpeg(TypedDict, total=False):
    _: Literal["storage.fileJpeg"]

class StorageFileGif(TypedDict, total=False):
    _: Literal["storage.fileGif"]

class StorageFilePng(TypedDict, total=False):
    _: Literal["storage.filePng"]

class StorageFilePdf(TypedDict, total=False):
    _: Literal["storage.filePdf"]

class StorageFileMp3(TypedDict, total=False):
    _: Literal["storage.fileMp3"]

class StorageFileMov(TypedDict, total=False):
    _: Literal["storage.fileMov"]

class StorageFileMp4(TypedDict, total=False):
    _: Literal["storage.fileMp4"]

class StorageFileWebp(TypedDict, total=False):
    _: Literal["storage.fileWebp"]

class UserEmpty(TypedDict, total=False):
    _: Literal["userEmpty"]
    id: int

class User(TypedDict, total=False):
    _: Literal["user"]
    self: bool
    contact: bool
    mutual_contact: bool
    deleted: bool
    bot: bool
    bot_chat_history: bool
    bot_nochats: bool
    verified: bool
    restricted: bool
    min: bool
    bot_inline_geo: bool
    support: bool
    scam: bool
    apply_min_photo: bool
    fake: bool
    bot_attach_menu: bool
    premium: bool
    attach_menu_enabled: bool
    bot_can_edit: bool
    close_friend: bool
    stories_hidden: bool
    stories_unavailable: bool
    contact_require_premium: bool
    bot_business: bool
    bot_has_main_app: bool
    bot_forum_view: bool
    bot_forum_can_manage_topics: bool
    bot_can_manage_bots: bool
    bot_guestchat: bool
    bot_guard: bool
    bot_forum_sidebar: bool
    id: int
    access_hash: int
    first_name: str
    last_name: str
    username: str
    phone: str
    photo: dict[str, Any] | Any
    status: dict[str, Any] | Any
    bot_info_version: int
    restriction_reason: list[dict[str, Any] | Any]
    bot_inline_placeholder: str
    lang_code: str
    emoji_status: dict[str, Any] | Any
    usernames: list[dict[str, Any] | Any]
    stories_max_id: dict[str, Any] | Any
    color: dict[str, Any] | Any
    profile_color: dict[str, Any] | Any
    bot_active_users: int
    bot_verification_icon: int
    send_paid_messages_stars: int
    linked_community_id: int

class UserProfilePhotoEmpty(TypedDict, total=False):
    _: Literal["userProfilePhotoEmpty"]

class UserProfilePhoto(TypedDict, total=False):
    _: Literal["userProfilePhoto"]
    has_video: bool
    personal: bool
    photo_id: int
    stripped_thumb: bytes
    dc_id: int

class UserStatusEmpty(TypedDict, total=False):
    _: Literal["userStatusEmpty"]

class UserStatusOnline(TypedDict, total=False):
    _: Literal["userStatusOnline"]
    expires: int

class UserStatusOffline(TypedDict, total=False):
    _: Literal["userStatusOffline"]
    was_online: int

class UserStatusRecently(TypedDict, total=False):
    _: Literal["userStatusRecently"]
    by_me: bool

class UserStatusLastWeek(TypedDict, total=False):
    _: Literal["userStatusLastWeek"]
    by_me: bool

class UserStatusLastMonth(TypedDict, total=False):
    _: Literal["userStatusLastMonth"]
    by_me: bool

class ChatEmpty(TypedDict, total=False):
    _: Literal["chatEmpty"]
    id: int

class Chat(TypedDict, total=False):
    _: Literal["chat"]
    creator: bool
    left: bool
    deactivated: bool
    call_active: bool
    call_not_empty: bool
    noforwards: bool
    id: int
    title: str
    photo: dict[str, Any] | Any
    participants_count: int
    date: int
    version: int
    migrated_to: dict[str, Any] | Any
    admin_rights: dict[str, Any] | Any
    default_banned_rights: dict[str, Any] | Any

class ChatForbidden(TypedDict, total=False):
    _: Literal["chatForbidden"]
    id: int
    title: str

class Channel(TypedDict, total=False):
    _: Literal["channel"]
    creator: bool
    left: bool
    broadcast: bool
    verified: bool
    megagroup: bool
    restricted: bool
    signatures: bool
    min: bool
    scam: bool
    has_link: bool
    has_geo: bool
    slowmode_enabled: bool
    call_active: bool
    call_not_empty: bool
    fake: bool
    gigagroup: bool
    noforwards: bool
    join_to_send: bool
    join_request: bool
    forum: bool
    stories_hidden: bool
    stories_hidden_min: bool
    stories_unavailable: bool
    signature_profiles: bool
    autotranslation: bool
    broadcast_messages_allowed: bool
    monoforum: bool
    forum_tabs: bool
    in_news: bool
    forum_sidebar: bool
    id: int
    access_hash: int
    title: str
    username: str
    photo: dict[str, Any] | Any
    date: int
    restriction_reason: list[dict[str, Any] | Any]
    admin_rights: dict[str, Any] | Any
    banned_rights: dict[str, Any] | Any
    default_banned_rights: dict[str, Any] | Any
    participants_count: int
    usernames: list[dict[str, Any] | Any]
    stories_max_id: dict[str, Any] | Any
    color: dict[str, Any] | Any
    profile_color: dict[str, Any] | Any
    emoji_status: dict[str, Any] | Any
    level: int
    subscription_until_date: int
    bot_verification_icon: int
    send_paid_messages_stars: int
    linked_monoforum_id: int
    linked_community_id: int
    pinned_msg_id: int

class ChannelForbidden(TypedDict, total=False):
    _: Literal["channelForbidden"]
    broadcast: bool
    megagroup: bool
    monoforum: bool
    id: int
    access_hash: int
    title: str
    until_date: int

class CommunityForbidden(TypedDict, total=False):
    _: Literal["communityForbidden"]
    id: int
    access_hash: int
    title: str

class Community(TypedDict, total=False):
    _: Literal["community"]
    creator: bool
    left: bool
    min: bool
    collapsed_in_dialogs: bool
    id: int
    access_hash: int
    title: str
    photo: dict[str, Any] | Any
    date: int
    admin_rights: dict[str, Any] | Any
    default_banned_rights: dict[str, Any] | Any

class ChatFull(TypedDict, total=False):
    _: Literal["chatFull"]
    can_set_username: bool
    has_scheduled: bool
    translations_disabled: bool
    has_welcome_messages: bool
    id: int
    about: str
    participants: dict[str, Any] | Any
    chat_photo: dict[str, Any] | Any
    notify_settings: dict[str, Any] | Any
    exported_invite: dict[str, Any] | Any
    bot_info: list[dict[str, Any] | Any]
    pinned_msg_id: int
    folder_id: int
    call: dict[str, Any] | Any
    ttl_period: int
    groupcall_default_join_as: dict[str, Any] | Any
    theme_emoticon: str
    requests_pending: int
    recent_requesters: list[int]
    available_reactions: dict[str, Any] | Any
    reactions_limit: int

class ChannelFull(TypedDict, total=False):
    _: Literal["channelFull"]
    can_view_participants: bool
    can_set_username: bool
    can_set_stickers: bool
    hidden_prehistory: bool
    can_set_location: bool
    has_scheduled: bool
    can_view_stats: bool
    blocked: bool
    can_delete_channel: bool
    antispam: bool
    participants_hidden: bool
    translations_disabled: bool
    stories_pinned_available: bool
    view_forum_as_messages: bool
    restricted_sponsored: bool
    can_view_revenue: bool
    paid_media_allowed: bool
    can_view_stars_revenue: bool
    paid_reactions_available: bool
    stargifts_available: bool
    paid_messages_available: bool
    has_welcome_messages: bool
    id: int
    about: str
    participants_count: int
    admins_count: int
    kicked_count: int
    banned_count: int
    online_count: int
    read_inbox_max_id: int
    read_outbox_max_id: int
    unread_count: int
    chat_photo: dict[str, Any] | Any
    notify_settings: dict[str, Any] | Any
    exported_invite: dict[str, Any] | Any
    bot_info: list[dict[str, Any] | Any]
    migrated_from_chat_id: int
    migrated_from_max_id: int
    pinned_msg_id: int
    stickerset: dict[str, Any] | Any
    available_min_id: int
    folder_id: int
    linked_chat_id: int
    location: dict[str, Any] | Any
    slowmode_seconds: int
    slowmode_next_send_date: int
    stats_dc: int
    pts: int
    call: dict[str, Any] | Any
    ttl_period: int
    pending_suggestions: list[str]
    groupcall_default_join_as: dict[str, Any] | Any
    theme_emoticon: str
    requests_pending: int
    recent_requesters: list[int]
    default_send_as: dict[str, Any] | Any
    available_reactions: dict[str, Any] | Any
    reactions_limit: int
    stories: dict[str, Any] | Any
    wallpaper: dict[str, Any] | Any
    boosts_applied: int
    boosts_unrestrict: int
    emojiset: dict[str, Any] | Any
    bot_verification: dict[str, Any] | Any
    stargifts_count: int
    send_paid_messages_stars: int
    main_tab: dict[str, Any] | Any
    guard_bot_id: int
    share_theme: dict[str, Any] | Any

class CommunityFull(TypedDict, total=False):
    _: Literal["communityFull"]
    id: int
    about: str
    chat_photo: dict[str, Any] | Any
    linked_peers: list[dict[str, Any] | Any]
    notify_settings: dict[str, Any] | Any
    admins_count: int
    kicked_count: int
    peer_link_requests_pending: int

class ChatParticipant(TypedDict, total=False):
    _: Literal["chatParticipant"]
    user_id: int
    inviter_id: int
    date: int
    rank: str

class ChatParticipantCreator(TypedDict, total=False):
    _: Literal["chatParticipantCreator"]
    user_id: int
    rank: str

class ChatParticipantAdmin(TypedDict, total=False):
    _: Literal["chatParticipantAdmin"]
    user_id: int
    inviter_id: int
    date: int
    rank: str

class ChatParticipantsForbidden(TypedDict, total=False):
    _: Literal["chatParticipantsForbidden"]
    chat_id: int
    self_participant: dict[str, Any] | Any

class ChatParticipants(TypedDict, total=False):
    _: Literal["chatParticipants"]
    chat_id: int
    participants: list[dict[str, Any] | Any]
    version: int

class ChatPhotoEmpty(TypedDict, total=False):
    _: Literal["chatPhotoEmpty"]

class ChatPhoto(TypedDict, total=False):
    _: Literal["chatPhoto"]
    has_video: bool
    photo_id: int
    stripped_thumb: bytes
    dc_id: int

class MessageEmpty(TypedDict, total=False):
    _: Literal["messageEmpty"]
    id: int
    peer_id: dict[str, Any] | Any

class Message(TypedDict, total=False):
    _: Literal["message"]
    out: bool
    mentioned: bool
    media_unread: bool
    silent: bool
    post: bool
    from_scheduled: bool
    legacy: bool
    edit_hide: bool
    pinned: bool
    noforwards: bool
    invert_media: bool
    offline: bool
    video_processing_pending: bool
    paid_suggested_post_stars: bool
    paid_suggested_post_ton: bool
    id: int
    from_id: dict[str, Any] | Any
    from_boosts_applied: int
    from_rank: str
    peer_id: dict[str, Any] | Any
    saved_peer_id: dict[str, Any] | Any
    fwd_from: dict[str, Any] | Any
    via_bot_id: int
    via_business_bot_id: int
    guestchat_via_from: dict[str, Any] | Any
    reply_to: dict[str, Any] | Any
    date: int
    message: str
    media: dict[str, Any] | Any
    reply_markup: dict[str, Any] | Any
    entities: list[dict[str, Any] | Any]
    views: int
    forwards: int
    replies: dict[str, Any] | Any
    edit_date: int
    post_author: str
    grouped_id: int
    reactions: dict[str, Any] | Any
    restriction_reason: list[dict[str, Any] | Any]
    ttl_period: int
    quick_reply_shortcut_id: int
    effect: int
    factcheck: dict[str, Any] | Any
    report_delivery_until_date: int
    paid_message_stars: int
    suggested_post: dict[str, Any] | Any
    schedule_repeat_period: int
    summary_from_language: str
    rich_message: dict[str, Any] | Any

class MessageService(TypedDict, total=False):
    _: Literal["messageService"]
    out: bool
    mentioned: bool
    media_unread: bool
    reactions_are_possible: bool
    silent: bool
    post: bool
    legacy: bool
    id: int
    from_id: dict[str, Any] | Any
    peer_id: dict[str, Any] | Any
    saved_peer_id: dict[str, Any] | Any
    reply_to: dict[str, Any] | Any
    date: int
    action: dict[str, Any] | Any
    reactions: dict[str, Any] | Any
    ttl_period: int

class MessageMediaEmpty(TypedDict, total=False):
    _: Literal["messageMediaEmpty"]

class MessageMediaPhoto(TypedDict, total=False):
    _: Literal["messageMediaPhoto"]
    spoiler: bool
    live_photo: bool
    photo: dict[str, Any] | Any
    ttl_seconds: int
    video: dict[str, Any] | Any

class MessageMediaGeo(TypedDict, total=False):
    _: Literal["messageMediaGeo"]
    geo: dict[str, Any] | Any

class MessageMediaContact(TypedDict, total=False):
    _: Literal["messageMediaContact"]
    phone_number: str
    first_name: str
    last_name: str
    vcard: str
    user_id: int

class MessageMediaUnsupported(TypedDict, total=False):
    _: Literal["messageMediaUnsupported"]

class MessageMediaDocument(TypedDict, total=False):
    _: Literal["messageMediaDocument"]
    nopremium: bool
    spoiler: bool
    video: bool
    round: bool
    voice: bool
    document: dict[str, Any] | Any
    alt_documents: list[dict[str, Any] | Any]
    video_cover: dict[str, Any] | Any
    video_timestamp: int
    ttl_seconds: int

class MessageMediaWebPage(TypedDict, total=False):
    _: Literal["messageMediaWebPage"]
    force_large_media: bool
    force_small_media: bool
    manual: bool
    safe: bool
    webpage: dict[str, Any] | Any

class MessageMediaVenue(TypedDict, total=False):
    _: Literal["messageMediaVenue"]
    geo: dict[str, Any] | Any
    title: str
    address: str
    provider: str
    venue_id: str
    venue_type: str

class MessageMediaGame(TypedDict, total=False):
    _: Literal["messageMediaGame"]
    game: dict[str, Any] | Any

class MessageMediaInvoice(TypedDict, total=False):
    _: Literal["messageMediaInvoice"]
    shipping_address_requested: bool
    test: bool
    title: str
    description: str
    photo: dict[str, Any] | Any
    receipt_msg_id: int
    currency: str
    total_amount: int
    start_param: str
    extended_media: dict[str, Any] | Any

class MessageMediaGeoLive(TypedDict, total=False):
    _: Literal["messageMediaGeoLive"]
    geo: dict[str, Any] | Any
    heading: int
    period: int
    proximity_notification_radius: int

class MessageMediaPoll(TypedDict, total=False):
    _: Literal["messageMediaPoll"]
    poll: dict[str, Any] | Any
    results: dict[str, Any] | Any
    attached_media: dict[str, Any] | Any

class MessageMediaDice(TypedDict, total=False):
    _: Literal["messageMediaDice"]
    value: int
    emoticon: str
    game_outcome: dict[str, Any] | Any

class MessageMediaStory(TypedDict, total=False):
    _: Literal["messageMediaStory"]
    via_mention: bool
    peer: dict[str, Any] | Any
    id: int
    story: dict[str, Any] | Any

class MessageMediaGiveaway(TypedDict, total=False):
    _: Literal["messageMediaGiveaway"]
    only_new_subscribers: bool
    winners_are_visible: bool
    channels: list[int]
    countries_iso2: list[str]
    prize_description: str
    quantity: int
    months: int
    stars: int
    until_date: int

class MessageMediaGiveawayResults(TypedDict, total=False):
    _: Literal["messageMediaGiveawayResults"]
    only_new_subscribers: bool
    refunded: bool
    channel_id: int
    additional_peers_count: int
    launch_msg_id: int
    winners_count: int
    unclaimed_count: int
    winners: list[int]
    months: int
    stars: int
    prize_description: str
    until_date: int

class MessageMediaPaidMedia(TypedDict, total=False):
    _: Literal["messageMediaPaidMedia"]
    stars_amount: int
    extended_media: list[dict[str, Any] | Any]

class MessageMediaToDo(TypedDict, total=False):
    _: Literal["messageMediaToDo"]
    todo: dict[str, Any] | Any
    completions: list[dict[str, Any] | Any]

class MessageMediaVideoStream(TypedDict, total=False):
    _: Literal["messageMediaVideoStream"]
    rtmp_stream: bool
    call: dict[str, Any] | Any

class MessageMediaWidget(TypedDict, total=False):
    _: Literal["messageMediaWidget"]
    is_copy: bool
    can_query: bool
    background_query: bool
    width: int
    height: int
    payload: bytes
    public_data: str
    public_data_hash: int
    chat_data: str
    widget_id: int

class MessageActionEmpty(TypedDict, total=False):
    _: Literal["messageActionEmpty"]

class MessageActionChatCreate(TypedDict, total=False):
    _: Literal["messageActionChatCreate"]
    title: str
    users: list[int]

class MessageActionChatEditTitle(TypedDict, total=False):
    _: Literal["messageActionChatEditTitle"]
    title: str

class MessageActionChatEditPhoto(TypedDict, total=False):
    _: Literal["messageActionChatEditPhoto"]
    photo: dict[str, Any] | Any

class MessageActionChatDeletePhoto(TypedDict, total=False):
    _: Literal["messageActionChatDeletePhoto"]

class MessageActionChatAddUser(TypedDict, total=False):
    _: Literal["messageActionChatAddUser"]
    users: list[int]

class MessageActionChatDeleteUser(TypedDict, total=False):
    _: Literal["messageActionChatDeleteUser"]
    user_id: int

class MessageActionChatJoinedByLink(TypedDict, total=False):
    _: Literal["messageActionChatJoinedByLink"]
    inviter_id: int

class MessageActionChannelCreate(TypedDict, total=False):
    _: Literal["messageActionChannelCreate"]
    title: str

class MessageActionChatMigrateTo(TypedDict, total=False):
    _: Literal["messageActionChatMigrateTo"]
    channel_id: int

class MessageActionChannelMigrateFrom(TypedDict, total=False):
    _: Literal["messageActionChannelMigrateFrom"]
    title: str
    chat_id: int

class MessageActionPinMessage(TypedDict, total=False):
    _: Literal["messageActionPinMessage"]

class MessageActionHistoryClear(TypedDict, total=False):
    _: Literal["messageActionHistoryClear"]

class MessageActionGameScore(TypedDict, total=False):
    _: Literal["messageActionGameScore"]
    game_id: int
    score: int

class MessageActionPaymentSentMe(TypedDict, total=False):
    _: Literal["messageActionPaymentSentMe"]
    recurring_init: bool
    recurring_used: bool
    currency: str
    total_amount: int
    payload: bytes
    info: dict[str, Any] | Any
    shipping_option_id: str
    charge: dict[str, Any] | Any
    subscription_until_date: int

class MessageActionPaymentSent(TypedDict, total=False):
    _: Literal["messageActionPaymentSent"]
    recurring_init: bool
    recurring_used: bool
    currency: str
    total_amount: int
    invoice_slug: str
    subscription_until_date: int

class MessageActionPhoneCall(TypedDict, total=False):
    _: Literal["messageActionPhoneCall"]
    video: bool
    call_id: int
    reason: dict[str, Any] | Any
    duration: int

class MessageActionScreenshotTaken(TypedDict, total=False):
    _: Literal["messageActionScreenshotTaken"]

class MessageActionCustomAction(TypedDict, total=False):
    _: Literal["messageActionCustomAction"]
    message: str

class MessageActionBotAllowed(TypedDict, total=False):
    _: Literal["messageActionBotAllowed"]
    attach_menu: bool
    from_request: bool
    domain: str
    app: dict[str, Any] | Any

class MessageActionSecureValuesSentMe(TypedDict, total=False):
    _: Literal["messageActionSecureValuesSentMe"]
    values: list[dict[str, Any] | Any]
    credentials: dict[str, Any] | Any

class MessageActionSecureValuesSent(TypedDict, total=False):
    _: Literal["messageActionSecureValuesSent"]
    types: list[dict[str, Any] | Any]

class MessageActionContactSignUp(TypedDict, total=False):
    _: Literal["messageActionContactSignUp"]

class MessageActionGeoProximityReached(TypedDict, total=False):
    _: Literal["messageActionGeoProximityReached"]
    from_id: dict[str, Any] | Any
    to_id: dict[str, Any] | Any
    distance: int

class MessageActionGroupCall(TypedDict, total=False):
    _: Literal["messageActionGroupCall"]
    call: dict[str, Any] | Any
    duration: int

class MessageActionInviteToGroupCall(TypedDict, total=False):
    _: Literal["messageActionInviteToGroupCall"]
    call: dict[str, Any] | Any
    users: list[int]

class MessageActionSetMessagesTTL(TypedDict, total=False):
    _: Literal["messageActionSetMessagesTTL"]
    period: int
    auto_setting_from: int

class MessageActionGroupCallScheduled(TypedDict, total=False):
    _: Literal["messageActionGroupCallScheduled"]
    call: dict[str, Any] | Any
    schedule_date: int

class MessageActionSetChatTheme(TypedDict, total=False):
    _: Literal["messageActionSetChatTheme"]
    theme: dict[str, Any] | Any

class MessageActionChatJoinedByRequest(TypedDict, total=False):
    _: Literal["messageActionChatJoinedByRequest"]

class MessageActionWebViewDataSentMe(TypedDict, total=False):
    _: Literal["messageActionWebViewDataSentMe"]
    text: str
    data: str

class MessageActionWebViewDataSent(TypedDict, total=False):
    _: Literal["messageActionWebViewDataSent"]
    text: str

class MessageActionGiftPremium(TypedDict, total=False):
    _: Literal["messageActionGiftPremium"]
    currency: str
    amount: int
    days: int
    crypto_currency: str
    crypto_amount: int
    message: dict[str, Any] | Any

class MessageActionTopicCreate(TypedDict, total=False):
    _: Literal["messageActionTopicCreate"]
    title_missing: bool
    title: str
    icon_color: int
    icon_emoji_id: int

class MessageActionTopicEdit(TypedDict, total=False):
    _: Literal["messageActionTopicEdit"]
    title: str
    icon_emoji_id: int
    closed: bool
    hidden: bool

class MessageActionSuggestProfilePhoto(TypedDict, total=False):
    _: Literal["messageActionSuggestProfilePhoto"]
    photo: dict[str, Any] | Any

class MessageActionRequestedPeer(TypedDict, total=False):
    _: Literal["messageActionRequestedPeer"]
    button_id: int
    peers: list[dict[str, Any] | Any]

class MessageActionSetChatWallPaper(TypedDict, total=False):
    _: Literal["messageActionSetChatWallPaper"]
    same: bool
    for_both: bool
    wallpaper: dict[str, Any] | Any

class MessageActionGiftCode(TypedDict, total=False):
    _: Literal["messageActionGiftCode"]
    via_giveaway: bool
    unclaimed: bool
    boost_peer: dict[str, Any] | Any
    days: int
    slug: str
    currency: str
    amount: int
    crypto_currency: str
    crypto_amount: int
    message: dict[str, Any] | Any

class MessageActionGiveawayLaunch(TypedDict, total=False):
    _: Literal["messageActionGiveawayLaunch"]
    stars: int

class MessageActionGiveawayResults(TypedDict, total=False):
    _: Literal["messageActionGiveawayResults"]
    stars: bool
    winners_count: int
    unclaimed_count: int

class MessageActionBoostApply(TypedDict, total=False):
    _: Literal["messageActionBoostApply"]
    boosts: int

class MessageActionRequestedPeerSentMe(TypedDict, total=False):
    _: Literal["messageActionRequestedPeerSentMe"]
    button_id: int
    peers: list[dict[str, Any] | Any]

class MessageActionPaymentRefunded(TypedDict, total=False):
    _: Literal["messageActionPaymentRefunded"]
    peer: dict[str, Any] | Any
    currency: str
    total_amount: int
    payload: bytes
    charge: dict[str, Any] | Any

class MessageActionGiftStars(TypedDict, total=False):
    _: Literal["messageActionGiftStars"]
    currency: str
    amount: int
    stars: int
    crypto_currency: str
    crypto_amount: int
    transaction_id: str

class MessageActionPrizeStars(TypedDict, total=False):
    _: Literal["messageActionPrizeStars"]
    unclaimed: bool
    stars: int
    transaction_id: str
    boost_peer: dict[str, Any] | Any
    giveaway_msg_id: int

class MessageActionStarGift(TypedDict, total=False):
    _: Literal["messageActionStarGift"]
    name_hidden: bool
    saved: bool
    converted: bool
    upgraded: bool
    refunded: bool
    can_upgrade: bool
    prepaid_upgrade: bool
    upgrade_separate: bool
    auction_acquired: bool
    gift: dict[str, Any] | Any
    message: dict[str, Any] | Any
    convert_stars: int
    upgrade_msg_id: int
    upgrade_stars: int
    from_id: dict[str, Any] | Any
    peer: dict[str, Any] | Any
    saved_id: int
    prepaid_upgrade_hash: str
    gift_msg_id: int
    to_id: dict[str, Any] | Any
    gift_num: int

class MessageActionStarGiftUnique(TypedDict, total=False):
    _: Literal["messageActionStarGiftUnique"]
    upgrade: bool
    transferred: bool
    saved: bool
    refunded: bool
    prepaid_upgrade: bool
    assigned: bool
    from_offer: bool
    craft: bool
    name_hidden: bool
    gift: dict[str, Any] | Any
    can_export_at: int
    transfer_stars: int
    from_id: dict[str, Any] | Any
    peer: dict[str, Any] | Any
    saved_id: int
    resale_amount: dict[str, Any] | Any
    can_transfer_at: int
    can_resell_at: int
    drop_original_details_stars: int
    can_craft_at: int
    message: dict[str, Any] | Any

class MessageActionPaidMessagesRefunded(TypedDict, total=False):
    _: Literal["messageActionPaidMessagesRefunded"]
    count: int
    stars: int

class MessageActionPaidMessagesPrice(TypedDict, total=False):
    _: Literal["messageActionPaidMessagesPrice"]
    broadcast_messages_allowed: bool
    stars: int

class MessageActionConferenceCall(TypedDict, total=False):
    _: Literal["messageActionConferenceCall"]
    missed: bool
    active: bool
    video: bool
    call_id: int
    duration: int
    other_participants: list[dict[str, Any] | Any]

class MessageActionTodoCompletions(TypedDict, total=False):
    _: Literal["messageActionTodoCompletions"]
    completed: list[int]
    incompleted: list[int]

class MessageActionTodoAppendTasks(TypedDict, total=False):
    _: Literal["messageActionTodoAppendTasks"]
    list: list[dict[str, Any] | Any]

class MessageActionSuggestedPostApproval(TypedDict, total=False):
    _: Literal["messageActionSuggestedPostApproval"]
    rejected: bool
    balance_too_low: bool
    reject_comment: str
    schedule_date: int
    price: dict[str, Any] | Any

class MessageActionSuggestedPostSuccess(TypedDict, total=False):
    _: Literal["messageActionSuggestedPostSuccess"]
    price: dict[str, Any] | Any

class MessageActionSuggestedPostRefund(TypedDict, total=False):
    _: Literal["messageActionSuggestedPostRefund"]
    payer_initiated: bool

class MessageActionGiftTon(TypedDict, total=False):
    _: Literal["messageActionGiftTon"]
    currency: str
    amount: int
    crypto_currency: str
    crypto_amount: int
    transaction_id: str

class MessageActionSuggestBirthday(TypedDict, total=False):
    _: Literal["messageActionSuggestBirthday"]
    birthday: dict[str, Any] | Any

class MessageActionStarGiftPurchaseOffer(TypedDict, total=False):
    _: Literal["messageActionStarGiftPurchaseOffer"]
    accepted: bool
    declined: bool
    gift: dict[str, Any] | Any
    price: dict[str, Any] | Any
    expires_at: int

class MessageActionStarGiftPurchaseOfferDeclined(TypedDict, total=False):
    _: Literal["messageActionStarGiftPurchaseOfferDeclined"]
    expired: bool
    gift: dict[str, Any] | Any
    price: dict[str, Any] | Any

class MessageActionNewCreatorPending(TypedDict, total=False):
    _: Literal["messageActionNewCreatorPending"]
    new_creator_id: int

class MessageActionChangeCreator(TypedDict, total=False):
    _: Literal["messageActionChangeCreator"]
    new_creator_id: int

class MessageActionNoForwardsToggle(TypedDict, total=False):
    _: Literal["messageActionNoForwardsToggle"]
    prev_value: bool
    new_value: bool

class MessageActionNoForwardsRequest(TypedDict, total=False):
    _: Literal["messageActionNoForwardsRequest"]
    expired: bool
    prev_value: bool
    new_value: bool

class MessageActionPollAppendAnswer(TypedDict, total=False):
    _: Literal["messageActionPollAppendAnswer"]
    answer: dict[str, Any] | Any

class MessageActionPollDeleteAnswer(TypedDict, total=False):
    _: Literal["messageActionPollDeleteAnswer"]
    answer: dict[str, Any] | Any

class MessageActionManagedBotCreated(TypedDict, total=False):
    _: Literal["messageActionManagedBotCreated"]
    bot_id: int

class MessageActionChangeCommunity(TypedDict, total=False):
    _: Literal["messageActionChangeCommunity"]
    community_id: int

class MessageActionChatJoinedViaCommunity(TypedDict, total=False):
    _: Literal["messageActionChatJoinedViaCommunity"]
    community_id: int

class MessageActionGramTransfer(TypedDict, total=False):
    _: Literal["messageActionGramTransfer"]
    comment_encrypted: bool
    amount: int
    peer_address: str
    transaction_id: str
    comment: str
    onramp_provider_name: str

class MessageActionWalletTonConnectRequest(TypedDict, total=False):
    _: Literal["messageActionWalletTonConnectRequest"]
    accepted: bool
    declined: bool
    session_id: int
    expires: int
    topic: str
    trace_id: str
    dapp_name: str

class MessageActionNoPaidMessagesTokenUsed(TypedDict, total=False):
    _: Literal["messageActionNoPaidMessagesTokenUsed"]

class MessageActionStarGiftOnchainOffer(TypedDict, total=False):
    _: Literal["messageActionStarGiftOnchainOffer"]
    accepted: bool
    declined: bool
    cancelled: bool
    expired: bool
    settled: bool
    buyer: bool
    cancelling: bool
    offer_id: int
    gift: dict[str, Any] | Any
    amount: int
    fee_bps: int
    expires_at: int
    offer_address: str
    buyer_refund: int
    fine: int

class MessageActionBotInvite(TypedDict, total=False):
    _: Literal["messageActionBotInvite"]
    inviter_id: int

class Dialog(TypedDict, total=False):
    _: Literal["dialog"]
    pinned: bool
    unread_mark: bool
    view_forum_as_messages: bool
    spam: bool
    peer: dict[str, Any] | Any
    top_message: int
    read_inbox_max_id: int
    read_outbox_max_id: int
    unread_count: int
    unread_mentions_count: int
    unread_reactions_count: int
    unread_poll_votes_count: int
    notify_settings: dict[str, Any] | Any
    pts: int
    draft: dict[str, Any] | Any
    folder_id: int
    ttl_period: int

class DialogFolder(TypedDict, total=False):
    _: Literal["dialogFolder"]
    pinned: bool
    folder: dict[str, Any] | Any
    peer: dict[str, Any] | Any
    top_message: int
    unread_muted_peers_count: int
    unread_unmuted_peers_count: int
    unread_muted_messages_count: int
    unread_unmuted_messages_count: int

class DialogCommunity(TypedDict, total=False):
    _: Literal["dialogCommunity"]
    pinned: bool
    community_id: int
    notify_settings: dict[str, Any] | Any

class PhotoEmpty(TypedDict, total=False):
    _: Literal["photoEmpty"]
    id: int

class Photo(TypedDict, total=False):
    _: Literal["photo"]
    has_stickers: bool
    id: int
    access_hash: int
    file_reference: bytes
    date: int
    sizes: list[dict[str, Any] | Any]
    video_sizes: list[dict[str, Any] | Any]
    dc_id: int

class PhotoSizeEmpty(TypedDict, total=False):
    _: Literal["photoSizeEmpty"]
    type: str

class PhotoSize(TypedDict, total=False):
    _: Literal["photoSize"]
    type: str
    w: int
    h: int
    size: int

class PhotoCachedSize(TypedDict, total=False):
    _: Literal["photoCachedSize"]
    type: str
    w: int
    h: int
    bytes: bytes

class PhotoStrippedSize(TypedDict, total=False):
    _: Literal["photoStrippedSize"]
    type: str
    bytes: bytes

class PhotoSizeProgressive(TypedDict, total=False):
    _: Literal["photoSizeProgressive"]
    type: str
    w: int
    h: int
    sizes: list[int]

class PhotoPathSize(TypedDict, total=False):
    _: Literal["photoPathSize"]
    type: str
    bytes: bytes

class GeoPointEmpty(TypedDict, total=False):
    _: Literal["geoPointEmpty"]

class GeoPoint(TypedDict, total=False):
    _: Literal["geoPoint"]
    long: float
    lat: float
    access_hash: int
    accuracy_radius: int

class AuthSentCode(TypedDict, total=False):
    _: Literal["auth.sentCode"]
    type: dict[str, Any] | Any
    phone_code_hash: str
    next_type: dict[str, Any] | Any
    timeout: int

class AuthSentCodeSuccess(TypedDict, total=False):
    _: Literal["auth.sentCodeSuccess"]
    authorization: dict[str, Any] | Any

class AuthSentCodePaymentRequired(TypedDict, total=False):
    _: Literal["auth.sentCodePaymentRequired"]
    store_product: str
    phone_code_hash: str
    support_email_address: str
    support_email_subject: str
    premium_days: int
    currency: str
    amount: int

class AuthAuthorization(TypedDict, total=False):
    _: Literal["auth.authorization"]
    setup_password_required: bool
    otherwise_relogin_days: int
    tmp_sessions: int
    future_auth_token: bytes
    user: dict[str, Any] | Any

class AuthAuthorizationSignUpRequired(TypedDict, total=False):
    _: Literal["auth.authorizationSignUpRequired"]
    terms_of_service: dict[str, Any] | Any

class AuthExportedAuthorization(TypedDict, total=False):
    _: Literal["auth.exportedAuthorization"]
    id: int
    bytes: bytes

class InputNotifyPeer(TypedDict, total=False):
    _: Literal["inputNotifyPeer"]
    peer: dict[str, Any] | Any

class InputNotifyUsers(TypedDict, total=False):
    _: Literal["inputNotifyUsers"]

class InputNotifyChats(TypedDict, total=False):
    _: Literal["inputNotifyChats"]

class InputNotifyBroadcasts(TypedDict, total=False):
    _: Literal["inputNotifyBroadcasts"]

class InputNotifyForumTopic(TypedDict, total=False):
    _: Literal["inputNotifyForumTopic"]
    peer: dict[str, Any] | Any
    top_msg_id: int

class InputNotifyCommunity(TypedDict, total=False):
    _: Literal["inputNotifyCommunity"]
    community: dict[str, Any] | Any

class InputPeerNotifySettings(TypedDict, total=False):
    _: Literal["inputPeerNotifySettings"]
    show_previews: bool
    silent: bool
    mute_until: int
    sound: dict[str, Any] | Any
    stories_muted: bool
    stories_hide_sender: bool
    stories_sound: dict[str, Any] | Any

class PeerNotifySettings(TypedDict, total=False):
    _: Literal["peerNotifySettings"]
    show_previews: bool
    silent: bool
    mute_until: int
    ios_sound: dict[str, Any] | Any
    android_sound: dict[str, Any] | Any
    other_sound: dict[str, Any] | Any
    stories_muted: bool
    stories_hide_sender: bool
    stories_ios_sound: dict[str, Any] | Any
    stories_android_sound: dict[str, Any] | Any
    stories_other_sound: dict[str, Any] | Any

class PeerSettings(TypedDict, total=False):
    _: Literal["peerSettings"]
    report_spam: bool
    add_contact: bool
    block_contact: bool
    share_contact: bool
    need_contacts_exception: bool
    report_geo: bool
    autoarchived: bool
    invite_members: bool
    request_chat_broadcast: bool
    business_bot_paused: bool
    business_bot_can_reply: bool
    spam: bool
    geo_distance: int
    request_chat_title: str
    request_chat_date: int
    business_bot_id: int
    business_bot_manage_url: str
    charge_paid_message_stars: int
    registration_month: str
    phone_country: str
    name_change_date: int
    photo_change_date: int
    bot_inviter_id: int
    bot_owner_id: int

class WallPaper(TypedDict, total=False):
    _: Literal["wallPaper"]
    id: int
    creator: bool
    default: bool
    pattern: bool
    dark: bool
    access_hash: int
    slug: str
    document: dict[str, Any] | Any
    settings: dict[str, Any] | Any

class WallPaperNoFile(TypedDict, total=False):
    _: Literal["wallPaperNoFile"]
    id: int
    default: bool
    dark: bool
    settings: dict[str, Any] | Any

class InputReportReasonSpam(TypedDict, total=False):
    _: Literal["inputReportReasonSpam"]

class InputReportReasonViolence(TypedDict, total=False):
    _: Literal["inputReportReasonViolence"]

class InputReportReasonPornography(TypedDict, total=False):
    _: Literal["inputReportReasonPornography"]

class InputReportReasonChildAbuse(TypedDict, total=False):
    _: Literal["inputReportReasonChildAbuse"]

class InputReportReasonOther(TypedDict, total=False):
    _: Literal["inputReportReasonOther"]

class InputReportReasonCopyright(TypedDict, total=False):
    _: Literal["inputReportReasonCopyright"]

class InputReportReasonGeoIrrelevant(TypedDict, total=False):
    _: Literal["inputReportReasonGeoIrrelevant"]

class InputReportReasonFake(TypedDict, total=False):
    _: Literal["inputReportReasonFake"]

class InputReportReasonIllegalDrugs(TypedDict, total=False):
    _: Literal["inputReportReasonIllegalDrugs"]

class InputReportReasonPersonalDetails(TypedDict, total=False):
    _: Literal["inputReportReasonPersonalDetails"]

class UserFull(TypedDict, total=False):
    _: Literal["userFull"]
    blocked: bool
    phone_calls_available: bool
    phone_calls_private: bool
    can_pin_message: bool
    has_scheduled: bool
    video_calls_available: bool
    voice_messages_forbidden: bool
    translations_disabled: bool
    stories_pinned_available: bool
    blocked_my_stories_from: bool
    wallpaper_overridden: bool
    contact_require_premium: bool
    read_dates_private: bool
    sponsored_enabled: bool
    can_view_revenue: bool
    bot_can_manage_emoji_status: bool
    display_gifts_button: bool
    noforwards_my_enabled: bool
    noforwards_peer_enabled: bool
    unofficial_security_risk: bool
    id: int
    about: str
    settings: dict[str, Any] | Any
    personal_photo: dict[str, Any] | Any
    profile_photo: dict[str, Any] | Any
    fallback_photo: dict[str, Any] | Any
    notify_settings: dict[str, Any] | Any
    bot_info: dict[str, Any] | Any
    pinned_msg_id: int
    common_chats_count: int
    folder_id: int
    ttl_period: int
    theme: dict[str, Any] | Any
    private_forward_name: str
    bot_group_admin_rights: dict[str, Any] | Any
    bot_broadcast_admin_rights: dict[str, Any] | Any
    wallpaper: dict[str, Any] | Any
    stories: dict[str, Any] | Any
    business_work_hours: dict[str, Any] | Any
    business_location: dict[str, Any] | Any
    business_greeting_message: dict[str, Any] | Any
    business_away_message: dict[str, Any] | Any
    business_intro: dict[str, Any] | Any
    birthday: dict[str, Any] | Any
    personal_channel_id: int
    personal_channel_message: int
    stargifts_count: int
    starref_program: dict[str, Any] | Any
    bot_verification: dict[str, Any] | Any
    send_paid_messages_stars: int
    disallowed_gifts: dict[str, Any] | Any
    stars_rating: dict[str, Any] | Any
    stars_my_pending_rating: dict[str, Any] | Any
    stars_my_pending_rating_date: int
    main_tab: dict[str, Any] | Any
    saved_music: dict[str, Any] | Any
    note: dict[str, Any] | Any
    bot_manager_id: int
    wallet_card: dict[str, Any] | Any
    share_theme: dict[str, Any] | Any
    bot_profile_widget: dict[str, Any] | Any

class Contact(TypedDict, total=False):
    _: Literal["contact"]
    user_id: int
    mutual: bool

class ImportedContact(TypedDict, total=False):
    _: Literal["importedContact"]
    user_id: int
    client_id: int

class ContactStatus(TypedDict, total=False):
    _: Literal["contactStatus"]
    user_id: int
    status: dict[str, Any] | Any

class ContactsContactsNotModified(TypedDict, total=False):
    _: Literal["contacts.contactsNotModified"]

class ContactsContacts(TypedDict, total=False):
    _: Literal["contacts.contacts"]
    contacts: list[dict[str, Any] | Any]
    saved_count: int
    users: list[dict[str, Any] | Any]

class ContactsImportedContacts(TypedDict, total=False):
    _: Literal["contacts.importedContacts"]
    imported: list[dict[str, Any] | Any]
    popular_invites: list[dict[str, Any] | Any]
    retry_contacts: list[int]
    users: list[dict[str, Any] | Any]

class ContactsBlocked(TypedDict, total=False):
    _: Literal["contacts.blocked"]
    blocked: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ContactsBlockedSlice(TypedDict, total=False):
    _: Literal["contacts.blockedSlice"]
    count: int
    blocked: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesDialogs(TypedDict, total=False):
    _: Literal["messages.dialogs"]
    topics: list[dict[str, Any] | Any]
    dialogs: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesDialogsSlice(TypedDict, total=False):
    _: Literal["messages.dialogsSlice"]
    count: int
    topics: list[dict[str, Any] | Any]
    dialogs: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesDialogsNotModified(TypedDict, total=False):
    _: Literal["messages.dialogsNotModified"]
    count: int

class MessagesMessages(TypedDict, total=False):
    _: Literal["messages.messages"]
    messages: list[dict[str, Any] | Any]
    topics: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesMessagesSlice(TypedDict, total=False):
    _: Literal["messages.messagesSlice"]
    inexact: bool
    count: int
    next_rate: int
    offset_id_offset: int
    search_flood: dict[str, Any] | Any
    messages: list[dict[str, Any] | Any]
    topics: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesChannelMessages(TypedDict, total=False):
    _: Literal["messages.channelMessages"]
    inexact: bool
    pts: int
    count: int
    offset_id_offset: int
    messages: list[dict[str, Any] | Any]
    topics: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesMessagesNotModified(TypedDict, total=False):
    _: Literal["messages.messagesNotModified"]
    count: int

class MessagesChats(TypedDict, total=False):
    _: Literal["messages.chats"]
    chats: list[dict[str, Any] | Any]

class MessagesChatsSlice(TypedDict, total=False):
    _: Literal["messages.chatsSlice"]
    count: int
    chats: list[dict[str, Any] | Any]

class MessagesChatFull(TypedDict, total=False):
    _: Literal["messages.chatFull"]
    full_chat: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesAffectedHistory(TypedDict, total=False):
    _: Literal["messages.affectedHistory"]
    pts: int
    pts_count: int
    offset: int

class InputMessagesFilterEmpty(TypedDict, total=False):
    _: Literal["inputMessagesFilterEmpty"]

class InputMessagesFilterPhotos(TypedDict, total=False):
    _: Literal["inputMessagesFilterPhotos"]

class InputMessagesFilterVideo(TypedDict, total=False):
    _: Literal["inputMessagesFilterVideo"]

class InputMessagesFilterPhotoVideo(TypedDict, total=False):
    _: Literal["inputMessagesFilterPhotoVideo"]

class InputMessagesFilterDocument(TypedDict, total=False):
    _: Literal["inputMessagesFilterDocument"]

class InputMessagesFilterUrl(TypedDict, total=False):
    _: Literal["inputMessagesFilterUrl"]

class InputMessagesFilterGif(TypedDict, total=False):
    _: Literal["inputMessagesFilterGif"]

class InputMessagesFilterVoice(TypedDict, total=False):
    _: Literal["inputMessagesFilterVoice"]

class InputMessagesFilterMusic(TypedDict, total=False):
    _: Literal["inputMessagesFilterMusic"]

class InputMessagesFilterChatPhotos(TypedDict, total=False):
    _: Literal["inputMessagesFilterChatPhotos"]

class InputMessagesFilterPhoneCalls(TypedDict, total=False):
    _: Literal["inputMessagesFilterPhoneCalls"]
    missed: bool

class InputMessagesFilterRoundVoice(TypedDict, total=False):
    _: Literal["inputMessagesFilterRoundVoice"]

class InputMessagesFilterRoundVideo(TypedDict, total=False):
    _: Literal["inputMessagesFilterRoundVideo"]

class InputMessagesFilterMyMentions(TypedDict, total=False):
    _: Literal["inputMessagesFilterMyMentions"]

class InputMessagesFilterGeo(TypedDict, total=False):
    _: Literal["inputMessagesFilterGeo"]

class InputMessagesFilterContacts(TypedDict, total=False):
    _: Literal["inputMessagesFilterContacts"]

class InputMessagesFilterPinned(TypedDict, total=False):
    _: Literal["inputMessagesFilterPinned"]

class InputMessagesFilterPoll(TypedDict, total=False):
    _: Literal["inputMessagesFilterPoll"]

class UpdateNewMessage(TypedDict, total=False):
    _: Literal["updateNewMessage"]
    message: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateMessageID(TypedDict, total=False):
    _: Literal["updateMessageID"]
    id: int
    random_id: int

class UpdateDeleteMessages(TypedDict, total=False):
    _: Literal["updateDeleteMessages"]
    messages: list[int]
    pts: int
    pts_count: int

class UpdateUserTyping(TypedDict, total=False):
    _: Literal["updateUserTyping"]
    user_id: int
    top_msg_id: int
    action: dict[str, Any] | Any

class UpdateChatUserTyping(TypedDict, total=False):
    _: Literal["updateChatUserTyping"]
    chat_id: int
    from_id: dict[str, Any] | Any
    action: dict[str, Any] | Any

class UpdateChatParticipants(TypedDict, total=False):
    _: Literal["updateChatParticipants"]
    participants: dict[str, Any] | Any

class UpdateUserStatus(TypedDict, total=False):
    _: Literal["updateUserStatus"]
    user_id: int
    status: dict[str, Any] | Any

class UpdateUserName(TypedDict, total=False):
    _: Literal["updateUserName"]
    user_id: int
    first_name: str
    last_name: str
    usernames: list[dict[str, Any] | Any]

class UpdateNewAuthorization(TypedDict, total=False):
    _: Literal["updateNewAuthorization"]
    unconfirmed: bool
    hash: int
    date: int
    device: str
    location: str

class UpdateNewEncryptedMessage(TypedDict, total=False):
    _: Literal["updateNewEncryptedMessage"]
    message: dict[str, Any] | Any
    qts: int

class UpdateEncryptedChatTyping(TypedDict, total=False):
    _: Literal["updateEncryptedChatTyping"]
    chat_id: int

class UpdateEncryption(TypedDict, total=False):
    _: Literal["updateEncryption"]
    chat: dict[str, Any] | Any
    date: int

class UpdateEncryptedMessagesRead(TypedDict, total=False):
    _: Literal["updateEncryptedMessagesRead"]
    chat_id: int
    max_date: int
    date: int

class UpdateChatParticipantAdd(TypedDict, total=False):
    _: Literal["updateChatParticipantAdd"]
    chat_id: int
    user_id: int
    inviter_id: int
    date: int
    version: int

class UpdateChatParticipantDelete(TypedDict, total=False):
    _: Literal["updateChatParticipantDelete"]
    chat_id: int
    user_id: int
    version: int

class UpdateDcOptions(TypedDict, total=False):
    _: Literal["updateDcOptions"]
    dc_options: list[dict[str, Any] | Any]

class UpdateNotifySettings(TypedDict, total=False):
    _: Literal["updateNotifySettings"]
    peer: dict[str, Any] | Any
    notify_settings: dict[str, Any] | Any

class UpdateServiceNotification(TypedDict, total=False):
    _: Literal["updateServiceNotification"]
    popup: bool
    invert_media: bool
    inbox_date: int
    type: str
    message: str
    media: dict[str, Any] | Any
    entities: list[dict[str, Any] | Any]

class UpdatePrivacy(TypedDict, total=False):
    _: Literal["updatePrivacy"]
    key: dict[str, Any] | Any
    rules: list[dict[str, Any] | Any]

class UpdateUserPhone(TypedDict, total=False):
    _: Literal["updateUserPhone"]
    user_id: int
    phone: str

class UpdateReadHistoryInbox(TypedDict, total=False):
    _: Literal["updateReadHistoryInbox"]
    folder_id: int
    peer: dict[str, Any] | Any
    top_msg_id: int
    max_id: int
    still_unread_count: int
    pts: int
    pts_count: int

class UpdateReadHistoryOutbox(TypedDict, total=False):
    _: Literal["updateReadHistoryOutbox"]
    peer: dict[str, Any] | Any
    max_id: int
    pts: int
    pts_count: int

class UpdateWebPage(TypedDict, total=False):
    _: Literal["updateWebPage"]
    webpage: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateReadMessagesContents(TypedDict, total=False):
    _: Literal["updateReadMessagesContents"]
    messages: list[int]
    pts: int
    pts_count: int
    date: int

class UpdateChannelTooLong(TypedDict, total=False):
    _: Literal["updateChannelTooLong"]
    channel_id: int
    pts: int
    last_msg_id: int
    last_msg_date: int

class UpdateChannel(TypedDict, total=False):
    _: Literal["updateChannel"]
    channel_id: int

class UpdateNewChannelMessage(TypedDict, total=False):
    _: Literal["updateNewChannelMessage"]
    message: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateReadChannelInbox(TypedDict, total=False):
    _: Literal["updateReadChannelInbox"]
    folder_id: int
    channel_id: int
    max_id: int
    still_unread_count: int
    pts: int

class UpdateDeleteChannelMessages(TypedDict, total=False):
    _: Literal["updateDeleteChannelMessages"]
    channel_id: int
    messages: list[int]
    pts: int
    pts_count: int

class UpdateChannelMessageViews(TypedDict, total=False):
    _: Literal["updateChannelMessageViews"]
    channel_id: int
    id: int
    views: int

class UpdateChatParticipantAdmin(TypedDict, total=False):
    _: Literal["updateChatParticipantAdmin"]
    chat_id: int
    user_id: int
    is_admin: bool
    version: int

class UpdateNewStickerSet(TypedDict, total=False):
    _: Literal["updateNewStickerSet"]
    stickerset: dict[str, Any] | Any

class UpdateStickerSetsOrder(TypedDict, total=False):
    _: Literal["updateStickerSetsOrder"]
    masks: bool
    emojis: bool
    order: list[int]

class UpdateStickerSets(TypedDict, total=False):
    _: Literal["updateStickerSets"]
    masks: bool
    emojis: bool

class UpdateSavedGifs(TypedDict, total=False):
    _: Literal["updateSavedGifs"]

class UpdateBotInlineQuery(TypedDict, total=False):
    _: Literal["updateBotInlineQuery"]
    query_id: int
    user_id: int
    query: str
    geo: dict[str, Any] | Any
    peer_type: dict[str, Any] | Any
    offset: str

class UpdateBotInlineSend(TypedDict, total=False):
    _: Literal["updateBotInlineSend"]
    user_id: int
    query: str
    geo: dict[str, Any] | Any
    id: str
    msg_id: dict[str, Any] | Any

class UpdateEditChannelMessage(TypedDict, total=False):
    _: Literal["updateEditChannelMessage"]
    message: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateBotCallbackQuery(TypedDict, total=False):
    _: Literal["updateBotCallbackQuery"]
    query_id: int
    user_id: int
    peer: dict[str, Any] | Any
    msg_id: int
    chat_instance: int
    data: bytes
    game_short_name: str

class UpdateEditMessage(TypedDict, total=False):
    _: Literal["updateEditMessage"]
    message: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateInlineBotCallbackQuery(TypedDict, total=False):
    _: Literal["updateInlineBotCallbackQuery"]
    query_id: int
    user_id: int
    msg_id: dict[str, Any] | Any
    chat_instance: int
    data: bytes
    game_short_name: str

class UpdateReadChannelOutbox(TypedDict, total=False):
    _: Literal["updateReadChannelOutbox"]
    channel_id: int
    max_id: int

class UpdateDraftMessage(TypedDict, total=False):
    _: Literal["updateDraftMessage"]
    peer: dict[str, Any] | Any
    top_msg_id: int
    saved_peer_id: dict[str, Any] | Any
    draft: dict[str, Any] | Any

class UpdateReadFeaturedStickers(TypedDict, total=False):
    _: Literal["updateReadFeaturedStickers"]

class UpdateRecentStickers(TypedDict, total=False):
    _: Literal["updateRecentStickers"]

class UpdateConfig(TypedDict, total=False):
    _: Literal["updateConfig"]

class UpdatePtsChanged(TypedDict, total=False):
    _: Literal["updatePtsChanged"]

class UpdateChannelWebPage(TypedDict, total=False):
    _: Literal["updateChannelWebPage"]
    channel_id: int
    webpage: dict[str, Any] | Any
    pts: int
    pts_count: int

class UpdateDialogPinned(TypedDict, total=False):
    _: Literal["updateDialogPinned"]
    pinned: bool
    folder_id: int
    peer: dict[str, Any] | Any

class UpdatePinnedDialogs(TypedDict, total=False):
    _: Literal["updatePinnedDialogs"]
    folder_id: int
    order: list[dict[str, Any] | Any]

class UpdateBotWebhookJSON(TypedDict, total=False):
    _: Literal["updateBotWebhookJSON"]
    data: dict[str, Any] | Any

class UpdateBotWebhookJSONQuery(TypedDict, total=False):
    _: Literal["updateBotWebhookJSONQuery"]
    query_id: int
    data: dict[str, Any] | Any
    timeout: int

class UpdateBotShippingQuery(TypedDict, total=False):
    _: Literal["updateBotShippingQuery"]
    query_id: int
    user_id: int
    payload: bytes
    shipping_address: dict[str, Any] | Any

class UpdateBotPrecheckoutQuery(TypedDict, total=False):
    _: Literal["updateBotPrecheckoutQuery"]
    query_id: int
    user_id: int
    payload: bytes
    info: dict[str, Any] | Any
    shipping_option_id: str
    currency: str
    total_amount: int

class UpdatePhoneCall(TypedDict, total=False):
    _: Literal["updatePhoneCall"]
    phone_call: dict[str, Any] | Any

class UpdateLangPackTooLong(TypedDict, total=False):
    _: Literal["updateLangPackTooLong"]
    lang_code: str

class UpdateLangPack(TypedDict, total=False):
    _: Literal["updateLangPack"]
    difference: dict[str, Any] | Any

class UpdateFavedStickers(TypedDict, total=False):
    _: Literal["updateFavedStickers"]

class UpdateChannelReadMessagesContents(TypedDict, total=False):
    _: Literal["updateChannelReadMessagesContents"]
    channel_id: int
    top_msg_id: int
    saved_peer_id: dict[str, Any] | Any
    messages: list[int]

class UpdateContactsReset(TypedDict, total=False):
    _: Literal["updateContactsReset"]

class UpdateChannelAvailableMessages(TypedDict, total=False):
    _: Literal["updateChannelAvailableMessages"]
    channel_id: int
    available_min_id: int

class UpdateDialogUnreadMark(TypedDict, total=False):
    _: Literal["updateDialogUnreadMark"]
    unread: bool
    peer: dict[str, Any] | Any
    saved_peer_id: dict[str, Any] | Any

class UpdateMessagePoll(TypedDict, total=False):
    _: Literal["updateMessagePoll"]
    peer: dict[str, Any] | Any
    msg_id: int
    top_msg_id: int
    poll_id: int
    poll: dict[str, Any] | Any
    results: dict[str, Any] | Any

class UpdateChatDefaultBannedRights(TypedDict, total=False):
    _: Literal["updateChatDefaultBannedRights"]
    peer: dict[str, Any] | Any
    default_banned_rights: dict[str, Any] | Any
    version: int

class UpdateFolderPeers(TypedDict, total=False):
    _: Literal["updateFolderPeers"]
    folder_peers: list[dict[str, Any] | Any]
    pts: int
    pts_count: int

class UpdatePeerSettings(TypedDict, total=False):
    _: Literal["updatePeerSettings"]
    peer: dict[str, Any] | Any
    settings: dict[str, Any] | Any

class UpdatePeerLocated(TypedDict, total=False):
    _: Literal["updatePeerLocated"]
    peers: list[dict[str, Any] | Any]

class UpdateNewScheduledMessage(TypedDict, total=False):
    _: Literal["updateNewScheduledMessage"]
    message: dict[str, Any] | Any

class UpdateDeleteScheduledMessages(TypedDict, total=False):
    _: Literal["updateDeleteScheduledMessages"]
    peer: dict[str, Any] | Any
    messages: list[int]
    sent_messages: list[int]

class UpdateTheme(TypedDict, total=False):
    _: Literal["updateTheme"]
    theme: dict[str, Any] | Any

class UpdateGeoLiveViewed(TypedDict, total=False):
    _: Literal["updateGeoLiveViewed"]
    peer: dict[str, Any] | Any
    msg_id: int

class UpdateLoginToken(TypedDict, total=False):
    _: Literal["updateLoginToken"]

class UpdateMessagePollVote(TypedDict, total=False):
    _: Literal["updateMessagePollVote"]
    poll_id: int
    peer: dict[str, Any] | Any
    options: list[bytes]
    positions: list[int]
    qts: int

class UpdateDialogFilter(TypedDict, total=False):
    _: Literal["updateDialogFilter"]
    id: int
    filter: dict[str, Any] | Any

class UpdateDialogFilterOrder(TypedDict, total=False):
    _: Literal["updateDialogFilterOrder"]
    order: list[int]

class UpdateDialogFilters(TypedDict, total=False):
    _: Literal["updateDialogFilters"]

class UpdatePhoneCallSignalingData(TypedDict, total=False):
    _: Literal["updatePhoneCallSignalingData"]
    phone_call_id: int
    data: bytes

class UpdateChannelMessageForwards(TypedDict, total=False):
    _: Literal["updateChannelMessageForwards"]
    channel_id: int
    id: int
    forwards: int

class UpdateReadChannelDiscussionInbox(TypedDict, total=False):
    _: Literal["updateReadChannelDiscussionInbox"]
    channel_id: int
    top_msg_id: int
    read_max_id: int
    broadcast_id: int
    broadcast_post: int

class UpdateReadChannelDiscussionOutbox(TypedDict, total=False):
    _: Literal["updateReadChannelDiscussionOutbox"]
    channel_id: int
    top_msg_id: int
    read_max_id: int

class UpdatePeerBlocked(TypedDict, total=False):
    _: Literal["updatePeerBlocked"]
    blocked: bool
    blocked_my_stories_from: bool
    peer_id: dict[str, Any] | Any

class UpdateChannelUserTyping(TypedDict, total=False):
    _: Literal["updateChannelUserTyping"]
    channel_id: int
    top_msg_id: int
    from_id: dict[str, Any] | Any
    action: dict[str, Any] | Any

class UpdatePinnedMessages(TypedDict, total=False):
    _: Literal["updatePinnedMessages"]
    pinned: bool
    peer: dict[str, Any] | Any
    messages: list[int]
    pts: int
    pts_count: int

class UpdatePinnedChannelMessages(TypedDict, total=False):
    _: Literal["updatePinnedChannelMessages"]
    pinned: bool
    channel_id: int
    messages: list[int]
    pts: int
    pts_count: int

class UpdateChat(TypedDict, total=False):
    _: Literal["updateChat"]
    chat_id: int

class UpdateGroupCallParticipants(TypedDict, total=False):
    _: Literal["updateGroupCallParticipants"]
    call: dict[str, Any] | Any
    participants: list[dict[str, Any] | Any]
    version: int

class UpdateGroupCall(TypedDict, total=False):
    _: Literal["updateGroupCall"]
    live_story: bool
    peer: dict[str, Any] | Any
    call: dict[str, Any] | Any

class UpdatePeerHistoryTTL(TypedDict, total=False):
    _: Literal["updatePeerHistoryTTL"]
    peer: dict[str, Any] | Any
    ttl_period: int

class UpdateChatParticipant(TypedDict, total=False):
    _: Literal["updateChatParticipant"]
    chat_id: int
    date: int
    actor_id: int
    user_id: int
    prev_participant: dict[str, Any] | Any
    new_participant: dict[str, Any] | Any
    invite: dict[str, Any] | Any
    qts: int

class UpdateChannelParticipant(TypedDict, total=False):
    _: Literal["updateChannelParticipant"]
    via_chatlist: bool
    channel_id: int
    date: int
    actor_id: int
    user_id: int
    prev_participant: dict[str, Any] | Any
    new_participant: dict[str, Any] | Any
    invite: dict[str, Any] | Any
    qts: int

class UpdateBotStopped(TypedDict, total=False):
    _: Literal["updateBotStopped"]
    user_id: int
    date: int
    stopped: bool
    qts: int

class UpdateGroupCallConnection(TypedDict, total=False):
    _: Literal["updateGroupCallConnection"]
    presentation: bool
    params: dict[str, Any] | Any

class UpdateBotCommands(TypedDict, total=False):
    _: Literal["updateBotCommands"]
    peer: dict[str, Any] | Any
    bot_id: int
    commands: list[dict[str, Any] | Any]

class UpdatePendingJoinRequests(TypedDict, total=False):
    _: Literal["updatePendingJoinRequests"]
    peer: dict[str, Any] | Any
    requests_pending: int
    recent_requesters: list[int]

class UpdateBotChatInviteRequester(TypedDict, total=False):
    _: Literal["updateBotChatInviteRequester"]
    peer: dict[str, Any] | Any
    date: int
    user_id: int
    about: str
    invite: dict[str, Any] | Any
    qts: int
    query_id: int

class UpdateMessageReactions(TypedDict, total=False):
    _: Literal["updateMessageReactions"]
    peer: dict[str, Any] | Any
    msg_id: int
    top_msg_id: int
    saved_peer_id: dict[str, Any] | Any
    reactions: dict[str, Any] | Any

class UpdateAttachMenuBots(TypedDict, total=False):
    _: Literal["updateAttachMenuBots"]

class UpdateWebViewResultSent(TypedDict, total=False):
    _: Literal["updateWebViewResultSent"]
    query_id: int

class UpdateBotMenuButton(TypedDict, total=False):
    _: Literal["updateBotMenuButton"]
    bot_id: int
    button: dict[str, Any] | Any

class UpdateSavedRingtones(TypedDict, total=False):
    _: Literal["updateSavedRingtones"]

class UpdateTranscribedAudio(TypedDict, total=False):
    _: Literal["updateTranscribedAudio"]
    pending: bool
    peer: dict[str, Any] | Any
    msg_id: int
    transcription_id: int
    text: str

class UpdateReadFeaturedEmojiStickers(TypedDict, total=False):
    _: Literal["updateReadFeaturedEmojiStickers"]

class UpdateUserEmojiStatus(TypedDict, total=False):
    _: Literal["updateUserEmojiStatus"]
    user_id: int
    emoji_status: dict[str, Any] | Any

class UpdateRecentEmojiStatuses(TypedDict, total=False):
    _: Literal["updateRecentEmojiStatuses"]

class UpdateRecentReactions(TypedDict, total=False):
    _: Literal["updateRecentReactions"]

class UpdateMoveStickerSetToTop(TypedDict, total=False):
    _: Literal["updateMoveStickerSetToTop"]
    masks: bool
    emojis: bool
    stickerset: int

class UpdateMessageExtendedMedia(TypedDict, total=False):
    _: Literal["updateMessageExtendedMedia"]
    peer: dict[str, Any] | Any
    msg_id: int
    extended_media: list[dict[str, Any] | Any]

class UpdateUser(TypedDict, total=False):
    _: Literal["updateUser"]
    user_id: int

class UpdateAutoSaveSettings(TypedDict, total=False):
    _: Literal["updateAutoSaveSettings"]

class UpdateStory(TypedDict, total=False):
    _: Literal["updateStory"]
    peer: dict[str, Any] | Any
    story: dict[str, Any] | Any

class UpdateReadStories(TypedDict, total=False):
    _: Literal["updateReadStories"]
    peer: dict[str, Any] | Any
    max_id: int

class UpdateStoryID(TypedDict, total=False):
    _: Literal["updateStoryID"]
    id: int
    random_id: int

class UpdateStoriesStealthMode(TypedDict, total=False):
    _: Literal["updateStoriesStealthMode"]
    stealth_mode: dict[str, Any] | Any

class UpdateSentStoryReaction(TypedDict, total=False):
    _: Literal["updateSentStoryReaction"]
    peer: dict[str, Any] | Any
    story_id: int
    reaction: dict[str, Any] | Any

class UpdateBotChatBoost(TypedDict, total=False):
    _: Literal["updateBotChatBoost"]
    peer: dict[str, Any] | Any
    boost: dict[str, Any] | Any
    qts: int

class UpdateChannelViewForumAsMessages(TypedDict, total=False):
    _: Literal["updateChannelViewForumAsMessages"]
    channel_id: int
    enabled: bool

class UpdatePeerWallpaper(TypedDict, total=False):
    _: Literal["updatePeerWallpaper"]
    wallpaper_overridden: bool
    peer: dict[str, Any] | Any
    wallpaper: dict[str, Any] | Any

class UpdateBotMessageReaction(TypedDict, total=False):
    _: Literal["updateBotMessageReaction"]
    peer: dict[str, Any] | Any
    msg_id: int
    date: int
    actor: dict[str, Any] | Any
    old_reactions: list[dict[str, Any] | Any]
    new_reactions: list[dict[str, Any] | Any]
    qts: int

class UpdateBotMessageReactions(TypedDict, total=False):
    _: Literal["updateBotMessageReactions"]
    peer: dict[str, Any] | Any
    msg_id: int
    date: int
    reactions: list[dict[str, Any] | Any]
    qts: int

class UpdateSavedDialogPinned(TypedDict, total=False):
    _: Literal["updateSavedDialogPinned"]
    pinned: bool
    peer: dict[str, Any] | Any

class UpdatePinnedSavedDialogs(TypedDict, total=False):
    _: Literal["updatePinnedSavedDialogs"]
    order: list[dict[str, Any] | Any]

class UpdateSavedReactionTags(TypedDict, total=False):
    _: Literal["updateSavedReactionTags"]

class UpdateSmsJob(TypedDict, total=False):
    _: Literal["updateSmsJob"]
    job_id: str

class UpdateQuickReplies(TypedDict, total=False):
    _: Literal["updateQuickReplies"]
    quick_replies: list[dict[str, Any] | Any]

class UpdateNewQuickReply(TypedDict, total=False):
    _: Literal["updateNewQuickReply"]
    quick_reply: dict[str, Any] | Any

class UpdateDeleteQuickReply(TypedDict, total=False):
    _: Literal["updateDeleteQuickReply"]
    shortcut_id: int

class UpdateQuickReplyMessage(TypedDict, total=False):
    _: Literal["updateQuickReplyMessage"]
    message: dict[str, Any] | Any

class UpdateDeleteQuickReplyMessages(TypedDict, total=False):
    _: Literal["updateDeleteQuickReplyMessages"]
    shortcut_id: int
    messages: list[int]

class UpdateBotBusinessConnect(TypedDict, total=False):
    _: Literal["updateBotBusinessConnect"]
    connection: dict[str, Any] | Any
    qts: int

class UpdateBotNewBusinessMessage(TypedDict, total=False):
    _: Literal["updateBotNewBusinessMessage"]
    connection_id: str
    message: dict[str, Any] | Any
    reply_to_message: dict[str, Any] | Any
    qts: int

class UpdateBotEditBusinessMessage(TypedDict, total=False):
    _: Literal["updateBotEditBusinessMessage"]
    connection_id: str
    message: dict[str, Any] | Any
    reply_to_message: dict[str, Any] | Any
    qts: int

class UpdateBotDeleteBusinessMessage(TypedDict, total=False):
    _: Literal["updateBotDeleteBusinessMessage"]
    connection_id: str
    peer: dict[str, Any] | Any
    messages: list[int]
    qts: int

class UpdateNewStoryReaction(TypedDict, total=False):
    _: Literal["updateNewStoryReaction"]
    story_id: int
    peer: dict[str, Any] | Any
    reaction: dict[str, Any] | Any

class UpdateStarsBalance(TypedDict, total=False):
    _: Literal["updateStarsBalance"]
    balance: dict[str, Any] | Any

class UpdateBusinessBotCallbackQuery(TypedDict, total=False):
    _: Literal["updateBusinessBotCallbackQuery"]
    query_id: int
    user_id: int
    connection_id: str
    message: dict[str, Any] | Any
    reply_to_message: dict[str, Any] | Any
    chat_instance: int
    data: bytes

class UpdateStarsRevenueStatus(TypedDict, total=False):
    _: Literal["updateStarsRevenueStatus"]
    peer: dict[str, Any] | Any
    status: dict[str, Any] | Any

class UpdateBotPurchasedPaidMedia(TypedDict, total=False):
    _: Literal["updateBotPurchasedPaidMedia"]
    user_id: int
    payload: str
    qts: int

class UpdatePaidReactionPrivacy(TypedDict, total=False):
    _: Literal["updatePaidReactionPrivacy"]
    private: dict[str, Any] | Any

class UpdateSentPhoneCode(TypedDict, total=False):
    _: Literal["updateSentPhoneCode"]
    sent_code: dict[str, Any] | Any

class UpdateGroupCallChainBlocks(TypedDict, total=False):
    _: Literal["updateGroupCallChainBlocks"]
    call: dict[str, Any] | Any
    sub_chain_id: int
    blocks: list[bytes]
    next_offset: int

class UpdateReadMonoForumInbox(TypedDict, total=False):
    _: Literal["updateReadMonoForumInbox"]
    channel_id: int
    saved_peer_id: dict[str, Any] | Any
    read_max_id: int

class UpdateReadMonoForumOutbox(TypedDict, total=False):
    _: Literal["updateReadMonoForumOutbox"]
    channel_id: int
    saved_peer_id: dict[str, Any] | Any
    read_max_id: int

class UpdateMonoForumNoPaidException(TypedDict, total=False):
    _: Literal["updateMonoForumNoPaidException"]
    exception: bool
    channel_id: int
    saved_peer_id: dict[str, Any] | Any

class UpdateGroupCallMessage(TypedDict, total=False):
    _: Literal["updateGroupCallMessage"]
    call: dict[str, Any] | Any
    message: dict[str, Any] | Any

class UpdateGroupCallEncryptedMessage(TypedDict, total=False):
    _: Literal["updateGroupCallEncryptedMessage"]
    call: dict[str, Any] | Any
    from_id: dict[str, Any] | Any
    encrypted_message: bytes

class UpdatePinnedForumTopic(TypedDict, total=False):
    _: Literal["updatePinnedForumTopic"]
    pinned: bool
    peer: dict[str, Any] | Any
    topic_id: int

class UpdatePinnedForumTopics(TypedDict, total=False):
    _: Literal["updatePinnedForumTopics"]
    peer: dict[str, Any] | Any
    order: list[int]

class UpdateDeleteGroupCallMessages(TypedDict, total=False):
    _: Literal["updateDeleteGroupCallMessages"]
    call: dict[str, Any] | Any
    messages: list[int]

class UpdateStarGiftAuctionState(TypedDict, total=False):
    _: Literal["updateStarGiftAuctionState"]
    gift_id: int
    state: dict[str, Any] | Any

class UpdateStarGiftAuctionUserState(TypedDict, total=False):
    _: Literal["updateStarGiftAuctionUserState"]
    gift_id: int
    user_state: dict[str, Any] | Any

class UpdateEmojiGameInfo(TypedDict, total=False):
    _: Literal["updateEmojiGameInfo"]
    info: dict[str, Any] | Any

class UpdateStarGiftCraftFail(TypedDict, total=False):
    _: Literal["updateStarGiftCraftFail"]

class UpdateChatParticipantRank(TypedDict, total=False):
    _: Literal["updateChatParticipantRank"]
    chat_id: int
    user_id: int
    rank: str
    version: int

class UpdateManagedBot(TypedDict, total=False):
    _: Literal["updateManagedBot"]
    user_id: int
    bot_id: int
    qts: int

class UpdateBotGuestChatQuery(TypedDict, total=False):
    _: Literal["updateBotGuestChatQuery"]
    query_id: int
    message: dict[str, Any] | Any
    reference_messages: list[dict[str, Any] | Any]
    qts: int

class UpdateAiComposeTones(TypedDict, total=False):
    _: Literal["updateAiComposeTones"]

class UpdateJoinChatWebViewDecision(TypedDict, total=False):
    _: Literal["updateJoinChatWebViewDecision"]
    peer: dict[str, Any] | Any
    query_id: int
    result: dict[str, Any] | Any

class UpdateNewBotConnection(TypedDict, total=False):
    _: Literal["updateNewBotConnection"]
    confirmed: bool
    bot_id: int
    date: int
    device: str
    location: str

class UpdateWebBrowserSettings(TypedDict, total=False):
    _: Literal["updateWebBrowserSettings"]
    open_external_browser: bool
    display_close_button: bool

class UpdateWebBrowserException(TypedDict, total=False):
    _: Literal["updateWebBrowserException"]
    delete: bool
    open_external_browser: bool
    exception: dict[str, Any] | Any

class UpdateNewEphemeralMessage(TypedDict, total=False):
    _: Literal["updateNewEphemeralMessage"]
    message: dict[str, Any] | Any

class UpdateDeleteEphemeralMessages(TypedDict, total=False):
    _: Literal["updateDeleteEphemeralMessages"]
    peer: dict[str, Any] | Any
    ids: list[int]

class UpdateEditEphemeralMessage(TypedDict, total=False):
    _: Literal["updateEditEphemeralMessage"]
    message: dict[str, Any] | Any

class UpdateEphemeralBotCallbackQuery(TypedDict, total=False):
    _: Literal["updateEphemeralBotCallbackQuery"]
    query_id: int
    user_id: int
    peer: dict[str, Any] | Any
    msg_id: int
    data: bytes
    chat_instance: int
    message: dict[str, Any] | Any

class UpdateBotStarsSubscription(TypedDict, total=False):
    _: Literal["updateBotStarsSubscription"]
    canceled: bool
    payment_failed: bool
    restored: bool
    user_id: int
    payload: bytes
    qts: int

class UpdateWalletState(TypedDict, total=False):
    _: Literal["updateWalletState"]
    state: dict[str, Any] | Any

class UpdateSentWalletTransaction(TypedDict, total=False):
    _: Literal["updateSentWalletTransaction"]
    gasless: bool
    msg_hash: str
    transaction: dict[str, Any] | Any

class UpdateWalletGaslessInfo(TypedDict, total=False):
    _: Literal["updateWalletGaslessInfo"]
    available: bool
    left: int
    reset_at: int
    min_amount: int
    relayer_address: str

class UpdateWalletTonConnectSession(TypedDict, total=False):
    _: Literal["updateWalletTonConnectSession"]
    session: dict[str, Any] | Any

class UpdateWalletTonConnectPendingDisconnect(TypedDict, total=False):
    _: Literal["updateWalletTonConnectPendingDisconnect"]
    session_ids: list[int]

class UpdateEditForumTopic(TypedDict, total=False):
    _: Literal["updateEditForumTopic"]
    peer: dict[str, Any] | Any
    topic_id: int
    title: str
    icon_emoji_id: int
    closed: bool
    hidden: bool

class UpdateBotWidgetQuery(TypedDict, total=False):
    _: Literal["updateBotWidgetQuery"]
    query_id: int
    query_type: dict[str, Any] | Any
    user_id: int
    peer: dict[str, Any] | Any
    msg_id: int
    chat_instance: int
    chat_type: str
    data: bytes
    widget_id: int
    wallet_card: dict[str, Any] | Any

class UpdateInlineBotWidgetQuery(TypedDict, total=False):
    _: Literal["updateInlineBotWidgetQuery"]
    query_id: int
    query_type: dict[str, Any] | Any
    user_id: int
    inline_message_id: dict[str, Any] | Any
    chat_instance: int
    chat_type: str
    data: bytes
    widget_id: int
    wallet_card: dict[str, Any] | Any

class UpdateBotWidgetCopyQuery(TypedDict, total=False):
    _: Literal["updateBotWidgetCopyQuery"]
    query_id: int
    query_type: dict[str, Any] | Any
    user_id: int
    data: bytes
    widget_id: int
    wallet_card: dict[str, Any] | Any

class UpdateMessageWidgetData(TypedDict, total=False):
    _: Literal["updateMessageWidgetData"]
    peer: dict[str, Any] | Any
    msg_id: int
    public_data: str
    public_data_hash: int
    chat_data: str
    pts: int
    pts_count: int

class UpdateTranscribedAudioFile(TypedDict, total=False):
    _: Literal["updateTranscribedAudioFile"]
    pending: bool
    transcription_id: int
    text: str

class UpdateBotProfileWidgetQuery(TypedDict, total=False):
    _: Literal["updateBotProfileWidgetQuery"]
    query_id: int
    query_type: dict[str, Any] | Any
    user_id: int
    data: bytes
    wallet_card: dict[str, Any] | Any

class UpdateBotProfileWidgetData(TypedDict, total=False):
    _: Literal["updateBotProfileWidgetData"]
    bot_id: int
    chat_data: str

class UpdateBotProfileWidget(TypedDict, total=False):
    _: Literal["updateBotProfileWidget"]
    bot_id: int
    widget: dict[str, Any] | Any

class UpdateReadFeed(TypedDict, total=False):
    _: Literal["updateReadFeed"]
    filter_id: int
    max_position: dict[str, Any] | Any
    unread_count: int
    unread_muted_count: int

class UpdateSimBindState(TypedDict, total=False):
    _: Literal["updateSimBindState"]
    state: dict[str, Any] | Any

class UpdateForYouSettings(TypedDict, total=False):
    _: Literal["updateForYouSettings"]
    settings: dict[str, Any] | Any

class UpdatesState(TypedDict, total=False):
    _: Literal["updates.state"]
    pts: int
    qts: int
    date: int
    seq: int
    unread_count: int

class UpdatesDifferenceEmpty(TypedDict, total=False):
    _: Literal["updates.differenceEmpty"]
    date: int
    seq: int

class UpdatesDifference(TypedDict, total=False):
    _: Literal["updates.difference"]
    topics: list[dict[str, Any] | Any]
    new_messages: list[dict[str, Any] | Any]
    new_encrypted_messages: list[dict[str, Any] | Any]
    other_updates: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    state: dict[str, Any] | Any

class UpdatesDifferenceSlice(TypedDict, total=False):
    _: Literal["updates.differenceSlice"]
    topics: list[dict[str, Any] | Any]
    new_messages: list[dict[str, Any] | Any]
    new_encrypted_messages: list[dict[str, Any] | Any]
    other_updates: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    intermediate_state: dict[str, Any] | Any

class UpdatesDifferenceTooLong(TypedDict, total=False):
    _: Literal["updates.differenceTooLong"]
    pts: int

class UpdatesTooLong(TypedDict, total=False):
    _: Literal["updatesTooLong"]

class UpdateShortMessage(TypedDict, total=False):
    _: Literal["updateShortMessage"]
    out: bool
    mentioned: bool
    media_unread: bool
    silent: bool
    id: int
    user_id: int
    message: str
    pts: int
    pts_count: int
    date: int
    fwd_from: dict[str, Any] | Any
    via_bot_id: int
    reply_to: dict[str, Any] | Any
    entities: list[dict[str, Any] | Any]
    ttl_period: int

class UpdateShortChatMessage(TypedDict, total=False):
    _: Literal["updateShortChatMessage"]
    out: bool
    mentioned: bool
    media_unread: bool
    silent: bool
    id: int
    from_id: int
    chat_id: int
    message: str
    pts: int
    pts_count: int
    date: int
    fwd_from: dict[str, Any] | Any
    via_bot_id: int
    reply_to: dict[str, Any] | Any
    entities: list[dict[str, Any] | Any]
    ttl_period: int

class UpdateShort(TypedDict, total=False):
    _: Literal["updateShort"]
    update: dict[str, Any] | Any
    date: int

class UpdatesCombined(TypedDict, total=False):
    _: Literal["updatesCombined"]
    updates: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    date: int
    seq_start: int
    seq: int

class Updates(TypedDict, total=False):
    _: Literal["updates"]
    updates: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    date: int
    seq: int

class UpdateShortSentMessage(TypedDict, total=False):
    _: Literal["updateShortSentMessage"]
    out: bool
    id: int
    pts: int
    pts_count: int
    date: int
    media: dict[str, Any] | Any
    entities: list[dict[str, Any] | Any]
    ttl_period: int

class PhotosPhotos(TypedDict, total=False):
    _: Literal["photos.photos"]
    photos: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PhotosPhotosSlice(TypedDict, total=False):
    _: Literal["photos.photosSlice"]
    count: int
    photos: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PhotosPhoto(TypedDict, total=False):
    _: Literal["photos.photo"]
    photo: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class UploadFile(TypedDict, total=False):
    _: Literal["upload.file"]
    type: dict[str, Any] | Any
    mtime: int
    bytes: bytes

class UploadFileCdnRedirect(TypedDict, total=False):
    _: Literal["upload.fileCdnRedirect"]
    dc_id: int
    file_token: bytes
    encryption_key: bytes
    encryption_iv: bytes
    file_hashes: list[dict[str, Any] | Any]

class DcOption(TypedDict, total=False):
    _: Literal["dcOption"]
    ipv6: bool
    media_only: bool
    tcpo_only: bool
    cdn: bool
    static: bool
    this_port_only: bool
    id: int
    ip_address: str
    port: int
    secret: bytes

class Config(TypedDict, total=False):
    _: Literal["config"]
    default_p2p_contacts: bool
    preload_featured_stickers: bool
    revoke_pm_inbox: bool
    blocked_mode: bool
    force_try_ipv6: bool
    fpnv_allowed: bool
    date: int
    expires: int
    test_mode: bool
    this_dc: int
    dc_options: list[dict[str, Any] | Any]
    dc_txt_domain_name: str
    chat_size_max: int
    megagroup_size_max: int
    forwarded_count_max: int
    online_update_period_ms: int
    offline_blur_timeout_ms: int
    offline_idle_timeout_ms: int
    online_cloud_timeout_ms: int
    notify_cloud_delay_ms: int
    notify_default_delay_ms: int
    push_chat_period_ms: int
    push_chat_limit: int
    edit_time_limit: int
    revoke_time_limit: int
    revoke_pm_time_limit: int
    rating_e_decay: int
    stickers_recent_limit: int
    channels_read_media_period: int
    tmp_sessions: int
    call_receive_timeout_ms: int
    call_ring_timeout_ms: int
    call_connect_timeout_ms: int
    call_packet_timeout_ms: int
    me_url_prefix: str
    autoupdate_url_prefix: str
    gif_search_username: str
    venue_search_username: str
    img_search_username: str
    static_maps_provider: str
    caption_length_max: int
    message_length_max: int
    webfile_dc_id: int
    suggested_lang_code: str
    lang_pack_version: int
    base_lang_pack_version: int
    reactions_default: dict[str, Any] | Any
    autologin_token: str

class NearestDc(TypedDict, total=False):
    _: Literal["nearestDc"]
    country: str
    this_dc: int
    nearest_dc: int

class HelpAppUpdate(TypedDict, total=False):
    _: Literal["help.appUpdate"]
    can_not_skip: bool
    id: int
    version: str
    text: str
    entities: list[dict[str, Any] | Any]
    document: dict[str, Any] | Any
    url: str
    sticker: dict[str, Any] | Any

class HelpNoAppUpdate(TypedDict, total=False):
    _: Literal["help.noAppUpdate"]

class HelpInviteText(TypedDict, total=False):
    _: Literal["help.inviteText"]
    message: str

class EncryptedChatEmpty(TypedDict, total=False):
    _: Literal["encryptedChatEmpty"]
    id: int

class EncryptedChatWaiting(TypedDict, total=False):
    _: Literal["encryptedChatWaiting"]
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int

class EncryptedChatRequested(TypedDict, total=False):
    _: Literal["encryptedChatRequested"]
    folder_id: int
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    g_a: bytes

class EncryptedChat(TypedDict, total=False):
    _: Literal["encryptedChat"]
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    g_a_or_b: bytes
    key_fingerprint: int

class EncryptedChatDiscarded(TypedDict, total=False):
    _: Literal["encryptedChatDiscarded"]
    history_deleted: bool
    id: int

class InputEncryptedChat(TypedDict, total=False):
    _: Literal["inputEncryptedChat"]
    chat_id: int
    access_hash: int

class EncryptedFileEmpty(TypedDict, total=False):
    _: Literal["encryptedFileEmpty"]

class EncryptedFile(TypedDict, total=False):
    _: Literal["encryptedFile"]
    id: int
    access_hash: int
    size: int
    dc_id: int
    key_fingerprint: int

class InputEncryptedFileEmpty(TypedDict, total=False):
    _: Literal["inputEncryptedFileEmpty"]

class InputEncryptedFileUploaded(TypedDict, total=False):
    _: Literal["inputEncryptedFileUploaded"]
    id: int
    parts: int
    md5_checksum: str
    key_fingerprint: int

class InputEncryptedFile(TypedDict, total=False):
    _: Literal["inputEncryptedFile"]
    id: int
    access_hash: int

class InputEncryptedFileBigUploaded(TypedDict, total=False):
    _: Literal["inputEncryptedFileBigUploaded"]
    id: int
    parts: int
    key_fingerprint: int

class EncryptedMessage(TypedDict, total=False):
    _: Literal["encryptedMessage"]
    random_id: int
    chat_id: int
    date: int
    bytes: bytes
    file: dict[str, Any] | Any

class EncryptedMessageService(TypedDict, total=False):
    _: Literal["encryptedMessageService"]
    random_id: int
    chat_id: int
    date: int
    bytes: bytes

class MessagesDhConfigNotModified(TypedDict, total=False):
    _: Literal["messages.dhConfigNotModified"]
    random: bytes

class MessagesDhConfig(TypedDict, total=False):
    _: Literal["messages.dhConfig"]
    g: int
    p: bytes
    version: int
    random: bytes

class MessagesSentEncryptedMessage(TypedDict, total=False):
    _: Literal["messages.sentEncryptedMessage"]
    date: int

class MessagesSentEncryptedFile(TypedDict, total=False):
    _: Literal["messages.sentEncryptedFile"]
    date: int
    file: dict[str, Any] | Any

class InputDocumentEmpty(TypedDict, total=False):
    _: Literal["inputDocumentEmpty"]

class InputDocument(TypedDict, total=False):
    _: Literal["inputDocument"]
    id: int
    access_hash: int
    file_reference: bytes

class DocumentEmpty(TypedDict, total=False):
    _: Literal["documentEmpty"]
    id: int

class Document(TypedDict, total=False):
    _: Literal["document"]
    id: int
    access_hash: int
    file_reference: bytes
    date: int
    mime_type: str
    size: int
    thumbs: list[dict[str, Any] | Any]
    video_thumbs: list[dict[str, Any] | Any]
    dc_id: int
    attributes: list[dict[str, Any] | Any]

class HelpSupport(TypedDict, total=False):
    _: Literal["help.support"]
    phone_number: str
    user: dict[str, Any] | Any

class NotifyPeer(TypedDict, total=False):
    _: Literal["notifyPeer"]
    peer: dict[str, Any] | Any

class NotifyUsers(TypedDict, total=False):
    _: Literal["notifyUsers"]

class NotifyChats(TypedDict, total=False):
    _: Literal["notifyChats"]

class NotifyBroadcasts(TypedDict, total=False):
    _: Literal["notifyBroadcasts"]

class NotifyForumTopic(TypedDict, total=False):
    _: Literal["notifyForumTopic"]
    peer: dict[str, Any] | Any
    top_msg_id: int

class NotifyCommunity(TypedDict, total=False):
    _: Literal["notifyCommunity"]
    community_id: int

class SendMessageTypingAction(TypedDict, total=False):
    _: Literal["sendMessageTypingAction"]

class SendMessageCancelAction(TypedDict, total=False):
    _: Literal["sendMessageCancelAction"]

class SendMessageRecordVideoAction(TypedDict, total=False):
    _: Literal["sendMessageRecordVideoAction"]

class SendMessageUploadVideoAction(TypedDict, total=False):
    _: Literal["sendMessageUploadVideoAction"]
    progress: int

class SendMessageRecordAudioAction(TypedDict, total=False):
    _: Literal["sendMessageRecordAudioAction"]

class SendMessageUploadAudioAction(TypedDict, total=False):
    _: Literal["sendMessageUploadAudioAction"]
    progress: int

class SendMessageUploadPhotoAction(TypedDict, total=False):
    _: Literal["sendMessageUploadPhotoAction"]
    progress: int

class SendMessageUploadDocumentAction(TypedDict, total=False):
    _: Literal["sendMessageUploadDocumentAction"]
    progress: int

class SendMessageGeoLocationAction(TypedDict, total=False):
    _: Literal["sendMessageGeoLocationAction"]

class SendMessageChooseContactAction(TypedDict, total=False):
    _: Literal["sendMessageChooseContactAction"]

class SendMessageGamePlayAction(TypedDict, total=False):
    _: Literal["sendMessageGamePlayAction"]

class SendMessageRecordRoundAction(TypedDict, total=False):
    _: Literal["sendMessageRecordRoundAction"]

class SendMessageUploadRoundAction(TypedDict, total=False):
    _: Literal["sendMessageUploadRoundAction"]
    progress: int

class SpeakingInGroupCallAction(TypedDict, total=False):
    _: Literal["speakingInGroupCallAction"]

class SendMessageHistoryImportAction(TypedDict, total=False):
    _: Literal["sendMessageHistoryImportAction"]
    progress: int

class SendMessageChooseStickerAction(TypedDict, total=False):
    _: Literal["sendMessageChooseStickerAction"]

class SendMessageEmojiInteraction(TypedDict, total=False):
    _: Literal["sendMessageEmojiInteraction"]
    emoticon: str
    msg_id: int
    interaction: dict[str, Any] | Any

class SendMessageEmojiInteractionSeen(TypedDict, total=False):
    _: Literal["sendMessageEmojiInteractionSeen"]
    emoticon: str

class SendMessageTextDraftAction(TypedDict, total=False):
    _: Literal["sendMessageTextDraftAction"]
    can_stop: bool
    keep_on_stop: bool
    random_id: int
    text: dict[str, Any] | Any

class InputSendMessageRichMessageDraftAction(TypedDict, total=False):
    _: Literal["inputSendMessageRichMessageDraftAction"]
    can_stop: bool
    keep_on_stop: bool
    random_id: int
    rich_message: dict[str, Any] | Any

class SendMessageRichMessageDraftAction(TypedDict, total=False):
    _: Literal["sendMessageRichMessageDraftAction"]
    can_stop: bool
    keep_on_stop: bool
    random_id: int
    rich_message: dict[str, Any] | Any

class SendMessageStopDraftAction(TypedDict, total=False):
    _: Literal["sendMessageStopDraftAction"]
    random_id: int

class ContactsFound(TypedDict, total=False):
    _: Literal["contacts.found"]
    my_results: list[dict[str, Any] | Any]
    results: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputPrivacyKeyStatusTimestamp(TypedDict, total=False):
    _: Literal["inputPrivacyKeyStatusTimestamp"]

class InputPrivacyKeyChatInvite(TypedDict, total=False):
    _: Literal["inputPrivacyKeyChatInvite"]

class InputPrivacyKeyPhoneCall(TypedDict, total=False):
    _: Literal["inputPrivacyKeyPhoneCall"]

class InputPrivacyKeyPhoneP2P(TypedDict, total=False):
    _: Literal["inputPrivacyKeyPhoneP2P"]

class InputPrivacyKeyForwards(TypedDict, total=False):
    _: Literal["inputPrivacyKeyForwards"]

class InputPrivacyKeyProfilePhoto(TypedDict, total=False):
    _: Literal["inputPrivacyKeyProfilePhoto"]

class InputPrivacyKeyPhoneNumber(TypedDict, total=False):
    _: Literal["inputPrivacyKeyPhoneNumber"]

class InputPrivacyKeyAddedByPhone(TypedDict, total=False):
    _: Literal["inputPrivacyKeyAddedByPhone"]

class InputPrivacyKeyVoiceMessages(TypedDict, total=False):
    _: Literal["inputPrivacyKeyVoiceMessages"]

class InputPrivacyKeyAbout(TypedDict, total=False):
    _: Literal["inputPrivacyKeyAbout"]

class InputPrivacyKeyBirthday(TypedDict, total=False):
    _: Literal["inputPrivacyKeyBirthday"]

class InputPrivacyKeyStarGiftsAutoSave(TypedDict, total=False):
    _: Literal["inputPrivacyKeyStarGiftsAutoSave"]

class InputPrivacyKeyNoPaidMessages(TypedDict, total=False):
    _: Literal["inputPrivacyKeyNoPaidMessages"]

class InputPrivacyKeySavedMusic(TypedDict, total=False):
    _: Literal["inputPrivacyKeySavedMusic"]

class PrivacyKeyStatusTimestamp(TypedDict, total=False):
    _: Literal["privacyKeyStatusTimestamp"]

class PrivacyKeyChatInvite(TypedDict, total=False):
    _: Literal["privacyKeyChatInvite"]

class PrivacyKeyPhoneCall(TypedDict, total=False):
    _: Literal["privacyKeyPhoneCall"]

class PrivacyKeyPhoneP2P(TypedDict, total=False):
    _: Literal["privacyKeyPhoneP2P"]

class PrivacyKeyForwards(TypedDict, total=False):
    _: Literal["privacyKeyForwards"]

class PrivacyKeyProfilePhoto(TypedDict, total=False):
    _: Literal["privacyKeyProfilePhoto"]

class PrivacyKeyPhoneNumber(TypedDict, total=False):
    _: Literal["privacyKeyPhoneNumber"]

class PrivacyKeyAddedByPhone(TypedDict, total=False):
    _: Literal["privacyKeyAddedByPhone"]

class PrivacyKeyVoiceMessages(TypedDict, total=False):
    _: Literal["privacyKeyVoiceMessages"]

class PrivacyKeyAbout(TypedDict, total=False):
    _: Literal["privacyKeyAbout"]

class PrivacyKeyBirthday(TypedDict, total=False):
    _: Literal["privacyKeyBirthday"]

class PrivacyKeyStarGiftsAutoSave(TypedDict, total=False):
    _: Literal["privacyKeyStarGiftsAutoSave"]

class PrivacyKeyNoPaidMessages(TypedDict, total=False):
    _: Literal["privacyKeyNoPaidMessages"]

class PrivacyKeySavedMusic(TypedDict, total=False):
    _: Literal["privacyKeySavedMusic"]

class InputPrivacyValueAllowContacts(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowContacts"]

class InputPrivacyValueAllowAll(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowAll"]

class InputPrivacyValueAllowUsers(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowUsers"]
    users: list[dict[str, Any] | Any]

class InputPrivacyValueDisallowContacts(TypedDict, total=False):
    _: Literal["inputPrivacyValueDisallowContacts"]

class InputPrivacyValueDisallowAll(TypedDict, total=False):
    _: Literal["inputPrivacyValueDisallowAll"]

class InputPrivacyValueDisallowUsers(TypedDict, total=False):
    _: Literal["inputPrivacyValueDisallowUsers"]
    users: list[dict[str, Any] | Any]

class InputPrivacyValueAllowChatParticipants(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowChatParticipants"]
    chats: list[int]

class InputPrivacyValueDisallowChatParticipants(TypedDict, total=False):
    _: Literal["inputPrivacyValueDisallowChatParticipants"]
    chats: list[int]

class InputPrivacyValueAllowCloseFriends(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowCloseFriends"]

class InputPrivacyValueAllowPremium(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowPremium"]

class InputPrivacyValueAllowBots(TypedDict, total=False):
    _: Literal["inputPrivacyValueAllowBots"]

class InputPrivacyValueDisallowBots(TypedDict, total=False):
    _: Literal["inputPrivacyValueDisallowBots"]

class PrivacyValueAllowContacts(TypedDict, total=False):
    _: Literal["privacyValueAllowContacts"]

class PrivacyValueAllowAll(TypedDict, total=False):
    _: Literal["privacyValueAllowAll"]

class PrivacyValueAllowUsers(TypedDict, total=False):
    _: Literal["privacyValueAllowUsers"]
    users: list[int]

class PrivacyValueDisallowContacts(TypedDict, total=False):
    _: Literal["privacyValueDisallowContacts"]

class PrivacyValueDisallowAll(TypedDict, total=False):
    _: Literal["privacyValueDisallowAll"]

class PrivacyValueDisallowUsers(TypedDict, total=False):
    _: Literal["privacyValueDisallowUsers"]
    users: list[int]

class PrivacyValueAllowChatParticipants(TypedDict, total=False):
    _: Literal["privacyValueAllowChatParticipants"]
    chats: list[int]

class PrivacyValueDisallowChatParticipants(TypedDict, total=False):
    _: Literal["privacyValueDisallowChatParticipants"]
    chats: list[int]

class PrivacyValueAllowCloseFriends(TypedDict, total=False):
    _: Literal["privacyValueAllowCloseFriends"]

class PrivacyValueAllowPremium(TypedDict, total=False):
    _: Literal["privacyValueAllowPremium"]

class PrivacyValueAllowBots(TypedDict, total=False):
    _: Literal["privacyValueAllowBots"]

class PrivacyValueDisallowBots(TypedDict, total=False):
    _: Literal["privacyValueDisallowBots"]

class AccountPrivacyRules(TypedDict, total=False):
    _: Literal["account.privacyRules"]
    rules: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class AccountDaysTTL(TypedDict, total=False):
    _: Literal["accountDaysTTL"]
    days: int

class DocumentAttributeImageSize(TypedDict, total=False):
    _: Literal["documentAttributeImageSize"]
    w: int
    h: int

class DocumentAttributeAnimated(TypedDict, total=False):
    _: Literal["documentAttributeAnimated"]

class DocumentAttributeSticker(TypedDict, total=False):
    _: Literal["documentAttributeSticker"]
    mask: bool
    alt: str
    stickerset: dict[str, Any] | Any
    mask_coords: dict[str, Any] | Any

class DocumentAttributeVideo(TypedDict, total=False):
    _: Literal["documentAttributeVideo"]
    round_message: bool
    supports_streaming: bool
    nosound: bool
    duration: float
    w: int
    h: int
    preload_prefix_size: int
    video_start_ts: float
    video_codec: str

class DocumentAttributeAudio(TypedDict, total=False):
    _: Literal["documentAttributeAudio"]
    voice: bool
    duration: int
    title: str
    performer: str
    waveform: bytes

class DocumentAttributeFilename(TypedDict, total=False):
    _: Literal["documentAttributeFilename"]
    file_name: str

class DocumentAttributeHasStickers(TypedDict, total=False):
    _: Literal["documentAttributeHasStickers"]

class DocumentAttributeCustomEmoji(TypedDict, total=False):
    _: Literal["documentAttributeCustomEmoji"]
    free: bool
    text_color: bool
    alt: str
    stickerset: dict[str, Any] | Any

class MessagesStickersNotModified(TypedDict, total=False):
    _: Literal["messages.stickersNotModified"]

class MessagesStickers(TypedDict, total=False):
    _: Literal["messages.stickers"]
    hash: int
    stickers: list[dict[str, Any] | Any]

class StickerPack(TypedDict, total=False):
    _: Literal["stickerPack"]
    emoticon: str
    documents: list[int]

class MessagesAllStickersNotModified(TypedDict, total=False):
    _: Literal["messages.allStickersNotModified"]

class MessagesAllStickers(TypedDict, total=False):
    _: Literal["messages.allStickers"]
    hash: int
    sets: list[dict[str, Any] | Any]

class MessagesAffectedMessages(TypedDict, total=False):
    _: Literal["messages.affectedMessages"]
    pts: int
    pts_count: int

class WebPageEmpty(TypedDict, total=False):
    _: Literal["webPageEmpty"]
    id: int
    url: str

class WebPagePending(TypedDict, total=False):
    _: Literal["webPagePending"]
    id: int
    url: str
    date: int

class WebPage(TypedDict, total=False):
    _: Literal["webPage"]
    has_large_media: bool
    video_cover_photo: bool
    id: int
    url: str
    display_url: str
    hash: int
    type: str
    site_name: str
    title: str
    description: str
    photo: dict[str, Any] | Any
    embed_url: str
    embed_type: str
    embed_width: int
    embed_height: int
    duration: int
    author: str
    document: dict[str, Any] | Any
    cached_page: dict[str, Any] | Any
    attributes: list[dict[str, Any] | Any]

class WebPageNotModified(TypedDict, total=False):
    _: Literal["webPageNotModified"]
    cached_page_views: int

class Authorization(TypedDict, total=False):
    _: Literal["authorization"]
    current: bool
    official_app: bool
    password_pending: bool
    encrypted_requests_disabled: bool
    call_requests_disabled: bool
    unconfirmed: bool
    sim_bind_primary: bool
    hash: int
    device_model: str
    platform: str
    system_version: str
    api_id: int
    app_name: str
    app_version: str
    date_created: int
    date_active: int
    ip: str
    country: str
    region: str

class AccountAuthorizations(TypedDict, total=False):
    _: Literal["account.authorizations"]
    authorization_ttl_days: int
    authorizations: list[dict[str, Any] | Any]

class AccountPassword(TypedDict, total=False):
    _: Literal["account.password"]
    has_recovery: bool
    has_secure_values: bool
    has_password: bool
    current_algo: dict[str, Any] | Any
    srp_B: bytes
    srp_id: int
    hint: str
    email_unconfirmed_pattern: str
    new_algo: dict[str, Any] | Any
    new_secure_algo: dict[str, Any] | Any
    secure_random: bytes
    pending_reset_date: int
    login_email_pattern: str

class AccountPasswordSettings(TypedDict, total=False):
    _: Literal["account.passwordSettings"]
    email: str
    secure_settings: dict[str, Any] | Any

class AccountPasswordInputSettings(TypedDict, total=False):
    _: Literal["account.passwordInputSettings"]
    new_algo: dict[str, Any] | Any
    new_password_hash: bytes
    hint: str
    email: str
    new_secure_settings: dict[str, Any] | Any

class AuthPasswordRecovery(TypedDict, total=False):
    _: Literal["auth.passwordRecovery"]
    email_pattern: str

class ReceivedNotifyMessage(TypedDict, total=False):
    _: Literal["receivedNotifyMessage"]
    id: int
    flags: int

class ChatInviteExported(TypedDict, total=False):
    _: Literal["chatInviteExported"]
    revoked: bool
    permanent: bool
    request_needed: bool
    link: str
    admin_id: int
    date: int
    start_date: int
    expire_date: int
    usage_limit: int
    usage: int
    requested: int
    subscription_expired: int
    title: str
    subscription_pricing: dict[str, Any] | Any

class ChatInvitePublicJoinRequests(TypedDict, total=False):
    _: Literal["chatInvitePublicJoinRequests"]

class ChatInviteAlready(TypedDict, total=False):
    _: Literal["chatInviteAlready"]
    chat: dict[str, Any] | Any

class ChatInvite(TypedDict, total=False):
    _: Literal["chatInvite"]
    channel: bool
    broadcast: bool
    public: bool
    megagroup: bool
    request_needed: bool
    verified: bool
    scam: bool
    fake: bool
    can_refulfill_subscription: bool
    title: str
    about: str
    photo: dict[str, Any] | Any
    participants_count: int
    participants: list[dict[str, Any] | Any]
    color: int
    subscription_pricing: dict[str, Any] | Any
    subscription_form_id: int
    bot_verification: dict[str, Any] | Any

class ChatInvitePeek(TypedDict, total=False):
    _: Literal["chatInvitePeek"]
    chat: dict[str, Any] | Any
    expires: int

class InputStickerSetEmpty(TypedDict, total=False):
    _: Literal["inputStickerSetEmpty"]

class InputStickerSetID(TypedDict, total=False):
    _: Literal["inputStickerSetID"]
    id: int
    access_hash: int

class InputStickerSetShortName(TypedDict, total=False):
    _: Literal["inputStickerSetShortName"]
    short_name: str

class InputStickerSetAnimatedEmoji(TypedDict, total=False):
    _: Literal["inputStickerSetAnimatedEmoji"]

class InputStickerSetDice(TypedDict, total=False):
    _: Literal["inputStickerSetDice"]
    emoticon: str

class InputStickerSetAnimatedEmojiAnimations(TypedDict, total=False):
    _: Literal["inputStickerSetAnimatedEmojiAnimations"]

class InputStickerSetPremiumGifts(TypedDict, total=False):
    _: Literal["inputStickerSetPremiumGifts"]

class InputStickerSetEmojiGenericAnimations(TypedDict, total=False):
    _: Literal["inputStickerSetEmojiGenericAnimations"]

class InputStickerSetEmojiDefaultStatuses(TypedDict, total=False):
    _: Literal["inputStickerSetEmojiDefaultStatuses"]

class InputStickerSetEmojiDefaultTopicIcons(TypedDict, total=False):
    _: Literal["inputStickerSetEmojiDefaultTopicIcons"]

class InputStickerSetEmojiChannelDefaultStatuses(TypedDict, total=False):
    _: Literal["inputStickerSetEmojiChannelDefaultStatuses"]

class InputStickerSetTonGifts(TypedDict, total=False):
    _: Literal["inputStickerSetTonGifts"]

class StickerSet(TypedDict, total=False):
    _: Literal["stickerSet"]
    archived: bool
    official: bool
    masks: bool
    emojis: bool
    text_color: bool
    channel_emoji_status: bool
    creator: bool
    installed_date: int
    id: int
    access_hash: int
    title: str
    short_name: str
    thumbs: list[dict[str, Any] | Any]
    thumb_dc_id: int
    thumb_version: int
    thumb_document_id: int
    count: int
    hash: int

class MessagesStickerSet(TypedDict, total=False):
    _: Literal["messages.stickerSet"]
    set: dict[str, Any] | Any
    packs: list[dict[str, Any] | Any]
    keywords: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]

class MessagesStickerSetNotModified(TypedDict, total=False):
    _: Literal["messages.stickerSetNotModified"]

class BotCommand(TypedDict, total=False):
    _: Literal["botCommand"]
    ephemeral: bool
    command: str
    description: str

class BotInfo(TypedDict, total=False):
    _: Literal["botInfo"]
    has_preview_medias: bool
    user_id: int
    description: str
    description_photo: dict[str, Any] | Any
    description_document: dict[str, Any] | Any
    commands: list[dict[str, Any] | Any]
    menu_button: dict[str, Any] | Any
    privacy_policy_url: str
    app_settings: dict[str, Any] | Any
    verifier_settings: dict[str, Any] | Any

class KeyboardButton(TypedDict, total=False):
    _: Literal["keyboardButton"]
    style: dict[str, Any] | Any
    text: str
    type: dict[str, Any] | Any

class KeyboardButtonRow(TypedDict, total=False):
    _: Literal["keyboardButtonRow"]
    buttons: list[dict[str, Any] | Any]

class ReplyKeyboardHide(TypedDict, total=False):
    _: Literal["replyKeyboardHide"]
    selective: bool

class ReplyKeyboardForceReply(TypedDict, total=False):
    _: Literal["replyKeyboardForceReply"]
    single_use: bool
    selective: bool
    placeholder: str

class ReplyKeyboardMarkup(TypedDict, total=False):
    _: Literal["replyKeyboardMarkup"]
    resize: bool
    single_use: bool
    selective: bool
    persistent: bool
    force_reply: bool
    rows: list[dict[str, Any] | Any]
    placeholder: str

class ReplyInlineMarkup(TypedDict, total=False):
    _: Literal["replyInlineMarkup"]
    force_reply: bool
    rows: list[dict[str, Any] | Any]

class MessageEntityUnknown(TypedDict, total=False):
    _: Literal["messageEntityUnknown"]
    offset: int
    length: int

class MessageEntityMention(TypedDict, total=False):
    _: Literal["messageEntityMention"]
    offset: int
    length: int

class MessageEntityHashtag(TypedDict, total=False):
    _: Literal["messageEntityHashtag"]
    offset: int
    length: int

class MessageEntityBotCommand(TypedDict, total=False):
    _: Literal["messageEntityBotCommand"]
    offset: int
    length: int

class MessageEntityUrl(TypedDict, total=False):
    _: Literal["messageEntityUrl"]
    offset: int
    length: int

class MessageEntityEmail(TypedDict, total=False):
    _: Literal["messageEntityEmail"]
    offset: int
    length: int

class MessageEntityBold(TypedDict, total=False):
    _: Literal["messageEntityBold"]
    offset: int
    length: int

class MessageEntityItalic(TypedDict, total=False):
    _: Literal["messageEntityItalic"]
    offset: int
    length: int

class MessageEntityCode(TypedDict, total=False):
    _: Literal["messageEntityCode"]
    offset: int
    length: int

class MessageEntityPre(TypedDict, total=False):
    _: Literal["messageEntityPre"]
    offset: int
    length: int
    language: str

class MessageEntityTextUrl(TypedDict, total=False):
    _: Literal["messageEntityTextUrl"]
    offset: int
    length: int
    url: str

class MessageEntityMentionName(TypedDict, total=False):
    _: Literal["messageEntityMentionName"]
    offset: int
    length: int
    user_id: int

class InputMessageEntityMentionName(TypedDict, total=False):
    _: Literal["inputMessageEntityMentionName"]
    offset: int
    length: int
    user_id: dict[str, Any] | Any

class MessageEntityPhone(TypedDict, total=False):
    _: Literal["messageEntityPhone"]
    offset: int
    length: int

class MessageEntityCashtag(TypedDict, total=False):
    _: Literal["messageEntityCashtag"]
    offset: int
    length: int

class MessageEntityUnderline(TypedDict, total=False):
    _: Literal["messageEntityUnderline"]
    offset: int
    length: int

class MessageEntityStrike(TypedDict, total=False):
    _: Literal["messageEntityStrike"]
    offset: int
    length: int

class MessageEntityBankCard(TypedDict, total=False):
    _: Literal["messageEntityBankCard"]
    offset: int
    length: int

class MessageEntitySpoiler(TypedDict, total=False):
    _: Literal["messageEntitySpoiler"]
    offset: int
    length: int

class MessageEntityCustomEmoji(TypedDict, total=False):
    _: Literal["messageEntityCustomEmoji"]
    offset: int
    length: int
    document_id: int

class MessageEntityBlockquote(TypedDict, total=False):
    _: Literal["messageEntityBlockquote"]
    collapsed: bool
    offset: int
    length: int

class MessageEntityFormattedDate(TypedDict, total=False):
    _: Literal["messageEntityFormattedDate"]
    relative: bool
    short_time: bool
    long_time: bool
    short_date: bool
    long_date: bool
    day_of_week: bool
    offset: int
    length: int
    date: int

class MessageEntityDiffInsert(TypedDict, total=False):
    _: Literal["messageEntityDiffInsert"]
    offset: int
    length: int

class MessageEntityDiffReplace(TypedDict, total=False):
    _: Literal["messageEntityDiffReplace"]
    offset: int
    length: int
    old_text: str

class MessageEntityDiffDelete(TypedDict, total=False):
    _: Literal["messageEntityDiffDelete"]
    offset: int
    length: int

class MessageEntityTonAddress(TypedDict, total=False):
    _: Literal["messageEntityTonAddress"]
    offset: int
    length: int

class InputChannelEmpty(TypedDict, total=False):
    _: Literal["inputChannelEmpty"]

class InputChannel(TypedDict, total=False):
    _: Literal["inputChannel"]
    channel_id: int
    access_hash: int

class InputChannelFromMessage(TypedDict, total=False):
    _: Literal["inputChannelFromMessage"]
    peer: dict[str, Any] | Any
    msg_id: int
    channel_id: int

class ContactsResolvedPeer(TypedDict, total=False):
    _: Literal["contacts.resolvedPeer"]
    peer: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessageRange(TypedDict, total=False):
    _: Literal["messageRange"]
    min_id: int
    max_id: int

class UpdatesChannelDifferenceEmpty(TypedDict, total=False):
    _: Literal["updates.channelDifferenceEmpty"]
    final: bool
    pts: int
    timeout: int

class UpdatesChannelDifferenceTooLong(TypedDict, total=False):
    _: Literal["updates.channelDifferenceTooLong"]
    final: bool
    timeout: int
    topics: list[dict[str, Any] | Any]
    dialog: dict[str, Any] | Any
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class UpdatesChannelDifference(TypedDict, total=False):
    _: Literal["updates.channelDifference"]
    final: bool
    pts: int
    timeout: int
    topics: list[dict[str, Any] | Any]
    new_messages: list[dict[str, Any] | Any]
    other_updates: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChannelMessagesFilterEmpty(TypedDict, total=False):
    _: Literal["channelMessagesFilterEmpty"]

class ChannelMessagesFilter(TypedDict, total=False):
    _: Literal["channelMessagesFilter"]
    exclude_new_messages: bool
    ranges: list[dict[str, Any] | Any]

class ChannelParticipant(TypedDict, total=False):
    _: Literal["channelParticipant"]
    user_id: int
    date: int
    subscription_until_date: int
    rank: str

class ChannelParticipantSelf(TypedDict, total=False):
    _: Literal["channelParticipantSelf"]
    via_request: bool
    user_id: int
    inviter_id: int
    date: int
    subscription_until_date: int
    rank: str

class ChannelParticipantCreator(TypedDict, total=False):
    _: Literal["channelParticipantCreator"]
    user_id: int
    admin_rights: dict[str, Any] | Any
    rank: str

class ChannelParticipantAdmin(TypedDict, total=False):
    _: Literal["channelParticipantAdmin"]
    can_edit: bool
    self: bool
    user_id: int
    inviter_id: int
    promoted_by: int
    date: int
    admin_rights: dict[str, Any] | Any
    rank: str

class ChannelParticipantBanned(TypedDict, total=False):
    _: Literal["channelParticipantBanned"]
    left: bool
    peer: dict[str, Any] | Any
    kicked_by: int
    date: int
    banned_rights: dict[str, Any] | Any
    rank: str

class ChannelParticipantLeft(TypedDict, total=False):
    _: Literal["channelParticipantLeft"]
    peer: dict[str, Any] | Any

class ChannelParticipantsRecent(TypedDict, total=False):
    _: Literal["channelParticipantsRecent"]

class ChannelParticipantsAdmins(TypedDict, total=False):
    _: Literal["channelParticipantsAdmins"]

class ChannelParticipantsKicked(TypedDict, total=False):
    _: Literal["channelParticipantsKicked"]
    q: str

class ChannelParticipantsBots(TypedDict, total=False):
    _: Literal["channelParticipantsBots"]

class ChannelParticipantsBanned(TypedDict, total=False):
    _: Literal["channelParticipantsBanned"]
    q: str

class ChannelParticipantsSearch(TypedDict, total=False):
    _: Literal["channelParticipantsSearch"]
    q: str

class ChannelParticipantsContacts(TypedDict, total=False):
    _: Literal["channelParticipantsContacts"]
    q: str

class ChannelParticipantsMentions(TypedDict, total=False):
    _: Literal["channelParticipantsMentions"]
    q: str
    top_msg_id: int

class ChannelsChannelParticipants(TypedDict, total=False):
    _: Literal["channels.channelParticipants"]
    count: int
    participants: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChannelsChannelParticipantsNotModified(TypedDict, total=False):
    _: Literal["channels.channelParticipantsNotModified"]

class ChannelsChannelParticipant(TypedDict, total=False):
    _: Literal["channels.channelParticipant"]
    participant: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class HelpTermsOfService(TypedDict, total=False):
    _: Literal["help.termsOfService"]
    popup: bool
    id: dict[str, Any] | Any
    text: str
    entities: list[dict[str, Any] | Any]
    min_age_confirm: int

class MessagesSavedGifsNotModified(TypedDict, total=False):
    _: Literal["messages.savedGifsNotModified"]

class MessagesSavedGifs(TypedDict, total=False):
    _: Literal["messages.savedGifs"]
    hash: int
    gifs: list[dict[str, Any] | Any]

class InputBotInlineMessageMediaAuto(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaAuto"]
    invert_media: bool
    message: str
    entities: list[dict[str, Any] | Any]
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageText(TypedDict, total=False):
    _: Literal["inputBotInlineMessageText"]
    no_webpage: bool
    invert_media: bool
    message: str
    entities: list[dict[str, Any] | Any]
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageMediaGeo(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaGeo"]
    geo_point: dict[str, Any] | Any
    heading: int
    period: int
    proximity_notification_radius: int
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageMediaVenue(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaVenue"]
    geo_point: dict[str, Any] | Any
    title: str
    address: str
    provider: str
    venue_id: str
    venue_type: str
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageMediaContact(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaContact"]
    phone_number: str
    first_name: str
    last_name: str
    vcard: str
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageGame(TypedDict, total=False):
    _: Literal["inputBotInlineMessageGame"]
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageMediaInvoice(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaInvoice"]
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    payload: bytes
    provider: str
    provider_data: dict[str, Any] | Any
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageMediaWebPage(TypedDict, total=False):
    _: Literal["inputBotInlineMessageMediaWebPage"]
    invert_media: bool
    force_large_media: bool
    force_small_media: bool
    optional: bool
    message: str
    entities: list[dict[str, Any] | Any]
    url: str
    reply_markup: dict[str, Any] | Any

class InputBotInlineMessageRichMessage(TypedDict, total=False):
    _: Literal["inputBotInlineMessageRichMessage"]
    reply_markup: dict[str, Any] | Any
    rich_message: dict[str, Any] | Any

class InputBotInlineMessageWidget(TypedDict, total=False):
    _: Literal["inputBotInlineMessageWidget"]
    allow_queries: bool
    shared_widget: bool
    invert_media: bool
    width: int
    height: int
    html: str
    public_data: str
    chat_data: str
    reply_markup: dict[str, Any] | Any
    message: str
    entities: list[dict[str, Any] | Any]

class InputBotInlineMessageWidgetId(TypedDict, total=False):
    _: Literal["inputBotInlineMessageWidgetId"]
    invert_media: bool
    widget_id: int
    chat_data: str
    reply_markup: dict[str, Any] | Any
    message: str
    entities: list[dict[str, Any] | Any]

class InputBotInlineResult(TypedDict, total=False):
    _: Literal["inputBotInlineResult"]
    id: str
    type: str
    title: str
    description: str
    url: str
    thumb: dict[str, Any] | Any
    content: dict[str, Any] | Any
    send_message: dict[str, Any] | Any

class InputBotInlineResultPhoto(TypedDict, total=False):
    _: Literal["inputBotInlineResultPhoto"]
    id: str
    type: str
    photo: dict[str, Any] | Any
    send_message: dict[str, Any] | Any

class InputBotInlineResultDocument(TypedDict, total=False):
    _: Literal["inputBotInlineResultDocument"]
    id: str
    type: str
    title: str
    description: str
    document: dict[str, Any] | Any
    send_message: dict[str, Any] | Any

class InputBotInlineResultGame(TypedDict, total=False):
    _: Literal["inputBotInlineResultGame"]
    id: str
    short_name: str
    send_message: dict[str, Any] | Any

class BotInlineMessageMediaAuto(TypedDict, total=False):
    _: Literal["botInlineMessageMediaAuto"]
    invert_media: bool
    message: str
    entities: list[dict[str, Any] | Any]
    reply_markup: dict[str, Any] | Any

class BotInlineMessageText(TypedDict, total=False):
    _: Literal["botInlineMessageText"]
    no_webpage: bool
    invert_media: bool
    message: str
    entities: list[dict[str, Any] | Any]
    reply_markup: dict[str, Any] | Any

class BotInlineMessageMediaGeo(TypedDict, total=False):
    _: Literal["botInlineMessageMediaGeo"]
    geo: dict[str, Any] | Any
    heading: int
    period: int
    proximity_notification_radius: int
    reply_markup: dict[str, Any] | Any

class BotInlineMessageMediaVenue(TypedDict, total=False):
    _: Literal["botInlineMessageMediaVenue"]
    geo: dict[str, Any] | Any
    title: str
    address: str
    provider: str
    venue_id: str
    venue_type: str
    reply_markup: dict[str, Any] | Any

class BotInlineMessageMediaContact(TypedDict, total=False):
    _: Literal["botInlineMessageMediaContact"]
    phone_number: str
    first_name: str
    last_name: str
    vcard: str
    reply_markup: dict[str, Any] | Any

class BotInlineMessageMediaInvoice(TypedDict, total=False):
    _: Literal["botInlineMessageMediaInvoice"]
    shipping_address_requested: bool
    test: bool
    title: str
    description: str
    photo: dict[str, Any] | Any
    currency: str
    total_amount: int
    reply_markup: dict[str, Any] | Any

class BotInlineMessageMediaWebPage(TypedDict, total=False):
    _: Literal["botInlineMessageMediaWebPage"]
    invert_media: bool
    force_large_media: bool
    force_small_media: bool
    manual: bool
    safe: bool
    message: str
    entities: list[dict[str, Any] | Any]
    url: str
    reply_markup: dict[str, Any] | Any

class BotInlineMessageRichMessage(TypedDict, total=False):
    _: Literal["botInlineMessageRichMessage"]
    reply_markup: dict[str, Any] | Any
    rich_message: dict[str, Any] | Any

class BotInlineMessageWidget(TypedDict, total=False):
    _: Literal["botInlineMessageWidget"]
    invert_media: bool
    width: int
    height: int
    payload: bytes
    public_data: str
    public_data_hash: int
    chat_data: str
    reply_markup: dict[str, Any] | Any
    widget_id: int
    message: str
    entities: list[dict[str, Any] | Any]

class BotInlineResult(TypedDict, total=False):
    _: Literal["botInlineResult"]
    id: str
    type: str
    title: str
    description: str
    url: str
    thumb: dict[str, Any] | Any
    content: dict[str, Any] | Any
    send_message: dict[str, Any] | Any

class BotInlineMediaResult(TypedDict, total=False):
    _: Literal["botInlineMediaResult"]
    id: str
    type: str
    photo: dict[str, Any] | Any
    document: dict[str, Any] | Any
    title: str
    description: str
    send_message: dict[str, Any] | Any

class MessagesBotResults(TypedDict, total=False):
    _: Literal["messages.botResults"]
    gallery: bool
    query_id: int
    next_offset: str
    switch_pm: dict[str, Any] | Any
    switch_webview: dict[str, Any] | Any
    results: list[dict[str, Any] | Any]
    cache_time: int
    users: list[dict[str, Any] | Any]

class ExportedMessageLink(TypedDict, total=False):
    _: Literal["exportedMessageLink"]
    link: str
    html: str

class MessageFwdHeader(TypedDict, total=False):
    _: Literal["messageFwdHeader"]
    imported: bool
    saved_out: bool
    from_id: dict[str, Any] | Any
    from_name: str
    date: int
    channel_post: int
    post_author: str
    saved_from_peer: dict[str, Any] | Any
    saved_from_msg_id: int
    saved_from_id: dict[str, Any] | Any
    saved_from_name: str
    saved_date: int
    psa_type: str

class AuthCodeTypeSms(TypedDict, total=False):
    _: Literal["auth.codeTypeSms"]

class AuthCodeTypeCall(TypedDict, total=False):
    _: Literal["auth.codeTypeCall"]

class AuthCodeTypeFlashCall(TypedDict, total=False):
    _: Literal["auth.codeTypeFlashCall"]

class AuthCodeTypeMissedCall(TypedDict, total=False):
    _: Literal["auth.codeTypeMissedCall"]

class AuthCodeTypeFragmentSms(TypedDict, total=False):
    _: Literal["auth.codeTypeFragmentSms"]

class AuthSentCodeTypeApp(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeApp"]
    length: int

class AuthSentCodeTypeSms(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeSms"]
    length: int

class AuthSentCodeTypeCall(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeCall"]
    length: int

class AuthSentCodeTypeFlashCall(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeFlashCall"]
    pattern: str

class AuthSentCodeTypeMissedCall(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeMissedCall"]
    prefix: str
    length: int

class AuthSentCodeTypeEmailCode(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeEmailCode"]
    apple_signin_allowed: bool
    google_signin_allowed: bool
    email_pattern: str
    length: int
    reset_available_period: int
    reset_pending_date: int

class AuthSentCodeTypeSetUpEmailRequired(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeSetUpEmailRequired"]
    apple_signin_allowed: bool
    google_signin_allowed: bool

class AuthSentCodeTypeFragmentSms(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeFragmentSms"]
    url: str
    length: int

class AuthSentCodeTypeFirebaseSms(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeFirebaseSms"]
    nonce: bytes
    play_integrity_project_id: int
    play_integrity_nonce: bytes
    receipt: str
    push_timeout: int
    length: int

class AuthSentCodeTypeSmsWord(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeSmsWord"]
    beginning: str

class AuthSentCodeTypeSmsPhrase(TypedDict, total=False):
    _: Literal["auth.sentCodeTypeSmsPhrase"]
    beginning: str

class MessagesBotCallbackAnswer(TypedDict, total=False):
    _: Literal["messages.botCallbackAnswer"]
    alert: bool
    has_url: bool
    native_ui: bool
    message: str
    url: str
    cache_time: int

class MessagesMessageEditData(TypedDict, total=False):
    _: Literal["messages.messageEditData"]
    caption: bool

class InputBotInlineMessageID(TypedDict, total=False):
    _: Literal["inputBotInlineMessageID"]
    dc_id: int
    id: int
    access_hash: int

class InputBotInlineMessageID64(TypedDict, total=False):
    _: Literal["inputBotInlineMessageID64"]
    dc_id: int
    owner_id: int
    id: int
    access_hash: int

class InlineBotSwitchPM(TypedDict, total=False):
    _: Literal["inlineBotSwitchPM"]
    text: str
    start_param: str

class MessagesPeerDialogs(TypedDict, total=False):
    _: Literal["messages.peerDialogs"]
    topics: list[dict[str, Any] | Any]
    dialogs: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    state: dict[str, Any] | Any

class TopPeer(TypedDict, total=False):
    _: Literal["topPeer"]
    peer: dict[str, Any] | Any
    rating: float

class TopPeerCategoryBotsPM(TypedDict, total=False):
    _: Literal["topPeerCategoryBotsPM"]

class TopPeerCategoryBotsInline(TypedDict, total=False):
    _: Literal["topPeerCategoryBotsInline"]

class TopPeerCategoryCorrespondents(TypedDict, total=False):
    _: Literal["topPeerCategoryCorrespondents"]

class TopPeerCategoryGroups(TypedDict, total=False):
    _: Literal["topPeerCategoryGroups"]

class TopPeerCategoryChannels(TypedDict, total=False):
    _: Literal["topPeerCategoryChannels"]

class TopPeerCategoryPhoneCalls(TypedDict, total=False):
    _: Literal["topPeerCategoryPhoneCalls"]

class TopPeerCategoryForwardUsers(TypedDict, total=False):
    _: Literal["topPeerCategoryForwardUsers"]

class TopPeerCategoryForwardChats(TypedDict, total=False):
    _: Literal["topPeerCategoryForwardChats"]

class TopPeerCategoryBotsApp(TypedDict, total=False):
    _: Literal["topPeerCategoryBotsApp"]

class TopPeerCategoryBotsGuestChat(TypedDict, total=False):
    _: Literal["topPeerCategoryBotsGuestChat"]

class TopPeerCategoryPeers(TypedDict, total=False):
    _: Literal["topPeerCategoryPeers"]
    category: dict[str, Any] | Any
    count: int
    peers: list[dict[str, Any] | Any]

class ContactsTopPeersNotModified(TypedDict, total=False):
    _: Literal["contacts.topPeersNotModified"]

class ContactsTopPeers(TypedDict, total=False):
    _: Literal["contacts.topPeers"]
    categories: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ContactsTopPeersDisabled(TypedDict, total=False):
    _: Literal["contacts.topPeersDisabled"]

class DraftMessageEmpty(TypedDict, total=False):
    _: Literal["draftMessageEmpty"]
    date: int
    ai_style: dict[str, Any] | Any

class DraftMessage(TypedDict, total=False):
    _: Literal["draftMessage"]
    no_webpage: bool
    invert_media: bool
    reply_to: dict[str, Any] | Any
    message: str
    entities: list[dict[str, Any] | Any]
    media: dict[str, Any] | Any
    date: int
    effect: int
    suggested_post: dict[str, Any] | Any
    rich_message: dict[str, Any] | Any
    ai_style: dict[str, Any] | Any

class MessagesFeaturedStickersNotModified(TypedDict, total=False):
    _: Literal["messages.featuredStickersNotModified"]
    count: int

class MessagesFeaturedStickers(TypedDict, total=False):
    _: Literal["messages.featuredStickers"]
    premium: bool
    hash: int
    count: int
    sets: list[dict[str, Any] | Any]
    unread: list[int]

class MessagesRecentStickersNotModified(TypedDict, total=False):
    _: Literal["messages.recentStickersNotModified"]

class MessagesRecentStickers(TypedDict, total=False):
    _: Literal["messages.recentStickers"]
    hash: int
    packs: list[dict[str, Any] | Any]
    stickers: list[dict[str, Any] | Any]
    dates: list[int]

class MessagesArchivedStickers(TypedDict, total=False):
    _: Literal["messages.archivedStickers"]
    count: int
    sets: list[dict[str, Any] | Any]

class MessagesStickerSetInstallResultSuccess(TypedDict, total=False):
    _: Literal["messages.stickerSetInstallResultSuccess"]

class MessagesStickerSetInstallResultArchive(TypedDict, total=False):
    _: Literal["messages.stickerSetInstallResultArchive"]
    sets: list[dict[str, Any] | Any]

class StickerSetCovered(TypedDict, total=False):
    _: Literal["stickerSetCovered"]
    set: dict[str, Any] | Any
    cover: dict[str, Any] | Any

class StickerSetMultiCovered(TypedDict, total=False):
    _: Literal["stickerSetMultiCovered"]
    set: dict[str, Any] | Any
    covers: list[dict[str, Any] | Any]

class StickerSetFullCovered(TypedDict, total=False):
    _: Literal["stickerSetFullCovered"]
    set: dict[str, Any] | Any
    packs: list[dict[str, Any] | Any]
    keywords: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]

class StickerSetNoCovered(TypedDict, total=False):
    _: Literal["stickerSetNoCovered"]
    set: dict[str, Any] | Any

class MaskCoords(TypedDict, total=False):
    _: Literal["maskCoords"]
    n: int
    x: float
    y: float
    zoom: float

class InputStickeredMediaPhoto(TypedDict, total=False):
    _: Literal["inputStickeredMediaPhoto"]
    id: dict[str, Any] | Any

class InputStickeredMediaDocument(TypedDict, total=False):
    _: Literal["inputStickeredMediaDocument"]
    id: dict[str, Any] | Any

class Game(TypedDict, total=False):
    _: Literal["game"]
    id: int
    access_hash: int
    short_name: str
    title: str
    description: str
    photo: dict[str, Any] | Any
    document: dict[str, Any] | Any

class InputGameID(TypedDict, total=False):
    _: Literal["inputGameID"]
    id: int
    access_hash: int

class InputGameShortName(TypedDict, total=False):
    _: Literal["inputGameShortName"]
    bot_id: dict[str, Any] | Any
    short_name: str

class HighScore(TypedDict, total=False):
    _: Literal["highScore"]
    pos: int
    user_id: int
    score: int

class MessagesHighScores(TypedDict, total=False):
    _: Literal["messages.highScores"]
    scores: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class TextEmpty(TypedDict, total=False):
    _: Literal["textEmpty"]

class TextPlain(TypedDict, total=False):
    _: Literal["textPlain"]
    text: str

class TextBold(TypedDict, total=False):
    _: Literal["textBold"]
    text: dict[str, Any] | Any

class TextItalic(TypedDict, total=False):
    _: Literal["textItalic"]
    text: dict[str, Any] | Any

class TextUnderline(TypedDict, total=False):
    _: Literal["textUnderline"]
    text: dict[str, Any] | Any

class TextStrike(TypedDict, total=False):
    _: Literal["textStrike"]
    text: dict[str, Any] | Any

class TextFixed(TypedDict, total=False):
    _: Literal["textFixed"]
    text: dict[str, Any] | Any

class TextUrl(TypedDict, total=False):
    _: Literal["textUrl"]
    text: dict[str, Any] | Any
    url: str
    webpage_id: int

class TextEmail(TypedDict, total=False):
    _: Literal["textEmail"]
    text: dict[str, Any] | Any
    email: str

class TextConcat(TypedDict, total=False):
    _: Literal["textConcat"]
    texts: list[dict[str, Any] | Any]

class TextSubscript(TypedDict, total=False):
    _: Literal["textSubscript"]
    text: dict[str, Any] | Any

class TextSuperscript(TypedDict, total=False):
    _: Literal["textSuperscript"]
    text: dict[str, Any] | Any

class TextMarked(TypedDict, total=False):
    _: Literal["textMarked"]
    text: dict[str, Any] | Any

class TextPhone(TypedDict, total=False):
    _: Literal["textPhone"]
    text: dict[str, Any] | Any
    phone: str

class TextImage(TypedDict, total=False):
    _: Literal["textImage"]
    document_id: int
    w: int
    h: int

class TextAnchor(TypedDict, total=False):
    _: Literal["textAnchor"]
    text: dict[str, Any] | Any
    name: str

class TextMath(TypedDict, total=False):
    _: Literal["textMath"]
    source: str

class TextCustomEmoji(TypedDict, total=False):
    _: Literal["textCustomEmoji"]
    document_id: int
    alt: str

class TextSpoiler(TypedDict, total=False):
    _: Literal["textSpoiler"]
    text: dict[str, Any] | Any

class TextMention(TypedDict, total=False):
    _: Literal["textMention"]
    text: dict[str, Any] | Any

class TextHashtag(TypedDict, total=False):
    _: Literal["textHashtag"]
    text: dict[str, Any] | Any

class TextBotCommand(TypedDict, total=False):
    _: Literal["textBotCommand"]
    text: dict[str, Any] | Any

class TextCashtag(TypedDict, total=False):
    _: Literal["textCashtag"]
    text: dict[str, Any] | Any

class TextAutoUrl(TypedDict, total=False):
    _: Literal["textAutoUrl"]
    text: dict[str, Any] | Any

class TextAutoEmail(TypedDict, total=False):
    _: Literal["textAutoEmail"]
    text: dict[str, Any] | Any

class TextAutoPhone(TypedDict, total=False):
    _: Literal["textAutoPhone"]
    text: dict[str, Any] | Any

class TextBankCard(TypedDict, total=False):
    _: Literal["textBankCard"]
    text: dict[str, Any] | Any

class TextMentionName(TypedDict, total=False):
    _: Literal["textMentionName"]
    text: dict[str, Any] | Any
    user_id: int

class TextDate(TypedDict, total=False):
    _: Literal["textDate"]
    relative: bool
    short_time: bool
    long_time: bool
    short_date: bool
    long_date: bool
    day_of_week: bool
    text: dict[str, Any] | Any
    date: int

class TextDiff(TypedDict, total=False):
    _: Literal["textDiff"]
    text: dict[str, Any] | Any
    old_text: dict[str, Any] | Any

class TextButton(TypedDict, total=False):
    _: Literal["textButton"]
    text: dict[str, Any] | Any
    type: dict[str, Any] | Any
    style: dict[str, Any] | Any

class TextTonAddress(TypedDict, total=False):
    _: Literal["textTonAddress"]
    text: dict[str, Any] | Any

class PageBlockUnsupported(TypedDict, total=False):
    _: Literal["pageBlockUnsupported"]

class PageBlockTitle(TypedDict, total=False):
    _: Literal["pageBlockTitle"]
    text: dict[str, Any] | Any

class PageBlockSubtitle(TypedDict, total=False):
    _: Literal["pageBlockSubtitle"]
    text: dict[str, Any] | Any

class PageBlockAuthorDate(TypedDict, total=False):
    _: Literal["pageBlockAuthorDate"]
    author: dict[str, Any] | Any
    published_date: int

class PageBlockHeader(TypedDict, total=False):
    _: Literal["pageBlockHeader"]
    text: dict[str, Any] | Any

class PageBlockSubheader(TypedDict, total=False):
    _: Literal["pageBlockSubheader"]
    text: dict[str, Any] | Any

class PageBlockParagraph(TypedDict, total=False):
    _: Literal["pageBlockParagraph"]
    text: dict[str, Any] | Any

class PageBlockPreformatted(TypedDict, total=False):
    _: Literal["pageBlockPreformatted"]
    text: dict[str, Any] | Any
    language: str

class PageBlockFooter(TypedDict, total=False):
    _: Literal["pageBlockFooter"]
    text: dict[str, Any] | Any

class PageBlockDivider(TypedDict, total=False):
    _: Literal["pageBlockDivider"]

class PageBlockAnchor(TypedDict, total=False):
    _: Literal["pageBlockAnchor"]
    name: str

class PageBlockList(TypedDict, total=False):
    _: Literal["pageBlockList"]
    items: list[dict[str, Any] | Any]

class PageBlockBlockquote(TypedDict, total=False):
    _: Literal["pageBlockBlockquote"]
    collapsed: bool
    text: dict[str, Any] | Any
    caption: dict[str, Any] | Any

class PageBlockPullquote(TypedDict, total=False):
    _: Literal["pageBlockPullquote"]
    text: dict[str, Any] | Any
    caption: dict[str, Any] | Any

class PageBlockPhoto(TypedDict, total=False):
    _: Literal["pageBlockPhoto"]
    spoiler: bool
    photo_id: int
    caption: dict[str, Any] | Any
    url: str
    webpage_id: int

class PageBlockVideo(TypedDict, total=False):
    _: Literal["pageBlockVideo"]
    autoplay: bool
    loop: bool
    spoiler: bool
    video_id: int
    caption: dict[str, Any] | Any

class PageBlockCover(TypedDict, total=False):
    _: Literal["pageBlockCover"]
    cover: dict[str, Any] | Any

class PageBlockEmbed(TypedDict, total=False):
    _: Literal["pageBlockEmbed"]
    full_width: bool
    allow_scrolling: bool
    url: str
    html: str
    poster_photo_id: int
    w: int
    h: int
    caption: dict[str, Any] | Any

class PageBlockEmbedPost(TypedDict, total=False):
    _: Literal["pageBlockEmbedPost"]
    url: str
    webpage_id: int
    author_photo_id: int
    author: str
    date: int
    blocks: list[dict[str, Any] | Any]
    caption: dict[str, Any] | Any

class PageBlockCollage(TypedDict, total=False):
    _: Literal["pageBlockCollage"]
    items: list[dict[str, Any] | Any]
    caption: dict[str, Any] | Any

class PageBlockSlideshow(TypedDict, total=False):
    _: Literal["pageBlockSlideshow"]
    items: list[dict[str, Any] | Any]
    caption: dict[str, Any] | Any

class PageBlockChannel(TypedDict, total=False):
    _: Literal["pageBlockChannel"]
    channel: dict[str, Any] | Any

class PageBlockAudio(TypedDict, total=False):
    _: Literal["pageBlockAudio"]
    audio_id: int
    caption: dict[str, Any] | Any

class PageBlockKicker(TypedDict, total=False):
    _: Literal["pageBlockKicker"]
    text: dict[str, Any] | Any

class PageBlockTable(TypedDict, total=False):
    _: Literal["pageBlockTable"]
    bordered: bool
    striped: bool
    compact: bool
    title: dict[str, Any] | Any
    rows: list[dict[str, Any] | Any]

class PageBlockOrderedList(TypedDict, total=False):
    _: Literal["pageBlockOrderedList"]
    reversed: bool
    items: list[dict[str, Any] | Any]
    start: int
    type: str

class PageBlockDetails(TypedDict, total=False):
    _: Literal["pageBlockDetails"]
    open: bool
    blocks: list[dict[str, Any] | Any]
    title: dict[str, Any] | Any

class PageBlockRelatedArticles(TypedDict, total=False):
    _: Literal["pageBlockRelatedArticles"]
    title: dict[str, Any] | Any
    articles: list[dict[str, Any] | Any]

class PageBlockMap(TypedDict, total=False):
    _: Literal["pageBlockMap"]
    geo: dict[str, Any] | Any
    zoom: int
    w: int
    h: int
    caption: dict[str, Any] | Any

class PageBlockHeading1(TypedDict, total=False):
    _: Literal["pageBlockHeading1"]
    text: dict[str, Any] | Any

class PageBlockHeading2(TypedDict, total=False):
    _: Literal["pageBlockHeading2"]
    text: dict[str, Any] | Any

class PageBlockHeading3(TypedDict, total=False):
    _: Literal["pageBlockHeading3"]
    text: dict[str, Any] | Any

class PageBlockHeading4(TypedDict, total=False):
    _: Literal["pageBlockHeading4"]
    text: dict[str, Any] | Any

class PageBlockHeading5(TypedDict, total=False):
    _: Literal["pageBlockHeading5"]
    text: dict[str, Any] | Any

class PageBlockHeading6(TypedDict, total=False):
    _: Literal["pageBlockHeading6"]
    text: dict[str, Any] | Any

class PageBlockMath(TypedDict, total=False):
    _: Literal["pageBlockMath"]
    source: str

class PageBlockThinking(TypedDict, total=False):
    _: Literal["pageBlockThinking"]
    text: dict[str, Any] | Any

class InputPageBlockMap(TypedDict, total=False):
    _: Literal["inputPageBlockMap"]
    geo: dict[str, Any] | Any
    zoom: int
    w: int
    h: int
    caption: dict[str, Any] | Any

class PageBlockBlockquoteBlocks(TypedDict, total=False):
    _: Literal["pageBlockBlockquoteBlocks"]
    collapsed: bool
    blocks: list[dict[str, Any] | Any]
    caption: dict[str, Any] | Any

class PageBlockButtonRow(TypedDict, total=False):
    _: Literal["pageBlockButtonRow"]
    align_left: bool
    align_center: bool
    align_right: bool
    buttons: list[dict[str, Any] | Any]

class PageBlockDocument(TypedDict, total=False):
    _: Literal["pageBlockDocument"]
    document_id: int
    caption: dict[str, Any] | Any

class PhoneCallDiscardReasonMissed(TypedDict, total=False):
    _: Literal["phoneCallDiscardReasonMissed"]

class PhoneCallDiscardReasonDisconnect(TypedDict, total=False):
    _: Literal["phoneCallDiscardReasonDisconnect"]

class PhoneCallDiscardReasonHangup(TypedDict, total=False):
    _: Literal["phoneCallDiscardReasonHangup"]

class PhoneCallDiscardReasonBusy(TypedDict, total=False):
    _: Literal["phoneCallDiscardReasonBusy"]

class PhoneCallDiscardReasonMigrateConferenceCall(TypedDict, total=False):
    _: Literal["phoneCallDiscardReasonMigrateConferenceCall"]
    slug: str

class DataJSON(TypedDict, total=False):
    _: Literal["dataJSON"]
    data: str

class LabeledPrice(TypedDict, total=False):
    _: Literal["labeledPrice"]
    label: str
    amount: int

class Invoice(TypedDict, total=False):
    _: Literal["invoice"]
    test: bool
    name_requested: bool
    phone_requested: bool
    email_requested: bool
    shipping_address_requested: bool
    flexible: bool
    phone_to_provider: bool
    email_to_provider: bool
    recurring: bool
    currency: str
    prices: list[dict[str, Any] | Any]
    max_tip_amount: int
    suggested_tip_amounts: list[int]
    terms_url: str
    subscription_period: int

class PaymentCharge(TypedDict, total=False):
    _: Literal["paymentCharge"]
    id: str
    provider_charge_id: str

class PostAddress(TypedDict, total=False):
    _: Literal["postAddress"]
    street_line1: str
    street_line2: str
    city: str
    state: str
    country_iso2: str
    post_code: str

class PaymentRequestedInfo(TypedDict, total=False):
    _: Literal["paymentRequestedInfo"]
    name: str
    phone: str
    email: str
    shipping_address: dict[str, Any] | Any

class PaymentSavedCredentialsCard(TypedDict, total=False):
    _: Literal["paymentSavedCredentialsCard"]
    id: str
    title: str

class WebDocument(TypedDict, total=False):
    _: Literal["webDocument"]
    url: str
    access_hash: int
    size: int
    mime_type: str
    attributes: list[dict[str, Any] | Any]

class WebDocumentNoProxy(TypedDict, total=False):
    _: Literal["webDocumentNoProxy"]
    url: str
    size: int
    mime_type: str
    attributes: list[dict[str, Any] | Any]

class InputWebDocument(TypedDict, total=False):
    _: Literal["inputWebDocument"]
    url: str
    size: int
    mime_type: str
    attributes: list[dict[str, Any] | Any]

class InputWebFileLocation(TypedDict, total=False):
    _: Literal["inputWebFileLocation"]
    url: str
    access_hash: int

class InputWebFileGeoPointLocation(TypedDict, total=False):
    _: Literal["inputWebFileGeoPointLocation"]
    geo_point: dict[str, Any] | Any
    access_hash: int
    w: int
    h: int
    zoom: int
    scale: int

class InputWebFileAudioAlbumThumbLocation(TypedDict, total=False):
    _: Literal["inputWebFileAudioAlbumThumbLocation"]
    small: bool
    document: dict[str, Any] | Any
    title: str
    performer: str

class UploadWebFile(TypedDict, total=False):
    _: Literal["upload.webFile"]
    size: int
    mime_type: str
    file_type: dict[str, Any] | Any
    mtime: int
    bytes: bytes

class PaymentsPaymentForm(TypedDict, total=False):
    _: Literal["payments.paymentForm"]
    can_save_credentials: bool
    password_missing: bool
    form_id: int
    bot_id: int
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    provider_id: int
    url: str
    native_provider: str
    native_params: dict[str, Any] | Any
    additional_methods: list[dict[str, Any] | Any]
    saved_info: dict[str, Any] | Any
    saved_credentials: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PaymentsPaymentFormStars(TypedDict, total=False):
    _: Literal["payments.paymentFormStars"]
    form_id: int
    bot_id: int
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class PaymentsPaymentFormStarGift(TypedDict, total=False):
    _: Literal["payments.paymentFormStarGift"]
    form_id: int
    invoice: dict[str, Any] | Any

class PaymentsValidatedRequestedInfo(TypedDict, total=False):
    _: Literal["payments.validatedRequestedInfo"]
    id: str
    shipping_options: list[dict[str, Any] | Any]

class PaymentsPaymentResult(TypedDict, total=False):
    _: Literal["payments.paymentResult"]
    updates: dict[str, Any] | Any

class PaymentsPaymentVerificationNeeded(TypedDict, total=False):
    _: Literal["payments.paymentVerificationNeeded"]
    url: str

class PaymentsPaymentReceipt(TypedDict, total=False):
    _: Literal["payments.paymentReceipt"]
    date: int
    bot_id: int
    provider_id: int
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    info: dict[str, Any] | Any
    shipping: dict[str, Any] | Any
    tip_amount: int
    currency: str
    total_amount: int
    credentials_title: str
    users: list[dict[str, Any] | Any]

class PaymentsPaymentReceiptStars(TypedDict, total=False):
    _: Literal["payments.paymentReceiptStars"]
    date: int
    bot_id: int
    title: str
    description: str
    photo: dict[str, Any] | Any
    invoice: dict[str, Any] | Any
    currency: str
    total_amount: int
    transaction_id: str
    users: list[dict[str, Any] | Any]

class PaymentsSavedInfo(TypedDict, total=False):
    _: Literal["payments.savedInfo"]
    has_saved_credentials: bool
    saved_info: dict[str, Any] | Any

class InputPaymentCredentialsSaved(TypedDict, total=False):
    _: Literal["inputPaymentCredentialsSaved"]
    id: str
    tmp_password: bytes

class InputPaymentCredentials(TypedDict, total=False):
    _: Literal["inputPaymentCredentials"]
    save: bool
    data: dict[str, Any] | Any

class InputPaymentCredentialsApplePay(TypedDict, total=False):
    _: Literal["inputPaymentCredentialsApplePay"]
    payment_data: dict[str, Any] | Any

class InputPaymentCredentialsGooglePay(TypedDict, total=False):
    _: Literal["inputPaymentCredentialsGooglePay"]
    payment_token: dict[str, Any] | Any

class AccountTmpPassword(TypedDict, total=False):
    _: Literal["account.tmpPassword"]
    tmp_password: bytes
    valid_until: int

class ShippingOption(TypedDict, total=False):
    _: Literal["shippingOption"]
    id: str
    title: str
    prices: list[dict[str, Any] | Any]

class InputStickerSetItem(TypedDict, total=False):
    _: Literal["inputStickerSetItem"]
    document: dict[str, Any] | Any
    emoji: str
    mask_coords: dict[str, Any] | Any
    keywords: str

class InputPhoneCall(TypedDict, total=False):
    _: Literal["inputPhoneCall"]
    id: int
    access_hash: int

class PhoneCallEmpty(TypedDict, total=False):
    _: Literal["phoneCallEmpty"]
    id: int

class PhoneCallWaiting(TypedDict, total=False):
    _: Literal["phoneCallWaiting"]
    video: bool
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    protocol: dict[str, Any] | Any
    receive_date: int

class PhoneCallRequested(TypedDict, total=False):
    _: Literal["phoneCallRequested"]
    video: bool
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    g_a_hash: bytes
    protocol: dict[str, Any] | Any

class PhoneCallAccepted(TypedDict, total=False):
    _: Literal["phoneCallAccepted"]
    video: bool
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    g_b: bytes
    protocol: dict[str, Any] | Any

class PhoneCall(TypedDict, total=False):
    _: Literal["phoneCall"]
    p2p_allowed: bool
    video: bool
    conference_supported: bool
    id: int
    access_hash: int
    date: int
    admin_id: int
    participant_id: int
    g_a_or_b: bytes
    key_fingerprint: int
    protocol: dict[str, Any] | Any
    connections: list[dict[str, Any] | Any]
    start_date: int
    custom_parameters: dict[str, Any] | Any

class PhoneCallDiscarded(TypedDict, total=False):
    _: Literal["phoneCallDiscarded"]
    need_rating: bool
    need_debug: bool
    video: bool
    id: int
    reason: dict[str, Any] | Any
    duration: int

class PhoneConnection(TypedDict, total=False):
    _: Literal["phoneConnection"]
    tcp: bool
    id: int
    ip: str
    ipv6: str
    port: int
    peer_tag: bytes

class PhoneConnectionWebrtc(TypedDict, total=False):
    _: Literal["phoneConnectionWebrtc"]
    turn: bool
    stun: bool
    id: int
    ip: str
    ipv6: str
    port: int
    username: str
    password: str

class PhoneCallProtocol(TypedDict, total=False):
    _: Literal["phoneCallProtocol"]
    udp_p2p: bool
    udp_reflector: bool
    min_layer: int
    max_layer: int
    library_versions: list[str]

class PhonePhoneCall(TypedDict, total=False):
    _: Literal["phone.phoneCall"]
    phone_call: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class UploadCdnFileReuploadNeeded(TypedDict, total=False):
    _: Literal["upload.cdnFileReuploadNeeded"]
    request_token: bytes

class UploadCdnFile(TypedDict, total=False):
    _: Literal["upload.cdnFile"]
    bytes: bytes

class CdnPublicKey(TypedDict, total=False):
    _: Literal["cdnPublicKey"]
    dc_id: int
    public_key: str

class CdnConfig(TypedDict, total=False):
    _: Literal["cdnConfig"]
    public_keys: list[dict[str, Any] | Any]

class LangPackString(TypedDict, total=False):
    _: Literal["langPackString"]
    key: str
    value: str

class LangPackStringPluralized(TypedDict, total=False):
    _: Literal["langPackStringPluralized"]
    key: str
    zero_value: str
    one_value: str
    two_value: str
    few_value: str
    many_value: str
    other_value: str

class LangPackStringDeleted(TypedDict, total=False):
    _: Literal["langPackStringDeleted"]
    key: str

class LangPackDifference(TypedDict, total=False):
    _: Literal["langPackDifference"]
    lang_code: str
    from_version: int
    version: int
    strings: list[dict[str, Any] | Any]

class LangPackLanguage(TypedDict, total=False):
    _: Literal["langPackLanguage"]
    official: bool
    rtl: bool
    beta: bool
    name: str
    native_name: str
    lang_code: str
    base_lang_code: str
    plural_code: str
    strings_count: int
    translated_count: int
    translations_url: str

class ChannelAdminLogEventActionChangeTitle(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeTitle"]
    prev_value: str
    new_value: str

class ChannelAdminLogEventActionChangeAbout(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeAbout"]
    prev_value: str
    new_value: str

class ChannelAdminLogEventActionChangeUsername(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeUsername"]
    prev_value: str
    new_value: str

class ChannelAdminLogEventActionChangePhoto(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangePhoto"]
    prev_photo: dict[str, Any] | Any
    new_photo: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleInvites(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleInvites"]
    new_value: bool

class ChannelAdminLogEventActionToggleSignatures(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleSignatures"]
    new_value: bool

class ChannelAdminLogEventActionUpdatePinned(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionUpdatePinned"]
    message: dict[str, Any] | Any

class ChannelAdminLogEventActionEditMessage(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionEditMessage"]
    prev_message: dict[str, Any] | Any
    new_message: dict[str, Any] | Any

class ChannelAdminLogEventActionDeleteMessage(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionDeleteMessage"]
    message: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantJoin(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantJoin"]

class ChannelAdminLogEventActionParticipantLeave(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantLeave"]

class ChannelAdminLogEventActionParticipantInvite(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantInvite"]
    participant: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantToggleBan(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantToggleBan"]
    prev_participant: dict[str, Any] | Any
    new_participant: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantToggleAdmin(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantToggleAdmin"]
    prev_participant: dict[str, Any] | Any
    new_participant: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeStickerSet(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeStickerSet"]
    prev_stickerset: dict[str, Any] | Any
    new_stickerset: dict[str, Any] | Any

class ChannelAdminLogEventActionTogglePreHistoryHidden(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionTogglePreHistoryHidden"]
    new_value: bool

class ChannelAdminLogEventActionDefaultBannedRights(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionDefaultBannedRights"]
    prev_banned_rights: dict[str, Any] | Any
    new_banned_rights: dict[str, Any] | Any

class ChannelAdminLogEventActionStopPoll(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionStopPoll"]
    message: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeLinkedChat(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeLinkedChat"]
    prev_value: int
    new_value: int

class ChannelAdminLogEventActionChangeLocation(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeLocation"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleSlowMode(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleSlowMode"]
    prev_value: int
    new_value: int

class ChannelAdminLogEventActionStartGroupCall(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionStartGroupCall"]
    call: dict[str, Any] | Any

class ChannelAdminLogEventActionDiscardGroupCall(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionDiscardGroupCall"]
    call: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantMute(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantMute"]
    participant: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantUnmute(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantUnmute"]
    participant: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleGroupCallSetting(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleGroupCallSetting"]
    join_muted: bool

class ChannelAdminLogEventActionParticipantJoinByInvite(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantJoinByInvite"]
    via_chatlist: bool
    invite: dict[str, Any] | Any

class ChannelAdminLogEventActionExportedInviteDelete(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionExportedInviteDelete"]
    invite: dict[str, Any] | Any

class ChannelAdminLogEventActionExportedInviteRevoke(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionExportedInviteRevoke"]
    invite: dict[str, Any] | Any

class ChannelAdminLogEventActionExportedInviteEdit(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionExportedInviteEdit"]
    prev_invite: dict[str, Any] | Any
    new_invite: dict[str, Any] | Any

class ChannelAdminLogEventActionParticipantVolume(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantVolume"]
    participant: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeHistoryTTL(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeHistoryTTL"]
    prev_value: int
    new_value: int

class ChannelAdminLogEventActionParticipantJoinByRequest(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantJoinByRequest"]
    invite: dict[str, Any] | Any
    approved_by: int

class ChannelAdminLogEventActionToggleNoForwards(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleNoForwards"]
    new_value: bool

class ChannelAdminLogEventActionSendMessage(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionSendMessage"]
    message: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeAvailableReactions(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeAvailableReactions"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeUsernames(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeUsernames"]
    prev_value: list[str]
    new_value: list[str]

class ChannelAdminLogEventActionToggleForum(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleForum"]
    new_value: bool

class ChannelAdminLogEventActionCreateTopic(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionCreateTopic"]
    topic: dict[str, Any] | Any

class ChannelAdminLogEventActionEditTopic(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionEditTopic"]
    prev_topic: dict[str, Any] | Any
    new_topic: dict[str, Any] | Any

class ChannelAdminLogEventActionDeleteTopic(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionDeleteTopic"]
    topic: dict[str, Any] | Any

class ChannelAdminLogEventActionPinTopic(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionPinTopic"]
    prev_topic: dict[str, Any] | Any
    new_topic: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleAntiSpam(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleAntiSpam"]
    new_value: bool

class ChannelAdminLogEventActionChangePeerColor(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangePeerColor"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeProfilePeerColor(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeProfilePeerColor"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeWallpaper(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeWallpaper"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeEmojiStatus(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeEmojiStatus"]
    prev_value: dict[str, Any] | Any
    new_value: dict[str, Any] | Any

class ChannelAdminLogEventActionChangeEmojiStickerSet(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionChangeEmojiStickerSet"]
    prev_stickerset: dict[str, Any] | Any
    new_stickerset: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleSignatureProfiles(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleSignatureProfiles"]
    new_value: bool

class ChannelAdminLogEventActionParticipantSubExtend(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantSubExtend"]
    prev_participant: dict[str, Any] | Any
    new_participant: dict[str, Any] | Any

class ChannelAdminLogEventActionToggleAutotranslation(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionToggleAutotranslation"]
    new_value: bool

class ChannelAdminLogEventActionParticipantEditRank(TypedDict, total=False):
    _: Literal["channelAdminLogEventActionParticipantEditRank"]
    user_id: int
    prev_rank: str
    new_rank: str

class ChannelAdminLogEvent(TypedDict, total=False):
    _: Literal["channelAdminLogEvent"]
    id: int
    date: int
    user_id: int
    action: dict[str, Any] | Any

class ChannelsAdminLogResults(TypedDict, total=False):
    _: Literal["channels.adminLogResults"]
    events: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChannelAdminLogEventsFilter(TypedDict, total=False):
    _: Literal["channelAdminLogEventsFilter"]
    join: bool
    leave: bool
    invite: bool
    ban: bool
    unban: bool
    kick: bool
    unkick: bool
    promote: bool
    demote: bool
    info: bool
    settings: bool
    pinned: bool
    edit: bool
    delete: bool
    group_call: bool
    invites: bool
    send: bool
    forums: bool
    sub_extend: bool
    edit_rank: bool

class PopularContact(TypedDict, total=False):
    _: Literal["popularContact"]
    client_id: int
    importers: int

class MessagesFavedStickersNotModified(TypedDict, total=False):
    _: Literal["messages.favedStickersNotModified"]

class MessagesFavedStickers(TypedDict, total=False):
    _: Literal["messages.favedStickers"]
    hash: int
    packs: list[dict[str, Any] | Any]
    stickers: list[dict[str, Any] | Any]

class RecentMeUrlUnknown(TypedDict, total=False):
    _: Literal["recentMeUrlUnknown"]
    url: str

class RecentMeUrlUser(TypedDict, total=False):
    _: Literal["recentMeUrlUser"]
    url: str
    user_id: int

class RecentMeUrlChat(TypedDict, total=False):
    _: Literal["recentMeUrlChat"]
    url: str
    chat_id: int

class RecentMeUrlChatInvite(TypedDict, total=False):
    _: Literal["recentMeUrlChatInvite"]
    url: str
    chat_invite: dict[str, Any] | Any

class RecentMeUrlStickerSet(TypedDict, total=False):
    _: Literal["recentMeUrlStickerSet"]
    url: str
    set: dict[str, Any] | Any

class HelpRecentMeUrls(TypedDict, total=False):
    _: Literal["help.recentMeUrls"]
    urls: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputSingleMedia(TypedDict, total=False):
    _: Literal["inputSingleMedia"]
    media: dict[str, Any] | Any
    random_id: int
    message: str
    entities: list[dict[str, Any] | Any]

class WebAuthorization(TypedDict, total=False):
    _: Literal["webAuthorization"]
    hash: int
    bot_id: int
    domain: str
    browser: str
    platform: str
    date_created: int
    date_active: int
    ip: str
    region: str

class AccountWebAuthorizations(TypedDict, total=False):
    _: Literal["account.webAuthorizations"]
    authorizations: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputMessageID(TypedDict, total=False):
    _: Literal["inputMessageID"]
    id: int

class InputMessageReplyTo(TypedDict, total=False):
    _: Literal["inputMessageReplyTo"]
    id: int

class InputMessagePinned(TypedDict, total=False):
    _: Literal["inputMessagePinned"]

class InputMessageCallbackQuery(TypedDict, total=False):
    _: Literal["inputMessageCallbackQuery"]
    id: int
    query_id: int

class InputDialogPeer(TypedDict, total=False):
    _: Literal["inputDialogPeer"]
    peer: dict[str, Any] | Any

class InputDialogPeerFolder(TypedDict, total=False):
    _: Literal["inputDialogPeerFolder"]
    folder_id: int

class InputDialogPeerCommunity(TypedDict, total=False):
    _: Literal["inputDialogPeerCommunity"]
    community: dict[str, Any] | Any

class DialogPeer(TypedDict, total=False):
    _: Literal["dialogPeer"]
    peer: dict[str, Any] | Any

class DialogPeerFolder(TypedDict, total=False):
    _: Literal["dialogPeerFolder"]
    folder_id: int

class DialogPeerCommunity(TypedDict, total=False):
    _: Literal["dialogPeerCommunity"]
    community_id: int

class MessagesFoundStickerSetsNotModified(TypedDict, total=False):
    _: Literal["messages.foundStickerSetsNotModified"]

class MessagesFoundStickerSets(TypedDict, total=False):
    _: Literal["messages.foundStickerSets"]
    hash: int
    sets: list[dict[str, Any] | Any]

class FileHash(TypedDict, total=False):
    _: Literal["fileHash"]
    offset: int
    limit: int
    hash: bytes

class InputClientProxy(TypedDict, total=False):
    _: Literal["inputClientProxy"]
    address: str
    port: int

class HelpTermsOfServiceUpdateEmpty(TypedDict, total=False):
    _: Literal["help.termsOfServiceUpdateEmpty"]
    expires: int

class HelpTermsOfServiceUpdate(TypedDict, total=False):
    _: Literal["help.termsOfServiceUpdate"]
    expires: int
    terms_of_service: dict[str, Any] | Any

class InputSecureFileUploaded(TypedDict, total=False):
    _: Literal["inputSecureFileUploaded"]
    id: int
    parts: int
    md5_checksum: str
    file_hash: bytes
    secret: bytes

class InputSecureFile(TypedDict, total=False):
    _: Literal["inputSecureFile"]
    id: int
    access_hash: int

class SecureFileEmpty(TypedDict, total=False):
    _: Literal["secureFileEmpty"]

class SecureFile(TypedDict, total=False):
    _: Literal["secureFile"]
    id: int
    access_hash: int
    size: int
    dc_id: int
    date: int
    file_hash: bytes
    secret: bytes

class SecureData(TypedDict, total=False):
    _: Literal["secureData"]
    data: bytes
    data_hash: bytes
    secret: bytes

class SecurePlainPhone(TypedDict, total=False):
    _: Literal["securePlainPhone"]
    phone: str

class SecurePlainEmail(TypedDict, total=False):
    _: Literal["securePlainEmail"]
    email: str

class SecureValueTypePersonalDetails(TypedDict, total=False):
    _: Literal["secureValueTypePersonalDetails"]

class SecureValueTypePassport(TypedDict, total=False):
    _: Literal["secureValueTypePassport"]

class SecureValueTypeDriverLicense(TypedDict, total=False):
    _: Literal["secureValueTypeDriverLicense"]

class SecureValueTypeIdentityCard(TypedDict, total=False):
    _: Literal["secureValueTypeIdentityCard"]

class SecureValueTypeInternalPassport(TypedDict, total=False):
    _: Literal["secureValueTypeInternalPassport"]

class SecureValueTypeAddress(TypedDict, total=False):
    _: Literal["secureValueTypeAddress"]

class SecureValueTypeUtilityBill(TypedDict, total=False):
    _: Literal["secureValueTypeUtilityBill"]

class SecureValueTypeBankStatement(TypedDict, total=False):
    _: Literal["secureValueTypeBankStatement"]

class SecureValueTypeRentalAgreement(TypedDict, total=False):
    _: Literal["secureValueTypeRentalAgreement"]

class SecureValueTypePassportRegistration(TypedDict, total=False):
    _: Literal["secureValueTypePassportRegistration"]

class SecureValueTypeTemporaryRegistration(TypedDict, total=False):
    _: Literal["secureValueTypeTemporaryRegistration"]

class SecureValueTypePhone(TypedDict, total=False):
    _: Literal["secureValueTypePhone"]

class SecureValueTypeEmail(TypedDict, total=False):
    _: Literal["secureValueTypeEmail"]

class SecureValue(TypedDict, total=False):
    _: Literal["secureValue"]
    type: dict[str, Any] | Any
    data: dict[str, Any] | Any
    front_side: dict[str, Any] | Any
    reverse_side: dict[str, Any] | Any
    selfie: dict[str, Any] | Any
    translation: list[dict[str, Any] | Any]
    files: list[dict[str, Any] | Any]
    plain_data: dict[str, Any] | Any
    hash: bytes

class InputSecureValue(TypedDict, total=False):
    _: Literal["inputSecureValue"]
    type: dict[str, Any] | Any
    data: dict[str, Any] | Any
    front_side: dict[str, Any] | Any
    reverse_side: dict[str, Any] | Any
    selfie: dict[str, Any] | Any
    translation: list[dict[str, Any] | Any]
    files: list[dict[str, Any] | Any]
    plain_data: dict[str, Any] | Any

class SecureValueHash(TypedDict, total=False):
    _: Literal["secureValueHash"]
    type: dict[str, Any] | Any
    hash: bytes

class SecureValueErrorData(TypedDict, total=False):
    _: Literal["secureValueErrorData"]
    type: dict[str, Any] | Any
    data_hash: bytes
    field: str
    text: str

class SecureValueErrorFrontSide(TypedDict, total=False):
    _: Literal["secureValueErrorFrontSide"]
    type: dict[str, Any] | Any
    file_hash: bytes
    text: str

class SecureValueErrorReverseSide(TypedDict, total=False):
    _: Literal["secureValueErrorReverseSide"]
    type: dict[str, Any] | Any
    file_hash: bytes
    text: str

class SecureValueErrorSelfie(TypedDict, total=False):
    _: Literal["secureValueErrorSelfie"]
    type: dict[str, Any] | Any
    file_hash: bytes
    text: str

class SecureValueErrorFile(TypedDict, total=False):
    _: Literal["secureValueErrorFile"]
    type: dict[str, Any] | Any
    file_hash: bytes
    text: str

class SecureValueErrorFiles(TypedDict, total=False):
    _: Literal["secureValueErrorFiles"]
    type: dict[str, Any] | Any
    file_hash: list[bytes]
    text: str

class SecureValueError(TypedDict, total=False):
    _: Literal["secureValueError"]
    type: dict[str, Any] | Any
    hash: bytes
    text: str

class SecureValueErrorTranslationFile(TypedDict, total=False):
    _: Literal["secureValueErrorTranslationFile"]
    type: dict[str, Any] | Any
    file_hash: bytes
    text: str

class SecureValueErrorTranslationFiles(TypedDict, total=False):
    _: Literal["secureValueErrorTranslationFiles"]
    type: dict[str, Any] | Any
    file_hash: list[bytes]
    text: str

class SecureCredentialsEncrypted(TypedDict, total=False):
    _: Literal["secureCredentialsEncrypted"]
    data: bytes
    hash: bytes
    secret: bytes

class AccountAuthorizationForm(TypedDict, total=False):
    _: Literal["account.authorizationForm"]
    required_types: list[dict[str, Any] | Any]
    values: list[dict[str, Any] | Any]
    errors: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    privacy_policy_url: str

class AccountSentEmailCode(TypedDict, total=False):
    _: Literal["account.sentEmailCode"]
    email_pattern: str
    length: int

class HelpDeepLinkInfoEmpty(TypedDict, total=False):
    _: Literal["help.deepLinkInfoEmpty"]

class HelpDeepLinkInfo(TypedDict, total=False):
    _: Literal["help.deepLinkInfo"]
    update_app: bool
    message: str
    entities: list[dict[str, Any] | Any]

class SavedPhoneContact(TypedDict, total=False):
    _: Literal["savedPhoneContact"]
    phone: str
    first_name: str
    last_name: str
    date: int

class AccountTakeout(TypedDict, total=False):
    _: Literal["account.takeout"]
    id: int

class PasswordKdfAlgoUnknown(TypedDict, total=False):
    _: Literal["passwordKdfAlgoUnknown"]

class PasswordKdfAlgoSHA256SHA256PBKDF2HMACSHA512iter100000SHA256ModPow(TypedDict, total=False):
    _: Literal["passwordKdfAlgoSHA256SHA256PBKDF2HMACSHA512iter100000SHA256ModPow"]
    salt1: bytes
    salt2: bytes
    g: int
    p: bytes

class SecurePasswordKdfAlgoUnknown(TypedDict, total=False):
    _: Literal["securePasswordKdfAlgoUnknown"]

class SecurePasswordKdfAlgoPBKDF2HMACSHA512iter100000(TypedDict, total=False):
    _: Literal["securePasswordKdfAlgoPBKDF2HMACSHA512iter100000"]
    salt: bytes

class SecurePasswordKdfAlgoSHA512(TypedDict, total=False):
    _: Literal["securePasswordKdfAlgoSHA512"]
    salt: bytes

class SecureSecretSettings(TypedDict, total=False):
    _: Literal["secureSecretSettings"]
    secure_algo: dict[str, Any] | Any
    secure_secret: bytes
    secure_secret_id: int

class InputCheckPasswordEmpty(TypedDict, total=False):
    _: Literal["inputCheckPasswordEmpty"]

class InputCheckPasswordSRP(TypedDict, total=False):
    _: Literal["inputCheckPasswordSRP"]
    srp_id: int
    A: bytes
    M1: bytes

class SecureRequiredType(TypedDict, total=False):
    _: Literal["secureRequiredType"]
    native_names: bool
    selfie_required: bool
    translation_required: bool
    type: dict[str, Any] | Any

class SecureRequiredTypeOneOf(TypedDict, total=False):
    _: Literal["secureRequiredTypeOneOf"]
    types: list[dict[str, Any] | Any]

class HelpPassportConfigNotModified(TypedDict, total=False):
    _: Literal["help.passportConfigNotModified"]

class HelpPassportConfig(TypedDict, total=False):
    _: Literal["help.passportConfig"]
    hash: int
    countries_langs: dict[str, Any] | Any

class InputAppEvent(TypedDict, total=False):
    _: Literal["inputAppEvent"]
    time: float
    type: str
    peer: int
    data: dict[str, Any] | Any

class JsonObjectValue(TypedDict, total=False):
    _: Literal["jsonObjectValue"]
    key: str
    value: dict[str, Any] | Any

class JsonNull(TypedDict, total=False):
    _: Literal["jsonNull"]

class JsonBool(TypedDict, total=False):
    _: Literal["jsonBool"]
    value: bool

class JsonNumber(TypedDict, total=False):
    _: Literal["jsonNumber"]
    value: float

class JsonString(TypedDict, total=False):
    _: Literal["jsonString"]
    value: str

class JsonArray(TypedDict, total=False):
    _: Literal["jsonArray"]
    value: list[dict[str, Any] | Any]

class JsonObject(TypedDict, total=False):
    _: Literal["jsonObject"]
    value: list[dict[str, Any] | Any]

class PageTableCell(TypedDict, total=False):
    _: Literal["pageTableCell"]
    header: bool
    align_center: bool
    align_right: bool
    valign_middle: bool
    valign_bottom: bool
    text: dict[str, Any] | Any
    colspan: int
    rowspan: int

class PageTableRow(TypedDict, total=False):
    _: Literal["pageTableRow"]
    cells: list[dict[str, Any] | Any]

class PageCaption(TypedDict, total=False):
    _: Literal["pageCaption"]
    text: dict[str, Any] | Any
    credit: dict[str, Any] | Any

class PageListItemText(TypedDict, total=False):
    _: Literal["pageListItemText"]
    checkbox: bool
    checked: bool
    text: dict[str, Any] | Any

class PageListItemBlocks(TypedDict, total=False):
    _: Literal["pageListItemBlocks"]
    checkbox: bool
    checked: bool
    blocks: list[dict[str, Any] | Any]

class PageListOrderedItemText(TypedDict, total=False):
    _: Literal["pageListOrderedItemText"]
    checkbox: bool
    checked: bool
    num: str
    text: dict[str, Any] | Any
    value: int
    type: str

class PageListOrderedItemBlocks(TypedDict, total=False):
    _: Literal["pageListOrderedItemBlocks"]
    checkbox: bool
    checked: bool
    num: str
    blocks: list[dict[str, Any] | Any]
    value: int
    type: str

class PageRelatedArticle(TypedDict, total=False):
    _: Literal["pageRelatedArticle"]
    url: str
    webpage_id: int
    title: str
    description: str
    photo_id: int
    author: str
    published_date: int

class Page(TypedDict, total=False):
    _: Literal["page"]
    part: bool
    rtl: bool
    v2: bool
    url: str
    blocks: list[dict[str, Any] | Any]
    photos: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]
    views: int

class HelpSupportName(TypedDict, total=False):
    _: Literal["help.supportName"]
    name: str

class HelpUserInfoEmpty(TypedDict, total=False):
    _: Literal["help.userInfoEmpty"]

class HelpUserInfo(TypedDict, total=False):
    _: Literal["help.userInfo"]
    message: str
    entities: list[dict[str, Any] | Any]
    author: str
    date: int

class PollAnswer(TypedDict, total=False):
    _: Literal["pollAnswer"]
    text: dict[str, Any] | Any
    option: bytes
    media: dict[str, Any] | Any
    added_by: dict[str, Any] | Any
    date: int

class InputPollAnswer(TypedDict, total=False):
    _: Literal["inputPollAnswer"]
    text: dict[str, Any] | Any
    media: dict[str, Any] | Any

class Poll(TypedDict, total=False):
    _: Literal["poll"]
    id: int
    closed: bool
    public_voters: bool
    multiple_choice: bool
    quiz: bool
    open_answers: bool
    revoting_disabled: bool
    shuffle_answers: bool
    hide_results_until_close: bool
    creator: bool
    subscribers_only: bool
    question: dict[str, Any] | Any
    answers: list[dict[str, Any] | Any]
    close_period: int
    close_date: int
    countries_iso2: list[str]
    hash: int

class PollAnswerVoters(TypedDict, total=False):
    _: Literal["pollAnswerVoters"]
    chosen: bool
    correct: bool
    option: bytes
    voters: int
    recent_voters: list[dict[str, Any] | Any]

class PollResults(TypedDict, total=False):
    _: Literal["pollResults"]
    min: bool
    has_unread_votes: bool
    can_view_stats: bool
    results: list[dict[str, Any] | Any]
    total_voters: int
    recent_voters: list[dict[str, Any] | Any]
    solution: str
    solution_entities: list[dict[str, Any] | Any]
    solution_media: dict[str, Any] | Any

class ChatOnlines(TypedDict, total=False):
    _: Literal["chatOnlines"]
    onlines: int

class StatsURL(TypedDict, total=False):
    _: Literal["statsURL"]
    url: str

class ChatAdminRights(TypedDict, total=False):
    _: Literal["chatAdminRights"]
    change_info: bool
    post_messages: bool
    edit_messages: bool
    delete_messages: bool
    ban_users: bool
    invite_users: bool
    pin_messages: bool
    add_admins: bool
    anonymous: bool
    manage_call: bool
    other: bool
    manage_topics: bool
    post_stories: bool
    edit_stories: bool
    delete_stories: bool
    manage_direct_messages: bool
    manage_ranks: bool
    manage_linked_peers: bool
    manage_welcome_messages: bool

class ChatBannedRights(TypedDict, total=False):
    _: Literal["chatBannedRights"]
    view_messages: bool
    send_messages: bool
    send_media: bool
    send_stickers: bool
    send_gifs: bool
    send_games: bool
    send_inline: bool
    embed_links: bool
    send_polls: bool
    change_info: bool
    invite_users: bool
    pin_messages: bool
    manage_topics: bool
    send_photos: bool
    send_videos: bool
    send_roundvideos: bool
    send_audios: bool
    send_voices: bool
    send_docs: bool
    send_plain: bool
    edit_rank: bool
    send_reactions: bool
    manage_linked_peers: bool
    until_date: int

class InputWallPaper(TypedDict, total=False):
    _: Literal["inputWallPaper"]
    id: int
    access_hash: int

class InputWallPaperSlug(TypedDict, total=False):
    _: Literal["inputWallPaperSlug"]
    slug: str

class InputWallPaperNoFile(TypedDict, total=False):
    _: Literal["inputWallPaperNoFile"]
    id: int

class AccountWallPapersNotModified(TypedDict, total=False):
    _: Literal["account.wallPapersNotModified"]

class AccountWallPapers(TypedDict, total=False):
    _: Literal["account.wallPapers"]
    hash: int
    wallpapers: list[dict[str, Any] | Any]

class CodeSettings(TypedDict, total=False):
    _: Literal["codeSettings"]
    allow_flashcall: bool
    current_number: bool
    allow_app_hash: bool
    allow_missed_call: bool
    allow_firebase: bool
    unknown_number: bool
    logout_tokens: list[bytes]
    token: str
    app_sandbox: bool

class WallPaperSettings(TypedDict, total=False):
    _: Literal["wallPaperSettings"]
    blur: bool
    motion: bool
    background_color: int
    second_background_color: int
    third_background_color: int
    fourth_background_color: int
    intensity: int
    rotation: int
    emoticon: str

class AutoDownloadSettings(TypedDict, total=False):
    _: Literal["autoDownloadSettings"]
    disabled: bool
    video_preload_large: bool
    audio_preload_next: bool
    phonecalls_less_data: bool
    stories_preload: bool
    photo_size_max: int
    video_size_max: int
    file_size_max: int
    video_upload_maxbitrate: int
    small_queue_active_operations_max: int
    large_queue_active_operations_max: int

class AccountAutoDownloadSettings(TypedDict, total=False):
    _: Literal["account.autoDownloadSettings"]
    low: dict[str, Any] | Any
    medium: dict[str, Any] | Any
    high: dict[str, Any] | Any

class EmojiKeyword(TypedDict, total=False):
    _: Literal["emojiKeyword"]
    keyword: str
    emoticons: list[str]

class EmojiKeywordDeleted(TypedDict, total=False):
    _: Literal["emojiKeywordDeleted"]
    keyword: str
    emoticons: list[str]

class EmojiKeywordsDifference(TypedDict, total=False):
    _: Literal["emojiKeywordsDifference"]
    lang_code: str
    from_version: int
    version: int
    keywords: list[dict[str, Any] | Any]

class EmojiURL(TypedDict, total=False):
    _: Literal["emojiURL"]
    url: str

class EmojiLanguage(TypedDict, total=False):
    _: Literal["emojiLanguage"]
    lang_code: str

class Folder(TypedDict, total=False):
    _: Literal["folder"]
    autofill_new_broadcasts: bool
    autofill_public_groups: bool
    autofill_new_correspondents: bool
    id: int
    title: str
    photo: dict[str, Any] | Any

class InputFolderPeer(TypedDict, total=False):
    _: Literal["inputFolderPeer"]
    peer: dict[str, Any] | Any
    folder_id: int

class FolderPeer(TypedDict, total=False):
    _: Literal["folderPeer"]
    peer: dict[str, Any] | Any
    folder_id: int

class MessagesSearchCounter(TypedDict, total=False):
    _: Literal["messages.searchCounter"]
    inexact: bool
    filter: dict[str, Any] | Any
    count: int

class UrlAuthResultRequest(TypedDict, total=False):
    _: Literal["urlAuthResultRequest"]
    request_write_access: bool
    request_phone_number: bool
    match_codes_first: bool
    is_app: bool
    request_wallet: bool
    bot: dict[str, Any] | Any
    domain: str
    browser: str
    platform: str
    ip: str
    region: str
    match_codes: list[str]
    user_id_hint: int
    verified_app_name: str
    tc_session_id: int
    tc_client_id: str

class UrlAuthResultAccepted(TypedDict, total=False):
    _: Literal["urlAuthResultAccepted"]
    url: str

class UrlAuthResultDefault(TypedDict, total=False):
    _: Literal["urlAuthResultDefault"]

class ChannelLocationEmpty(TypedDict, total=False):
    _: Literal["channelLocationEmpty"]

class ChannelLocation(TypedDict, total=False):
    _: Literal["channelLocation"]
    geo_point: dict[str, Any] | Any
    address: str

class PeerLocated(TypedDict, total=False):
    _: Literal["peerLocated"]
    peer: dict[str, Any] | Any
    expires: int
    distance: int

class PeerSelfLocated(TypedDict, total=False):
    _: Literal["peerSelfLocated"]
    expires: int

class RestrictionReason(TypedDict, total=False):
    _: Literal["restrictionReason"]
    platform: str
    reason: str
    text: str

class InputTheme(TypedDict, total=False):
    _: Literal["inputTheme"]
    id: int
    access_hash: int

class InputThemeSlug(TypedDict, total=False):
    _: Literal["inputThemeSlug"]
    slug: str

class Theme(TypedDict, total=False):
    _: Literal["theme"]
    creator: bool
    default: bool
    for_chat: bool
    id: int
    access_hash: int
    slug: str
    title: str
    document: dict[str, Any] | Any
    settings: list[dict[str, Any] | Any]
    emoticon: str
    installs_count: int

class AccountThemesNotModified(TypedDict, total=False):
    _: Literal["account.themesNotModified"]

class AccountThemes(TypedDict, total=False):
    _: Literal["account.themes"]
    hash: int
    themes: list[dict[str, Any] | Any]

class AuthLoginToken(TypedDict, total=False):
    _: Literal["auth.loginToken"]
    expires: int
    token: bytes

class AuthLoginTokenMigrateTo(TypedDict, total=False):
    _: Literal["auth.loginTokenMigrateTo"]
    dc_id: int
    token: bytes

class AuthLoginTokenSuccess(TypedDict, total=False):
    _: Literal["auth.loginTokenSuccess"]
    authorization: dict[str, Any] | Any

class AccountContentSettings(TypedDict, total=False):
    _: Literal["account.contentSettings"]
    sensitive_enabled: bool
    sensitive_can_change: bool

class MessagesInactiveChats(TypedDict, total=False):
    _: Literal["messages.inactiveChats"]
    dates: list[int]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class BaseThemeClassic(TypedDict, total=False):
    _: Literal["baseThemeClassic"]

class BaseThemeDay(TypedDict, total=False):
    _: Literal["baseThemeDay"]

class BaseThemeNight(TypedDict, total=False):
    _: Literal["baseThemeNight"]

class BaseThemeTinted(TypedDict, total=False):
    _: Literal["baseThemeTinted"]

class BaseThemeArctic(TypedDict, total=False):
    _: Literal["baseThemeArctic"]

class InputThemeSettings(TypedDict, total=False):
    _: Literal["inputThemeSettings"]
    message_colors_animated: bool
    base_theme: dict[str, Any] | Any
    accent_color: int
    outbox_accent_color: int
    message_colors: list[int]
    wallpaper: dict[str, Any] | Any
    wallpaper_settings: dict[str, Any] | Any

class ThemeSettings(TypedDict, total=False):
    _: Literal["themeSettings"]
    message_colors_animated: bool
    base_theme: dict[str, Any] | Any
    accent_color: int
    outbox_accent_color: int
    message_colors: list[int]
    wallpaper: dict[str, Any] | Any

class WebPageAttributeTheme(TypedDict, total=False):
    _: Literal["webPageAttributeTheme"]
    documents: list[dict[str, Any] | Any]
    settings: dict[str, Any] | Any

class WebPageAttributeStory(TypedDict, total=False):
    _: Literal["webPageAttributeStory"]
    peer: dict[str, Any] | Any
    id: int
    story: dict[str, Any] | Any

class WebPageAttributeStickerSet(TypedDict, total=False):
    _: Literal["webPageAttributeStickerSet"]
    emojis: bool
    text_color: bool
    stickers: list[dict[str, Any] | Any]

class WebPageAttributeUniqueStarGift(TypedDict, total=False):
    _: Literal["webPageAttributeUniqueStarGift"]
    gift: dict[str, Any] | Any

class WebPageAttributeStarGiftCollection(TypedDict, total=False):
    _: Literal["webPageAttributeStarGiftCollection"]
    icons: list[dict[str, Any] | Any]

class WebPageAttributeStarGiftAuction(TypedDict, total=False):
    _: Literal["webPageAttributeStarGiftAuction"]
    gift: dict[str, Any] | Any
    end_date: int

class WebPageAttributeAiComposeTone(TypedDict, total=False):
    _: Literal["webPageAttributeAiComposeTone"]
    emoji_id: int

class MessagesVotesList(TypedDict, total=False):
    _: Literal["messages.votesList"]
    count: int
    votes: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class BankCardOpenUrl(TypedDict, total=False):
    _: Literal["bankCardOpenUrl"]
    url: str
    name: str

class PaymentsBankCardData(TypedDict, total=False):
    _: Literal["payments.bankCardData"]
    title: str
    open_urls: list[dict[str, Any] | Any]

class DialogFilter(TypedDict, total=False):
    _: Literal["dialogFilter"]
    contacts: bool
    non_contacts: bool
    groups: bool
    broadcasts: bool
    bots: bool
    exclude_muted: bool
    exclude_read: bool
    exclude_archived: bool
    title_noanimate: bool
    id: int
    title: dict[str, Any] | Any
    emoticon: str
    color: int
    pinned_peers: list[dict[str, Any] | Any]
    include_peers: list[dict[str, Any] | Any]
    exclude_peers: list[dict[str, Any] | Any]

class DialogFilterDefault(TypedDict, total=False):
    _: Literal["dialogFilterDefault"]

class DialogFilterChatlist(TypedDict, total=False):
    _: Literal["dialogFilterChatlist"]
    has_my_invites: bool
    title_noanimate: bool
    id: int
    title: dict[str, Any] | Any
    emoticon: str
    color: int
    pinned_peers: list[dict[str, Any] | Any]
    include_peers: list[dict[str, Any] | Any]

class DialogFilterSuggested(TypedDict, total=False):
    _: Literal["dialogFilterSuggested"]
    filter: dict[str, Any] | Any
    description: str

class StatsDateRangeDays(TypedDict, total=False):
    _: Literal["statsDateRangeDays"]
    min_date: int
    max_date: int

class StatsAbsValueAndPrev(TypedDict, total=False):
    _: Literal["statsAbsValueAndPrev"]
    current: float
    previous: float

class StatsPercentValue(TypedDict, total=False):
    _: Literal["statsPercentValue"]
    part: float
    total: float

class StatsGraphAsync(TypedDict, total=False):
    _: Literal["statsGraphAsync"]
    token: str

class StatsGraphError(TypedDict, total=False):
    _: Literal["statsGraphError"]
    error: str

class StatsGraph(TypedDict, total=False):
    _: Literal["statsGraph"]
    json: dict[str, Any] | Any
    zoom_token: str

class StatsBroadcastStats(TypedDict, total=False):
    _: Literal["stats.broadcastStats"]
    period: dict[str, Any] | Any
    followers: dict[str, Any] | Any
    views_per_post: dict[str, Any] | Any
    shares_per_post: dict[str, Any] | Any
    reactions_per_post: dict[str, Any] | Any
    views_per_story: dict[str, Any] | Any
    shares_per_story: dict[str, Any] | Any
    reactions_per_story: dict[str, Any] | Any
    enabled_notifications: dict[str, Any] | Any
    growth_graph: dict[str, Any] | Any
    followers_graph: dict[str, Any] | Any
    mute_graph: dict[str, Any] | Any
    top_hours_graph: dict[str, Any] | Any
    interactions_graph: dict[str, Any] | Any
    iv_interactions_graph: dict[str, Any] | Any
    views_by_source_graph: dict[str, Any] | Any
    new_followers_by_source_graph: dict[str, Any] | Any
    languages_graph: dict[str, Any] | Any
    reactions_by_emotion_graph: dict[str, Any] | Any
    story_interactions_graph: dict[str, Any] | Any
    story_reactions_by_emotion_graph: dict[str, Any] | Any
    recent_posts_interactions: list[dict[str, Any] | Any]

class HelpPromoDataEmpty(TypedDict, total=False):
    _: Literal["help.promoDataEmpty"]
    expires: int

class HelpPromoData(TypedDict, total=False):
    _: Literal["help.promoData"]
    proxy: bool
    expires: int
    peer: dict[str, Any] | Any
    psa_type: str
    psa_message: str
    pending_suggestions: list[str]
    dismissed_suggestions: list[str]
    custom_pending_suggestion: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class VideoSize(TypedDict, total=False):
    _: Literal["videoSize"]
    type: str
    w: int
    h: int
    size: int
    video_start_ts: float

class VideoSizeEmojiMarkup(TypedDict, total=False):
    _: Literal["videoSizeEmojiMarkup"]
    emoji_id: int
    background_colors: list[int]

class VideoSizeStickerMarkup(TypedDict, total=False):
    _: Literal["videoSizeStickerMarkup"]
    stickerset: dict[str, Any] | Any
    sticker_id: int
    background_colors: list[int]

class StatsGroupTopPoster(TypedDict, total=False):
    _: Literal["statsGroupTopPoster"]
    user_id: int
    messages: int
    avg_chars: int

class StatsGroupTopAdmin(TypedDict, total=False):
    _: Literal["statsGroupTopAdmin"]
    user_id: int
    deleted: int
    kicked: int
    banned: int

class StatsGroupTopInviter(TypedDict, total=False):
    _: Literal["statsGroupTopInviter"]
    user_id: int
    invitations: int

class StatsMegagroupStats(TypedDict, total=False):
    _: Literal["stats.megagroupStats"]
    period: dict[str, Any] | Any
    members: dict[str, Any] | Any
    messages: dict[str, Any] | Any
    viewers: dict[str, Any] | Any
    posters: dict[str, Any] | Any
    growth_graph: dict[str, Any] | Any
    members_graph: dict[str, Any] | Any
    new_members_by_source_graph: dict[str, Any] | Any
    languages_graph: dict[str, Any] | Any
    messages_graph: dict[str, Any] | Any
    actions_graph: dict[str, Any] | Any
    top_hours_graph: dict[str, Any] | Any
    weekdays_graph: dict[str, Any] | Any
    top_posters: list[dict[str, Any] | Any]
    top_admins: list[dict[str, Any] | Any]
    top_inviters: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class GlobalPrivacySettings(TypedDict, total=False):
    _: Literal["globalPrivacySettings"]
    archive_and_mute_new_noncontact_peers: bool
    keep_archived_unmuted: bool
    keep_archived_folders: bool
    hide_read_marks: bool
    new_noncontact_peers_require_premium: bool
    display_gifts_button: bool
    noncontact_peers_paid_stars: int
    disallowed_gifts: dict[str, Any] | Any

class HelpCountryCode(TypedDict, total=False):
    _: Literal["help.countryCode"]
    country_code: str
    prefixes: list[str]
    patterns: list[str]

class HelpCountry(TypedDict, total=False):
    _: Literal["help.country"]
    hidden: bool
    iso2: str
    default_name: str
    name: str
    country_codes: list[dict[str, Any] | Any]

class HelpCountriesListNotModified(TypedDict, total=False):
    _: Literal["help.countriesListNotModified"]

class HelpCountriesList(TypedDict, total=False):
    _: Literal["help.countriesList"]
    countries: list[dict[str, Any] | Any]
    hash: int

class MessageViews(TypedDict, total=False):
    _: Literal["messageViews"]
    views: int
    forwards: int
    replies: dict[str, Any] | Any

class MessagesMessageViews(TypedDict, total=False):
    _: Literal["messages.messageViews"]
    views: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesDiscussionMessage(TypedDict, total=False):
    _: Literal["messages.discussionMessage"]
    messages: list[dict[str, Any] | Any]
    max_id: int
    read_inbox_max_id: int
    read_outbox_max_id: int
    unread_count: int
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessageReplyHeader(TypedDict, total=False):
    _: Literal["messageReplyHeader"]
    reply_to_scheduled: bool
    forum_topic: bool
    quote: bool
    reply_to_ephemeral: bool
    reply_to_msg_id: int
    reply_to_peer_id: dict[str, Any] | Any
    reply_from: dict[str, Any] | Any
    reply_media: dict[str, Any] | Any
    reply_to_top_id: int
    quote_text: str
    quote_entities: list[dict[str, Any] | Any]
    quote_offset: int
    todo_item_id: int
    poll_option: bytes
    quote_rich: list[dict[str, Any] | Any]

class MessageReplyStoryHeader(TypedDict, total=False):
    _: Literal["messageReplyStoryHeader"]
    peer: dict[str, Any] | Any
    story_id: int

class MessageReplies(TypedDict, total=False):
    _: Literal["messageReplies"]
    comments: bool
    replies: int
    replies_pts: int
    recent_repliers: list[dict[str, Any] | Any]
    channel_id: int
    max_id: int
    read_max_id: int

class PeerBlocked(TypedDict, total=False):
    _: Literal["peerBlocked"]
    peer_id: dict[str, Any] | Any
    date: int

class StatsMessageStats(TypedDict, total=False):
    _: Literal["stats.messageStats"]
    views_graph: dict[str, Any] | Any
    reactions_by_emotion_graph: dict[str, Any] | Any

class GroupCallDiscarded(TypedDict, total=False):
    _: Literal["groupCallDiscarded"]
    id: int
    access_hash: int
    duration: int

class GroupCall(TypedDict, total=False):
    _: Literal["groupCall"]
    join_muted: bool
    can_change_join_muted: bool
    join_date_asc: bool
    schedule_start_subscribed: bool
    can_start_video: bool
    record_video_active: bool
    rtmp_stream: bool
    listeners_hidden: bool
    conference: bool
    creator: bool
    messages_enabled: bool
    can_change_messages_enabled: bool
    min: bool
    id: int
    access_hash: int
    participants_count: int
    title: str
    stream_dc_id: int
    record_start_date: int
    schedule_date: int
    unmuted_video_count: int
    unmuted_video_limit: int
    version: int
    invite_link: str
    send_paid_messages_stars: int
    default_send_as: dict[str, Any] | Any

class InputGroupCall(TypedDict, total=False):
    _: Literal["inputGroupCall"]
    id: int
    access_hash: int

class InputGroupCallSlug(TypedDict, total=False):
    _: Literal["inputGroupCallSlug"]
    slug: str

class InputGroupCallInviteMessage(TypedDict, total=False):
    _: Literal["inputGroupCallInviteMessage"]
    msg_id: int

class GroupCallParticipant(TypedDict, total=False):
    _: Literal["groupCallParticipant"]
    muted: bool
    left: bool
    can_self_unmute: bool
    just_joined: bool
    versioned: bool
    min: bool
    muted_by_you: bool
    volume_by_admin: bool
    self: bool
    video_joined: bool
    peer: dict[str, Any] | Any
    date: int
    active_date: int
    source: int
    volume: int
    about: str
    raise_hand_rating: int
    video: dict[str, Any] | Any
    presentation: dict[str, Any] | Any
    paid_stars_total: int

class PhoneGroupCall(TypedDict, total=False):
    _: Literal["phone.groupCall"]
    call: dict[str, Any] | Any
    participants: list[dict[str, Any] | Any]
    participants_next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PhoneGroupParticipants(TypedDict, total=False):
    _: Literal["phone.groupParticipants"]
    count: int
    participants: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    version: int

class InlineQueryPeerTypeSameBotPM(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypeSameBotPM"]

class InlineQueryPeerTypePM(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypePM"]

class InlineQueryPeerTypeChat(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypeChat"]

class InlineQueryPeerTypeMegagroup(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypeMegagroup"]

class InlineQueryPeerTypeBroadcast(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypeBroadcast"]

class InlineQueryPeerTypeBotPM(TypedDict, total=False):
    _: Literal["inlineQueryPeerTypeBotPM"]

class MessagesHistoryImport(TypedDict, total=False):
    _: Literal["messages.historyImport"]
    id: int

class MessagesHistoryImportParsed(TypedDict, total=False):
    _: Literal["messages.historyImportParsed"]
    pm: bool
    group: bool
    title: str

class MessagesAffectedFoundMessages(TypedDict, total=False):
    _: Literal["messages.affectedFoundMessages"]
    pts: int
    pts_count: int
    offset: int
    messages: list[int]

class ChatInviteImporter(TypedDict, total=False):
    _: Literal["chatInviteImporter"]
    requested: bool
    via_chatlist: bool
    user_id: int
    date: int
    about: str
    approved_by: int

class MessagesExportedChatInvites(TypedDict, total=False):
    _: Literal["messages.exportedChatInvites"]
    count: int
    invites: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesExportedChatInvite(TypedDict, total=False):
    _: Literal["messages.exportedChatInvite"]
    invite: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class MessagesExportedChatInviteReplaced(TypedDict, total=False):
    _: Literal["messages.exportedChatInviteReplaced"]
    invite: dict[str, Any] | Any
    new_invite: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class MessagesChatInviteImporters(TypedDict, total=False):
    _: Literal["messages.chatInviteImporters"]
    count: int
    importers: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChatAdminWithInvites(TypedDict, total=False):
    _: Literal["chatAdminWithInvites"]
    admin_id: int
    invites_count: int
    revoked_invites_count: int

class MessagesChatAdminsWithInvites(TypedDict, total=False):
    _: Literal["messages.chatAdminsWithInvites"]
    admins: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesCheckedHistoryImportPeer(TypedDict, total=False):
    _: Literal["messages.checkedHistoryImportPeer"]
    confirm_text: str

class PhoneJoinAsPeers(TypedDict, total=False):
    _: Literal["phone.joinAsPeers"]
    peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PhoneExportedGroupCallInvite(TypedDict, total=False):
    _: Literal["phone.exportedGroupCallInvite"]
    link: str

class GroupCallParticipantVideoSourceGroup(TypedDict, total=False):
    _: Literal["groupCallParticipantVideoSourceGroup"]
    semantics: str
    sources: list[int]

class GroupCallParticipantVideo(TypedDict, total=False):
    _: Literal["groupCallParticipantVideo"]
    paused: bool
    endpoint: str
    source_groups: list[dict[str, Any] | Any]
    audio_source: int

class StickersSuggestedShortName(TypedDict, total=False):
    _: Literal["stickers.suggestedShortName"]
    short_name: str

class BotCommandScopeDefault(TypedDict, total=False):
    _: Literal["botCommandScopeDefault"]

class BotCommandScopeUsers(TypedDict, total=False):
    _: Literal["botCommandScopeUsers"]

class BotCommandScopeChats(TypedDict, total=False):
    _: Literal["botCommandScopeChats"]

class BotCommandScopeChatAdmins(TypedDict, total=False):
    _: Literal["botCommandScopeChatAdmins"]

class BotCommandScopePeer(TypedDict, total=False):
    _: Literal["botCommandScopePeer"]
    peer: dict[str, Any] | Any

class BotCommandScopePeerAdmins(TypedDict, total=False):
    _: Literal["botCommandScopePeerAdmins"]
    peer: dict[str, Any] | Any

class BotCommandScopePeerUser(TypedDict, total=False):
    _: Literal["botCommandScopePeerUser"]
    peer: dict[str, Any] | Any
    user_id: dict[str, Any] | Any

class AccountResetPasswordFailedWait(TypedDict, total=False):
    _: Literal["account.resetPasswordFailedWait"]
    retry_date: int

class AccountResetPasswordRequestedWait(TypedDict, total=False):
    _: Literal["account.resetPasswordRequestedWait"]
    until_date: int

class AccountResetPasswordOk(TypedDict, total=False):
    _: Literal["account.resetPasswordOk"]

class ChatTheme(TypedDict, total=False):
    _: Literal["chatTheme"]
    emoticon: str

class ChatThemeUniqueGift(TypedDict, total=False):
    _: Literal["chatThemeUniqueGift"]
    gift: dict[str, Any] | Any
    theme_settings: list[dict[str, Any] | Any]

class AccountChatThemesNotModified(TypedDict, total=False):
    _: Literal["account.chatThemesNotModified"]

class AccountChatThemes(TypedDict, total=False):
    _: Literal["account.chatThemes"]
    hash: int
    themes: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class SponsoredMessage(TypedDict, total=False):
    _: Literal["sponsoredMessage"]
    recommended: bool
    can_report: bool
    random_id: bytes
    url: str
    title: str
    message: str
    entities: list[dict[str, Any] | Any]
    photo: dict[str, Any] | Any
    media: dict[str, Any] | Any
    color: dict[str, Any] | Any
    button_text: str
    sponsor_info: str
    additional_info: str
    min_display_duration: int
    max_display_duration: int

class MessagesSponsoredMessages(TypedDict, total=False):
    _: Literal["messages.sponsoredMessages"]
    posts_between: int
    start_delay: int
    between_delay: int
    first_after_posts: int
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesSponsoredMessagesEmpty(TypedDict, total=False):
    _: Literal["messages.sponsoredMessagesEmpty"]

class SearchResultsCalendarPeriod(TypedDict, total=False):
    _: Literal["searchResultsCalendarPeriod"]
    date: int
    min_msg_id: int
    max_msg_id: int
    count: int

class MessagesSearchResultsCalendar(TypedDict, total=False):
    _: Literal["messages.searchResultsCalendar"]
    inexact: bool
    count: int
    min_date: int
    min_msg_id: int
    offset_id_offset: int
    periods: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class SearchResultPosition(TypedDict, total=False):
    _: Literal["searchResultPosition"]
    msg_id: int
    date: int
    offset: int

class MessagesSearchResultsPositions(TypedDict, total=False):
    _: Literal["messages.searchResultsPositions"]
    count: int
    positions: list[dict[str, Any] | Any]

class ChannelsSendAsPeers(TypedDict, total=False):
    _: Literal["channels.sendAsPeers"]
    peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class UsersUserFull(TypedDict, total=False):
    _: Literal["users.userFull"]
    full_user: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesPeerSettings(TypedDict, total=False):
    _: Literal["messages.peerSettings"]
    settings: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class AuthLoggedOut(TypedDict, total=False):
    _: Literal["auth.loggedOut"]
    future_auth_token: bytes

class ReactionCount(TypedDict, total=False):
    _: Literal["reactionCount"]
    chosen_order: int
    reaction: dict[str, Any] | Any
    count: int

class MessageReactions(TypedDict, total=False):
    _: Literal["messageReactions"]
    min: bool
    can_see_list: bool
    reactions_as_tags: bool
    results: list[dict[str, Any] | Any]
    recent_reactions: list[dict[str, Any] | Any]
    top_reactors: list[dict[str, Any] | Any]

class MessagesMessageReactionsList(TypedDict, total=False):
    _: Literal["messages.messageReactionsList"]
    count: int
    reactions: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class AvailableReaction(TypedDict, total=False):
    _: Literal["availableReaction"]
    inactive: bool
    premium: bool
    reaction: str
    title: str
    static_icon: dict[str, Any] | Any
    appear_animation: dict[str, Any] | Any
    select_animation: dict[str, Any] | Any
    activate_animation: dict[str, Any] | Any
    effect_animation: dict[str, Any] | Any
    around_animation: dict[str, Any] | Any
    center_icon: dict[str, Any] | Any

class MessagesAvailableReactionsNotModified(TypedDict, total=False):
    _: Literal["messages.availableReactionsNotModified"]

class MessagesAvailableReactions(TypedDict, total=False):
    _: Literal["messages.availableReactions"]
    hash: int
    reactions: list[dict[str, Any] | Any]

class MessagePeerReaction(TypedDict, total=False):
    _: Literal["messagePeerReaction"]
    big: bool
    unread: bool
    my: bool
    peer_id: dict[str, Any] | Any
    date: int
    reaction: dict[str, Any] | Any

class GroupCallStreamChannel(TypedDict, total=False):
    _: Literal["groupCallStreamChannel"]
    channel: int
    scale: int
    last_timestamp_ms: int

class PhoneGroupCallStreamChannels(TypedDict, total=False):
    _: Literal["phone.groupCallStreamChannels"]
    channels: list[dict[str, Any] | Any]

class PhoneGroupCallStreamRtmpUrl(TypedDict, total=False):
    _: Literal["phone.groupCallStreamRtmpUrl"]
    url: str
    key: str

class AttachMenuBotIconColor(TypedDict, total=False):
    _: Literal["attachMenuBotIconColor"]
    name: str
    color: int

class AttachMenuBotIcon(TypedDict, total=False):
    _: Literal["attachMenuBotIcon"]
    name: str
    icon: dict[str, Any] | Any
    colors: list[dict[str, Any] | Any]

class AttachMenuBot(TypedDict, total=False):
    _: Literal["attachMenuBot"]
    inactive: bool
    has_settings: bool
    request_write_access: bool
    show_in_attach_menu: bool
    show_in_side_menu: bool
    side_menu_disclaimer_needed: bool
    bot_id: int
    short_name: str
    peer_types: list[dict[str, Any] | Any]
    icons: list[dict[str, Any] | Any]

class AttachMenuBotsNotModified(TypedDict, total=False):
    _: Literal["attachMenuBotsNotModified"]

class AttachMenuBots(TypedDict, total=False):
    _: Literal["attachMenuBots"]
    hash: int
    bots: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class AttachMenuBotsBot(TypedDict, total=False):
    _: Literal["attachMenuBotsBot"]
    bot: dict[str, Any] | Any
    users: list[dict[str, Any] | Any]

class WebViewResultUrl(TypedDict, total=False):
    _: Literal["webViewResultUrl"]
    fullsize: bool
    fullscreen: bool
    same_origin: bool
    query_id: int
    url: str

class WebViewMessageSent(TypedDict, total=False):
    _: Literal["webViewMessageSent"]
    msg_id: dict[str, Any] | Any

class BotMenuButtonDefault(TypedDict, total=False):
    _: Literal["botMenuButtonDefault"]

class BotMenuButtonCommands(TypedDict, total=False):
    _: Literal["botMenuButtonCommands"]

class BotMenuButton(TypedDict, total=False):
    _: Literal["botMenuButton"]
    text: str
    url: str

class AccountSavedRingtonesNotModified(TypedDict, total=False):
    _: Literal["account.savedRingtonesNotModified"]

class AccountSavedRingtones(TypedDict, total=False):
    _: Literal["account.savedRingtones"]
    hash: int
    ringtones: list[dict[str, Any] | Any]

class NotificationSoundDefault(TypedDict, total=False):
    _: Literal["notificationSoundDefault"]

class NotificationSoundNone(TypedDict, total=False):
    _: Literal["notificationSoundNone"]

class NotificationSoundLocal(TypedDict, total=False):
    _: Literal["notificationSoundLocal"]
    title: str
    data: str

class NotificationSoundRingtone(TypedDict, total=False):
    _: Literal["notificationSoundRingtone"]
    id: int

class AccountSavedRingtone(TypedDict, total=False):
    _: Literal["account.savedRingtone"]

class AccountSavedRingtoneConverted(TypedDict, total=False):
    _: Literal["account.savedRingtoneConverted"]
    document: dict[str, Any] | Any

class AttachMenuPeerTypeSameBotPM(TypedDict, total=False):
    _: Literal["attachMenuPeerTypeSameBotPM"]

class AttachMenuPeerTypeBotPM(TypedDict, total=False):
    _: Literal["attachMenuPeerTypeBotPM"]

class AttachMenuPeerTypePM(TypedDict, total=False):
    _: Literal["attachMenuPeerTypePM"]

class AttachMenuPeerTypeChat(TypedDict, total=False):
    _: Literal["attachMenuPeerTypeChat"]

class AttachMenuPeerTypeBroadcast(TypedDict, total=False):
    _: Literal["attachMenuPeerTypeBroadcast"]

class InputInvoiceMessage(TypedDict, total=False):
    _: Literal["inputInvoiceMessage"]
    peer: dict[str, Any] | Any
    msg_id: int

class InputInvoiceSlug(TypedDict, total=False):
    _: Literal["inputInvoiceSlug"]
    slug: str

class InputInvoicePremiumGiftCode(TypedDict, total=False):
    _: Literal["inputInvoicePremiumGiftCode"]
    purpose: dict[str, Any] | Any
    option: dict[str, Any] | Any

class InputInvoiceStars(TypedDict, total=False):
    _: Literal["inputInvoiceStars"]
    purpose: dict[str, Any] | Any

class InputInvoiceChatInviteSubscription(TypedDict, total=False):
    _: Literal["inputInvoiceChatInviteSubscription"]
    hash: str

class InputInvoiceStarGift(TypedDict, total=False):
    _: Literal["inputInvoiceStarGift"]
    hide_name: bool
    include_upgrade: bool
    peer: dict[str, Any] | Any
    gift_id: int
    message: dict[str, Any] | Any

class InputInvoiceStarGiftUpgrade(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftUpgrade"]
    keep_original_details: bool
    stargift: dict[str, Any] | Any

class InputInvoiceStarGiftTransfer(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftTransfer"]
    stargift: dict[str, Any] | Any
    to_id: dict[str, Any] | Any

class InputInvoicePremiumGiftStars(TypedDict, total=False):
    _: Literal["inputInvoicePremiumGiftStars"]
    user_id: dict[str, Any] | Any
    months: int
    message: dict[str, Any] | Any

class InputInvoiceBusinessBotTransferStars(TypedDict, total=False):
    _: Literal["inputInvoiceBusinessBotTransferStars"]
    bot: dict[str, Any] | Any
    stars: int

class InputInvoiceStarGiftResale(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftResale"]
    ton: bool
    show_name: bool
    slug: str
    to_id: dict[str, Any] | Any
    message: dict[str, Any] | Any

class InputInvoiceStarGiftPrepaidUpgrade(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftPrepaidUpgrade"]
    peer: dict[str, Any] | Any
    hash: str

class InputInvoicePremiumAuthCode(TypedDict, total=False):
    _: Literal["inputInvoicePremiumAuthCode"]
    purpose: dict[str, Any] | Any

class InputInvoiceStarGiftDropOriginalDetails(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftDropOriginalDetails"]
    stargift: dict[str, Any] | Any

class InputInvoiceStarGiftAuctionBid(TypedDict, total=False):
    _: Literal["inputInvoiceStarGiftAuctionBid"]
    hide_name: bool
    update_bid: bool
    peer: dict[str, Any] | Any
    gift_id: int
    bid_amount: int
    message: dict[str, Any] | Any

class PaymentsExportedInvoice(TypedDict, total=False):
    _: Literal["payments.exportedInvoice"]
    url: str

class MessagesTranscribedAudio(TypedDict, total=False):
    _: Literal["messages.transcribedAudio"]
    pending: bool
    transcription_id: int
    text: str
    trial_remains_num: int
    trial_remains_until_date: int

class HelpPremiumPromo(TypedDict, total=False):
    _: Literal["help.premiumPromo"]
    status_text: str
    status_entities: list[dict[str, Any] | Any]
    video_sections: list[str]
    videos: list[dict[str, Any] | Any]
    period_options: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputStorePaymentPremiumSubscription(TypedDict, total=False):
    _: Literal["inputStorePaymentPremiumSubscription"]
    restore: bool
    upgrade: bool

class InputStorePaymentGiftPremium(TypedDict, total=False):
    _: Literal["inputStorePaymentGiftPremium"]
    user_id: dict[str, Any] | Any
    currency: str
    amount: int

class InputStorePaymentPremiumGiftCode(TypedDict, total=False):
    _: Literal["inputStorePaymentPremiumGiftCode"]
    users: list[dict[str, Any] | Any]
    boost_peer: dict[str, Any] | Any
    currency: str
    amount: int
    message: dict[str, Any] | Any

class InputStorePaymentPremiumGiveaway(TypedDict, total=False):
    _: Literal["inputStorePaymentPremiumGiveaway"]
    only_new_subscribers: bool
    winners_are_visible: bool
    boost_peer: dict[str, Any] | Any
    additional_peers: list[dict[str, Any] | Any]
    countries_iso2: list[str]
    prize_description: str
    random_id: int
    until_date: int
    currency: str
    amount: int

class InputStorePaymentStarsTopup(TypedDict, total=False):
    _: Literal["inputStorePaymentStarsTopup"]
    stars: int
    currency: str
    amount: int
    spend_purpose_peer: dict[str, Any] | Any

class InputStorePaymentStarsGift(TypedDict, total=False):
    _: Literal["inputStorePaymentStarsGift"]
    user_id: dict[str, Any] | Any
    stars: int
    currency: str
    amount: int

class InputStorePaymentStarsGiveaway(TypedDict, total=False):
    _: Literal["inputStorePaymentStarsGiveaway"]
    only_new_subscribers: bool
    winners_are_visible: bool
    stars: int
    boost_peer: dict[str, Any] | Any
    additional_peers: list[dict[str, Any] | Any]
    countries_iso2: list[str]
    prize_description: str
    random_id: int
    until_date: int
    currency: str
    amount: int
    users: int

class InputStorePaymentAuthCode(TypedDict, total=False):
    _: Literal["inputStorePaymentAuthCode"]
    restore: bool
    phone_number: str
    phone_code_hash: str
    premium_days: int
    currency: str
    amount: int

class PaymentFormMethod(TypedDict, total=False):
    _: Literal["paymentFormMethod"]
    url: str
    title: str

class EmojiStatusEmpty(TypedDict, total=False):
    _: Literal["emojiStatusEmpty"]

class EmojiStatus(TypedDict, total=False):
    _: Literal["emojiStatus"]
    document_id: int
    until: int

class EmojiStatusCollectible(TypedDict, total=False):
    _: Literal["emojiStatusCollectible"]
    collectible_id: int
    document_id: int
    title: str
    slug: str
    pattern_document_id: int
    center_color: int
    edge_color: int
    pattern_color: int
    text_color: int
    until: int

class InputEmojiStatusCollectible(TypedDict, total=False):
    _: Literal["inputEmojiStatusCollectible"]
    collectible_id: int
    until: int

class AccountEmojiStatusesNotModified(TypedDict, total=False):
    _: Literal["account.emojiStatusesNotModified"]

class AccountEmojiStatuses(TypedDict, total=False):
    _: Literal["account.emojiStatuses"]
    hash: int
    statuses: list[dict[str, Any] | Any]

class ReactionEmpty(TypedDict, total=False):
    _: Literal["reactionEmpty"]

class ReactionEmoji(TypedDict, total=False):
    _: Literal["reactionEmoji"]
    emoticon: str

class ReactionCustomEmoji(TypedDict, total=False):
    _: Literal["reactionCustomEmoji"]
    document_id: int

class ReactionPaid(TypedDict, total=False):
    _: Literal["reactionPaid"]

class ChatReactionsNone(TypedDict, total=False):
    _: Literal["chatReactionsNone"]

class ChatReactionsAll(TypedDict, total=False):
    _: Literal["chatReactionsAll"]
    allow_custom: bool

class ChatReactionsSome(TypedDict, total=False):
    _: Literal["chatReactionsSome"]
    reactions: list[dict[str, Any] | Any]

class MessagesReactionsNotModified(TypedDict, total=False):
    _: Literal["messages.reactionsNotModified"]

class MessagesReactions(TypedDict, total=False):
    _: Literal["messages.reactions"]
    hash: int
    reactions: list[dict[str, Any] | Any]

class EmailVerifyPurposeLoginSetup(TypedDict, total=False):
    _: Literal["emailVerifyPurposeLoginSetup"]
    phone_number: str
    phone_code_hash: str

class EmailVerifyPurposeLoginChange(TypedDict, total=False):
    _: Literal["emailVerifyPurposeLoginChange"]

class EmailVerifyPurposePassport(TypedDict, total=False):
    _: Literal["emailVerifyPurposePassport"]

class EmailVerificationCode(TypedDict, total=False):
    _: Literal["emailVerificationCode"]
    code: str

class EmailVerificationGoogle(TypedDict, total=False):
    _: Literal["emailVerificationGoogle"]
    token: str

class EmailVerificationApple(TypedDict, total=False):
    _: Literal["emailVerificationApple"]
    token: str

class AccountEmailVerified(TypedDict, total=False):
    _: Literal["account.emailVerified"]
    email: str

class AccountEmailVerifiedLogin(TypedDict, total=False):
    _: Literal["account.emailVerifiedLogin"]
    email: str
    sent_code: dict[str, Any] | Any

class PremiumSubscriptionOption(TypedDict, total=False):
    _: Literal["premiumSubscriptionOption"]
    current: bool
    can_purchase_upgrade: bool
    transaction: str
    months: int
    currency: str
    amount: int
    bot_url: str
    store_product: str

class SendAsPeer(TypedDict, total=False):
    _: Literal["sendAsPeer"]
    premium_required: bool
    peer: dict[str, Any] | Any

class MessageExtendedMediaPreview(TypedDict, total=False):
    _: Literal["messageExtendedMediaPreview"]
    w: int
    h: int
    thumb: dict[str, Any] | Any
    video_duration: int

class MessageExtendedMedia(TypedDict, total=False):
    _: Literal["messageExtendedMedia"]
    media: dict[str, Any] | Any

class StickerKeyword(TypedDict, total=False):
    _: Literal["stickerKeyword"]
    document_id: int
    keyword: list[str]

class Username(TypedDict, total=False):
    _: Literal["username"]
    editable: bool
    active: bool
    deletable: bool
    expired: bool
    username: str

class ForumTopicDeleted(TypedDict, total=False):
    _: Literal["forumTopicDeleted"]
    id: int

class ForumTopic(TypedDict, total=False):
    _: Literal["forumTopic"]
    my: bool
    closed: bool
    pinned: bool
    short: bool
    hidden: bool
    title_missing: bool
    id: int
    date: int
    peer: dict[str, Any] | Any
    title: str
    icon_color: int
    icon_emoji_id: int
    top_message: int
    read_inbox_max_id: int
    read_outbox_max_id: int
    unread_count: int
    unread_mentions_count: int
    unread_reactions_count: int
    unread_poll_votes_count: int
    from_id: dict[str, Any] | Any
    notify_settings: dict[str, Any] | Any
    draft: dict[str, Any] | Any

class MessagesForumTopics(TypedDict, total=False):
    _: Literal["messages.forumTopics"]
    order_by_create_date: bool
    top_icons: list[int]
    count: int
    topics: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    pts: int

class DefaultHistoryTTL(TypedDict, total=False):
    _: Literal["defaultHistoryTTL"]
    period: int

class ExportedContactToken(TypedDict, total=False):
    _: Literal["exportedContactToken"]
    url: str
    expires: int

class RequestPeerTypeUser(TypedDict, total=False):
    _: Literal["requestPeerTypeUser"]
    bot: bool
    premium: bool

class RequestPeerTypeChat(TypedDict, total=False):
    _: Literal["requestPeerTypeChat"]
    creator: bool
    bot_participant: bool
    has_username: bool
    forum: bool
    user_admin_rights: dict[str, Any] | Any
    bot_admin_rights: dict[str, Any] | Any

class RequestPeerTypeBroadcast(TypedDict, total=False):
    _: Literal["requestPeerTypeBroadcast"]
    creator: bool
    has_username: bool
    user_admin_rights: dict[str, Any] | Any
    bot_admin_rights: dict[str, Any] | Any

class RequestPeerTypeCreateBot(TypedDict, total=False):
    _: Literal["requestPeerTypeCreateBot"]
    bot_managed: bool
    suggested_name: str
    suggested_username: str

class EmojiListNotModified(TypedDict, total=False):
    _: Literal["emojiListNotModified"]

class EmojiList(TypedDict, total=False):
    _: Literal["emojiList"]
    hash: int
    document_id: list[int]

class EmojiGroup(TypedDict, total=False):
    _: Literal["emojiGroup"]
    title: str
    icon_emoji_id: int
    emoticons: list[str]

class EmojiGroupGreeting(TypedDict, total=False):
    _: Literal["emojiGroupGreeting"]
    title: str
    icon_emoji_id: int
    emoticons: list[str]

class EmojiGroupPremium(TypedDict, total=False):
    _: Literal["emojiGroupPremium"]
    title: str
    icon_emoji_id: int

class MessagesEmojiGroupsNotModified(TypedDict, total=False):
    _: Literal["messages.emojiGroupsNotModified"]

class MessagesEmojiGroups(TypedDict, total=False):
    _: Literal["messages.emojiGroups"]
    hash: int
    groups: list[dict[str, Any] | Any]

class TextWithEntities(TypedDict, total=False):
    _: Literal["textWithEntities"]
    text: str
    entities: list[dict[str, Any] | Any]

class MessagesTranslateResult(TypedDict, total=False):
    _: Literal["messages.translateResult"]
    result: list[dict[str, Any] | Any]

class AutoSaveSettings(TypedDict, total=False):
    _: Literal["autoSaveSettings"]
    photos: bool
    videos: bool
    video_max_size: int

class AutoSaveException(TypedDict, total=False):
    _: Literal["autoSaveException"]
    peer: dict[str, Any] | Any
    settings: dict[str, Any] | Any

class AccountAutoSaveSettings(TypedDict, total=False):
    _: Literal["account.autoSaveSettings"]
    users_settings: dict[str, Any] | Any
    chats_settings: dict[str, Any] | Any
    broadcasts_settings: dict[str, Any] | Any
    exceptions: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class HelpAppConfigNotModified(TypedDict, total=False):
    _: Literal["help.appConfigNotModified"]

class HelpAppConfig(TypedDict, total=False):
    _: Literal["help.appConfig"]
    hash: int
    config: dict[str, Any] | Any

class InputBotAppID(TypedDict, total=False):
    _: Literal["inputBotAppID"]
    id: int
    access_hash: int

class InputBotAppShortName(TypedDict, total=False):
    _: Literal["inputBotAppShortName"]
    bot_id: dict[str, Any] | Any
    short_name: str

class BotAppNotModified(TypedDict, total=False):
    _: Literal["botAppNotModified"]

class BotApp(TypedDict, total=False):
    _: Literal["botApp"]
    id: int
    access_hash: int
    short_name: str
    title: str
    description: str
    photo: dict[str, Any] | Any
    document: dict[str, Any] | Any
    hash: int

class MessagesBotApp(TypedDict, total=False):
    _: Literal["messages.botApp"]
    inactive: bool
    request_write_access: bool
    has_settings: bool
    app: dict[str, Any] | Any

class InlineBotWebView(TypedDict, total=False):
    _: Literal["inlineBotWebView"]
    text: str
    url: str

class ReadParticipantDate(TypedDict, total=False):
    _: Literal["readParticipantDate"]
    user_id: int
    date: int

class InputChatlistDialogFilter(TypedDict, total=False):
    _: Literal["inputChatlistDialogFilter"]
    filter_id: int

class ExportedChatlistInvite(TypedDict, total=False):
    _: Literal["exportedChatlistInvite"]
    title: str
    url: str
    peers: list[dict[str, Any] | Any]

class ChatlistsExportedChatlistInvite(TypedDict, total=False):
    _: Literal["chatlists.exportedChatlistInvite"]
    filter: dict[str, Any] | Any
    invite: dict[str, Any] | Any

class ChatlistsExportedInvites(TypedDict, total=False):
    _: Literal["chatlists.exportedInvites"]
    invites: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChatlistsChatlistInviteAlready(TypedDict, total=False):
    _: Literal["chatlists.chatlistInviteAlready"]
    filter_id: int
    missing_peers: list[dict[str, Any] | Any]
    already_peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChatlistsChatlistInvite(TypedDict, total=False):
    _: Literal["chatlists.chatlistInvite"]
    title_noanimate: bool
    title: dict[str, Any] | Any
    emoticon: str
    peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class ChatlistsChatlistUpdates(TypedDict, total=False):
    _: Literal["chatlists.chatlistUpdates"]
    missing_peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class BotsBotInfo(TypedDict, total=False):
    _: Literal["bots.botInfo"]
    name: str
    about: str
    description: str

class MessagePeerVote(TypedDict, total=False):
    _: Literal["messagePeerVote"]
    peer: dict[str, Any] | Any
    option: bytes
    date: int

class MessagePeerVoteInputOption(TypedDict, total=False):
    _: Literal["messagePeerVoteInputOption"]
    peer: dict[str, Any] | Any
    date: int

class MessagePeerVoteMultiple(TypedDict, total=False):
    _: Literal["messagePeerVoteMultiple"]
    peer: dict[str, Any] | Any
    options: list[bytes]
    date: int

class StoryViews(TypedDict, total=False):
    _: Literal["storyViews"]
    has_viewers: bool
    views_count: int
    forwards_count: int
    reactions: list[dict[str, Any] | Any]
    reactions_count: int
    recent_viewers: list[int]

class StoryItemDeleted(TypedDict, total=False):
    _: Literal["storyItemDeleted"]
    id: int

class StoryItemSkipped(TypedDict, total=False):
    _: Literal["storyItemSkipped"]
    close_friends: bool
    live: bool
    id: int
    date: int
    expire_date: int

class StoryItem(TypedDict, total=False):
    _: Literal["storyItem"]
    pinned: bool
    public: bool
    close_friends: bool
    min: bool
    noforwards: bool
    edited: bool
    contacts: bool
    selected_contacts: bool
    out: bool
    id: int
    date: int
    from_id: dict[str, Any] | Any
    fwd_from: dict[str, Any] | Any
    expire_date: int
    caption: str
    entities: list[dict[str, Any] | Any]
    media: dict[str, Any] | Any
    media_areas: list[dict[str, Any] | Any]
    privacy: list[dict[str, Any] | Any]
    views: dict[str, Any] | Any
    sent_reaction: dict[str, Any] | Any
    albums: list[int]
    music: dict[str, Any] | Any

class StoriesAllStoriesNotModified(TypedDict, total=False):
    _: Literal["stories.allStoriesNotModified"]
    state: str
    stealth_mode: dict[str, Any] | Any

class StoriesAllStories(TypedDict, total=False):
    _: Literal["stories.allStories"]
    has_more: bool
    count: int
    state: str
    peer_stories: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    stealth_mode: dict[str, Any] | Any

class StoriesStories(TypedDict, total=False):
    _: Literal["stories.stories"]
    count: int
    stories: list[dict[str, Any] | Any]
    pinned_to_top: list[int]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class StoryView(TypedDict, total=False):
    _: Literal["storyView"]
    blocked: bool
    blocked_my_stories_from: bool
    user_id: int
    date: int
    reaction: dict[str, Any] | Any

class StoryViewPublicForward(TypedDict, total=False):
    _: Literal["storyViewPublicForward"]
    blocked: bool
    blocked_my_stories_from: bool
    message: dict[str, Any] | Any

class StoryViewPublicRepost(TypedDict, total=False):
    _: Literal["storyViewPublicRepost"]
    blocked: bool
    blocked_my_stories_from: bool
    peer_id: dict[str, Any] | Any
    story: dict[str, Any] | Any

class StoriesStoryViewsList(TypedDict, total=False):
    _: Literal["stories.storyViewsList"]
    count: int
    views_count: int
    forwards_count: int
    reactions_count: int
    views: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class StoriesStoryViews(TypedDict, total=False):
    _: Literal["stories.storyViews"]
    views: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputReplyToMessage(TypedDict, total=False):
    _: Literal["inputReplyToMessage"]
    reply_to_msg_id: int
    top_msg_id: int
    reply_to_peer_id: dict[str, Any] | Any
    quote_text: str
    quote_entities: list[dict[str, Any] | Any]
    quote_offset: int
    monoforum_peer_id: dict[str, Any] | Any
    todo_item_id: int
    poll_option: bytes
    quote_rich: list[dict[str, Any] | Any]

class InputReplyToStory(TypedDict, total=False):
    _: Literal["inputReplyToStory"]
    peer: dict[str, Any] | Any
    story_id: int

class InputReplyToMonoForum(TypedDict, total=False):
    _: Literal["inputReplyToMonoForum"]
    monoforum_peer_id: dict[str, Any] | Any

class InputReplyToEphemeralMessage(TypedDict, total=False):
    _: Literal["inputReplyToEphemeralMessage"]
    id: int

class ExportedStoryLink(TypedDict, total=False):
    _: Literal["exportedStoryLink"]
    link: str

class StoriesStealthMode(TypedDict, total=False):
    _: Literal["storiesStealthMode"]
    active_until_date: int
    cooldown_until_date: int

class MediaAreaCoordinates(TypedDict, total=False):
    _: Literal["mediaAreaCoordinates"]
    x: float
    y: float
    w: float
    h: float
    rotation: float
    radius: float

class MediaAreaVenue(TypedDict, total=False):
    _: Literal["mediaAreaVenue"]
    coordinates: dict[str, Any] | Any
    geo: dict[str, Any] | Any
    title: str
    address: str
    provider: str
    venue_id: str
    venue_type: str

class InputMediaAreaVenue(TypedDict, total=False):
    _: Literal["inputMediaAreaVenue"]
    coordinates: dict[str, Any] | Any
    query_id: int
    result_id: str

class MediaAreaGeoPoint(TypedDict, total=False):
    _: Literal["mediaAreaGeoPoint"]
    coordinates: dict[str, Any] | Any
    geo: dict[str, Any] | Any
    address: dict[str, Any] | Any

class MediaAreaSuggestedReaction(TypedDict, total=False):
    _: Literal["mediaAreaSuggestedReaction"]
    dark: bool
    flipped: bool
    coordinates: dict[str, Any] | Any
    reaction: dict[str, Any] | Any

class MediaAreaChannelPost(TypedDict, total=False):
    _: Literal["mediaAreaChannelPost"]
    coordinates: dict[str, Any] | Any
    channel_id: int
    msg_id: int

class InputMediaAreaChannelPost(TypedDict, total=False):
    _: Literal["inputMediaAreaChannelPost"]
    coordinates: dict[str, Any] | Any
    channel: dict[str, Any] | Any
    msg_id: int

class MediaAreaUrl(TypedDict, total=False):
    _: Literal["mediaAreaUrl"]
    coordinates: dict[str, Any] | Any
    url: str

class MediaAreaWeather(TypedDict, total=False):
    _: Literal["mediaAreaWeather"]
    coordinates: dict[str, Any] | Any
    emoji: str
    temperature_c: float
    color: int

class MediaAreaStarGift(TypedDict, total=False):
    _: Literal["mediaAreaStarGift"]
    coordinates: dict[str, Any] | Any
    slug: str

class PeerStories(TypedDict, total=False):
    _: Literal["peerStories"]
    peer: dict[str, Any] | Any
    max_read_id: int
    stories: list[dict[str, Any] | Any]

class StoriesPeerStories(TypedDict, total=False):
    _: Literal["stories.peerStories"]
    stories: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesWebPage(TypedDict, total=False):
    _: Literal["messages.webPage"]
    webpage: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PremiumGiftCodeOption(TypedDict, total=False):
    _: Literal["premiumGiftCodeOption"]
    users: int
    months: int
    store_product: str
    store_quantity: int
    currency: str
    amount: int

class PaymentsCheckedGiftCode(TypedDict, total=False):
    _: Literal["payments.checkedGiftCode"]
    via_giveaway: bool
    from_id: dict[str, Any] | Any
    giveaway_msg_id: int
    to_id: int
    date: int
    days: int
    used_date: int
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PaymentsGiveawayInfo(TypedDict, total=False):
    _: Literal["payments.giveawayInfo"]
    participating: bool
    preparing_results: bool
    start_date: int
    joined_too_early_date: int
    admin_disallowed_chat_id: int
    disallowed_country: str

class PaymentsGiveawayInfoResults(TypedDict, total=False):
    _: Literal["payments.giveawayInfoResults"]
    winner: bool
    refunded: bool
    start_date: int
    gift_code_slug: str
    stars_prize: int
    finish_date: int
    winners_count: int
    activated_count: int

class PrepaidGiveaway(TypedDict, total=False):
    _: Literal["prepaidGiveaway"]
    id: int
    months: int
    quantity: int
    date: int

class PrepaidStarsGiveaway(TypedDict, total=False):
    _: Literal["prepaidStarsGiveaway"]
    id: int
    stars: int
    quantity: int
    boosts: int
    date: int

class Boost(TypedDict, total=False):
    _: Literal["boost"]
    gift: bool
    giveaway: bool
    unclaimed: bool
    id: str
    user_id: int
    giveaway_msg_id: int
    date: int
    expires: int
    used_gift_slug: str
    multiplier: int
    stars: int

class PremiumBoostsList(TypedDict, total=False):
    _: Literal["premium.boostsList"]
    count: int
    boosts: list[dict[str, Any] | Any]
    next_offset: str
    users: list[dict[str, Any] | Any]

class MyBoost(TypedDict, total=False):
    _: Literal["myBoost"]
    slot: int
    peer: dict[str, Any] | Any
    date: int
    expires: int
    cooldown_until_date: int

class PremiumMyBoosts(TypedDict, total=False):
    _: Literal["premium.myBoosts"]
    my_boosts: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PremiumBoostsStatus(TypedDict, total=False):
    _: Literal["premium.boostsStatus"]
    my_boost: bool
    level: int
    current_level_boosts: int
    boosts: int
    gift_boosts: int
    next_level_boosts: int
    premium_audience: dict[str, Any] | Any
    boost_url: str
    prepaid_giveaways: list[dict[str, Any] | Any]
    my_boost_slots: list[int]

class StoryFwdHeader(TypedDict, total=False):
    _: Literal["storyFwdHeader"]
    modified: bool
    from_name: str
    story_id: int

class PostInteractionCountersMessage(TypedDict, total=False):
    _: Literal["postInteractionCountersMessage"]
    msg_id: int
    views: int
    forwards: int
    reactions: int

class PostInteractionCountersStory(TypedDict, total=False):
    _: Literal["postInteractionCountersStory"]
    story_id: int
    views: int
    forwards: int
    reactions: int

class StatsStoryStats(TypedDict, total=False):
    _: Literal["stats.storyStats"]
    views_graph: dict[str, Any] | Any
    reactions_by_emotion_graph: dict[str, Any] | Any

class PublicForwardMessage(TypedDict, total=False):
    _: Literal["publicForwardMessage"]
    message: dict[str, Any] | Any

class PublicForwardStory(TypedDict, total=False):
    _: Literal["publicForwardStory"]
    peer: dict[str, Any] | Any
    story: dict[str, Any] | Any

class StatsPublicForwards(TypedDict, total=False):
    _: Literal["stats.publicForwards"]
    count: int
    forwards: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PeerColor(TypedDict, total=False):
    _: Literal["peerColor"]
    color: int
    background_emoji_id: int

class PeerColorCollectible(TypedDict, total=False):
    _: Literal["peerColorCollectible"]
    collectible_id: int
    gift_emoji_id: int
    background_emoji_id: int
    accent_color: int
    colors: list[int]
    dark_accent_color: int
    dark_colors: list[int]

class InputPeerColorCollectible(TypedDict, total=False):
    _: Literal["inputPeerColorCollectible"]
    collectible_id: int

class HelpPeerColorSet(TypedDict, total=False):
    _: Literal["help.peerColorSet"]
    colors: list[int]

class HelpPeerColorProfileSet(TypedDict, total=False):
    _: Literal["help.peerColorProfileSet"]
    palette_colors: list[int]
    bg_colors: list[int]
    story_colors: list[int]

class HelpPeerColorOption(TypedDict, total=False):
    _: Literal["help.peerColorOption"]
    hidden: bool
    color_id: int
    colors: dict[str, Any] | Any
    dark_colors: dict[str, Any] | Any
    channel_min_level: int
    group_min_level: int

class HelpPeerColorsNotModified(TypedDict, total=False):
    _: Literal["help.peerColorsNotModified"]

class HelpPeerColors(TypedDict, total=False):
    _: Literal["help.peerColors"]
    hash: int
    colors: list[dict[str, Any] | Any]

class StoryReaction(TypedDict, total=False):
    _: Literal["storyReaction"]
    peer_id: dict[str, Any] | Any
    date: int
    reaction: dict[str, Any] | Any

class StoryReactionPublicForward(TypedDict, total=False):
    _: Literal["storyReactionPublicForward"]
    message: dict[str, Any] | Any

class StoryReactionPublicRepost(TypedDict, total=False):
    _: Literal["storyReactionPublicRepost"]
    peer_id: dict[str, Any] | Any
    story: dict[str, Any] | Any

class StoriesStoryReactionsList(TypedDict, total=False):
    _: Literal["stories.storyReactionsList"]
    count: int
    reactions: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class SavedDialog(TypedDict, total=False):
    _: Literal["savedDialog"]
    pinned: bool
    peer: dict[str, Any] | Any
    top_message: int

class MonoForumDialog(TypedDict, total=False):
    _: Literal["monoForumDialog"]
    unread_mark: bool
    nopaid_messages_exception: bool
    peer: dict[str, Any] | Any
    top_message: int
    read_inbox_max_id: int
    read_outbox_max_id: int
    unread_count: int
    unread_reactions_count: int
    draft: dict[str, Any] | Any

class MessagesSavedDialogs(TypedDict, total=False):
    _: Literal["messages.savedDialogs"]
    dialogs: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesSavedDialogsSlice(TypedDict, total=False):
    _: Literal["messages.savedDialogsSlice"]
    count: int
    dialogs: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesSavedDialogsNotModified(TypedDict, total=False):
    _: Literal["messages.savedDialogsNotModified"]
    count: int

class SavedReactionTag(TypedDict, total=False):
    _: Literal["savedReactionTag"]
    reaction: dict[str, Any] | Any
    title: str
    count: int

class MessagesSavedReactionTagsNotModified(TypedDict, total=False):
    _: Literal["messages.savedReactionTagsNotModified"]

class MessagesSavedReactionTags(TypedDict, total=False):
    _: Literal["messages.savedReactionTags"]
    tags: list[dict[str, Any] | Any]
    hash: int

class OutboxReadDate(TypedDict, total=False):
    _: Literal["outboxReadDate"]
    date: int

class SmsjobsEligibleToJoin(TypedDict, total=False):
    _: Literal["smsjobs.eligibleToJoin"]
    terms_url: str
    monthly_sent_sms: int

class SmsjobsStatus(TypedDict, total=False):
    _: Literal["smsjobs.status"]
    allow_international: bool
    recent_sent: int
    recent_since: int
    recent_remains: int
    total_sent: int
    total_since: int
    last_gift_slug: str
    terms_url: str

class SmsJob(TypedDict, total=False):
    _: Literal["smsJob"]
    job_id: str
    phone_number: str
    text: str

class BusinessWeeklyOpen(TypedDict, total=False):
    _: Literal["businessWeeklyOpen"]
    start_minute: int
    end_minute: int

class BusinessWorkHours(TypedDict, total=False):
    _: Literal["businessWorkHours"]
    open_now: bool
    timezone_id: str
    weekly_open: list[dict[str, Any] | Any]

class BusinessLocation(TypedDict, total=False):
    _: Literal["businessLocation"]
    geo_point: dict[str, Any] | Any
    address: str

class InputBusinessRecipients(TypedDict, total=False):
    _: Literal["inputBusinessRecipients"]
    existing_chats: bool
    new_chats: bool
    contacts: bool
    non_contacts: bool
    exclude_selected: bool
    users: list[dict[str, Any] | Any]

class BusinessRecipients(TypedDict, total=False):
    _: Literal["businessRecipients"]
    existing_chats: bool
    new_chats: bool
    contacts: bool
    non_contacts: bool
    exclude_selected: bool
    users: list[int]

class BusinessAwayMessageScheduleAlways(TypedDict, total=False):
    _: Literal["businessAwayMessageScheduleAlways"]

class BusinessAwayMessageScheduleOutsideWorkHours(TypedDict, total=False):
    _: Literal["businessAwayMessageScheduleOutsideWorkHours"]

class BusinessAwayMessageScheduleCustom(TypedDict, total=False):
    _: Literal["businessAwayMessageScheduleCustom"]
    start_date: int
    end_date: int

class InputBusinessGreetingMessage(TypedDict, total=False):
    _: Literal["inputBusinessGreetingMessage"]
    shortcut_id: int
    recipients: dict[str, Any] | Any
    no_activity_days: int

class BusinessGreetingMessage(TypedDict, total=False):
    _: Literal["businessGreetingMessage"]
    shortcut_id: int
    recipients: dict[str, Any] | Any
    no_activity_days: int

class InputBusinessAwayMessage(TypedDict, total=False):
    _: Literal["inputBusinessAwayMessage"]
    offline_only: bool
    shortcut_id: int
    schedule: dict[str, Any] | Any
    recipients: dict[str, Any] | Any

class BusinessAwayMessage(TypedDict, total=False):
    _: Literal["businessAwayMessage"]
    offline_only: bool
    shortcut_id: int
    schedule: dict[str, Any] | Any
    recipients: dict[str, Any] | Any

class Timezone(TypedDict, total=False):
    _: Literal["timezone"]
    id: str
    name: str
    utc_offset: int

class HelpTimezonesListNotModified(TypedDict, total=False):
    _: Literal["help.timezonesListNotModified"]

class HelpTimezonesList(TypedDict, total=False):
    _: Literal["help.timezonesList"]
    timezones: list[dict[str, Any] | Any]
    hash: int

class QuickReply(TypedDict, total=False):
    _: Literal["quickReply"]
    shortcut_id: int
    shortcut: str
    top_message: int
    count: int

class InputQuickReplyShortcut(TypedDict, total=False):
    _: Literal["inputQuickReplyShortcut"]
    shortcut: str

class InputQuickReplyShortcutId(TypedDict, total=False):
    _: Literal["inputQuickReplyShortcutId"]
    shortcut_id: int

class MessagesQuickReplies(TypedDict, total=False):
    _: Literal["messages.quickReplies"]
    quick_replies: list[dict[str, Any] | Any]
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesQuickRepliesNotModified(TypedDict, total=False):
    _: Literal["messages.quickRepliesNotModified"]

class ConnectedBot(TypedDict, total=False):
    _: Literal["connectedBot"]
    bot_id: int
    recipients: dict[str, Any] | Any
    rights: dict[str, Any] | Any
    device: str
    date: int
    location: str

class AccountConnectedBots(TypedDict, total=False):
    _: Literal["account.connectedBots"]
    connected_bots: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesDialogFilters(TypedDict, total=False):
    _: Literal["messages.dialogFilters"]
    tags_enabled: bool
    filters: list[dict[str, Any] | Any]

class Birthday(TypedDict, total=False):
    _: Literal["birthday"]
    day: int
    month: int
    year: int

class BotBusinessConnection(TypedDict, total=False):
    _: Literal["botBusinessConnection"]
    disabled: bool
    connection_id: str
    user_id: int
    dc_id: int
    date: int
    rights: dict[str, Any] | Any

class InputBusinessIntro(TypedDict, total=False):
    _: Literal["inputBusinessIntro"]
    title: str
    description: str
    sticker: dict[str, Any] | Any

class BusinessIntro(TypedDict, total=False):
    _: Literal["businessIntro"]
    title: str
    description: str
    sticker: dict[str, Any] | Any

class MessagesMyStickers(TypedDict, total=False):
    _: Literal["messages.myStickers"]
    count: int
    sets: list[dict[str, Any] | Any]

class InputCollectibleUsername(TypedDict, total=False):
    _: Literal["inputCollectibleUsername"]
    username: str

class InputCollectiblePhone(TypedDict, total=False):
    _: Literal["inputCollectiblePhone"]
    phone: str

class FragmentCollectibleInfo(TypedDict, total=False):
    _: Literal["fragment.collectibleInfo"]
    purchase_date: int
    currency: str
    amount: int
    crypto_currency: str
    crypto_amount: int
    url: str

class InputBusinessBotRecipients(TypedDict, total=False):
    _: Literal["inputBusinessBotRecipients"]
    existing_chats: bool
    new_chats: bool
    contacts: bool
    non_contacts: bool
    exclude_selected: bool
    users: list[dict[str, Any] | Any]
    exclude_users: list[dict[str, Any] | Any]

class BusinessBotRecipients(TypedDict, total=False):
    _: Literal["businessBotRecipients"]
    existing_chats: bool
    new_chats: bool
    contacts: bool
    non_contacts: bool
    exclude_selected: bool
    users: list[int]
    exclude_users: list[int]

class ContactBirthday(TypedDict, total=False):
    _: Literal["contactBirthday"]
    contact_id: int
    birthday: dict[str, Any] | Any

class ContactsContactBirthdays(TypedDict, total=False):
    _: Literal["contacts.contactBirthdays"]
    contacts: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MissingInvitee(TypedDict, total=False):
    _: Literal["missingInvitee"]
    premium_would_allow_invite: bool
    premium_required_for_pm: bool
    user_id: int

class MessagesInvitedUsers(TypedDict, total=False):
    _: Literal["messages.invitedUsers"]
    updates: dict[str, Any] | Any
    missing_invitees: list[dict[str, Any] | Any]

class InputBusinessChatLink(TypedDict, total=False):
    _: Literal["inputBusinessChatLink"]
    message: str
    entities: list[dict[str, Any] | Any]
    title: str

class BusinessChatLink(TypedDict, total=False):
    _: Literal["businessChatLink"]
    link: str
    message: str
    entities: list[dict[str, Any] | Any]
    title: str
    views: int

class AccountBusinessChatLinks(TypedDict, total=False):
    _: Literal["account.businessChatLinks"]
    links: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class AccountResolvedBusinessChatLinks(TypedDict, total=False):
    _: Literal["account.resolvedBusinessChatLinks"]
    peer: dict[str, Any] | Any
    message: str
    entities: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class RequestedPeerUser(TypedDict, total=False):
    _: Literal["requestedPeerUser"]
    user_id: int
    first_name: str
    last_name: str
    username: str
    photo: dict[str, Any] | Any

class RequestedPeerChat(TypedDict, total=False):
    _: Literal["requestedPeerChat"]
    chat_id: int
    title: str
    photo: dict[str, Any] | Any

class RequestedPeerChannel(TypedDict, total=False):
    _: Literal["requestedPeerChannel"]
    channel_id: int
    title: str
    username: str
    photo: dict[str, Any] | Any

class SponsoredMessageReportOption(TypedDict, total=False):
    _: Literal["sponsoredMessageReportOption"]
    text: str
    option: bytes

class ChannelsSponsoredMessageReportResultChooseOption(TypedDict, total=False):
    _: Literal["channels.sponsoredMessageReportResultChooseOption"]
    title: str
    options: list[dict[str, Any] | Any]

class ChannelsSponsoredMessageReportResultAdsHidden(TypedDict, total=False):
    _: Literal["channels.sponsoredMessageReportResultAdsHidden"]

class ChannelsSponsoredMessageReportResultReported(TypedDict, total=False):
    _: Literal["channels.sponsoredMessageReportResultReported"]

class ReactionNotificationsFromContacts(TypedDict, total=False):
    _: Literal["reactionNotificationsFromContacts"]

class ReactionNotificationsFromAll(TypedDict, total=False):
    _: Literal["reactionNotificationsFromAll"]

class ReactionsNotifySettings(TypedDict, total=False):
    _: Literal["reactionsNotifySettings"]
    messages_notify_from: dict[str, Any] | Any
    stories_notify_from: dict[str, Any] | Any
    poll_votes_notify_from: dict[str, Any] | Any
    sound: dict[str, Any] | Any
    show_previews: bool

class AvailableEffect(TypedDict, total=False):
    _: Literal["availableEffect"]
    premium_required: bool
    id: int
    emoticon: str
    static_icon_id: int
    effect_sticker_id: int
    effect_animation_id: int

class MessagesAvailableEffectsNotModified(TypedDict, total=False):
    _: Literal["messages.availableEffectsNotModified"]

class MessagesAvailableEffects(TypedDict, total=False):
    _: Literal["messages.availableEffects"]
    hash: int
    effects: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]

class FactCheck(TypedDict, total=False):
    _: Literal["factCheck"]
    need_check: bool
    country: str
    text: dict[str, Any] | Any
    hash: int

class StarsTransactionPeerUnsupported(TypedDict, total=False):
    _: Literal["starsTransactionPeerUnsupported"]

class StarsTransactionPeerAppStore(TypedDict, total=False):
    _: Literal["starsTransactionPeerAppStore"]

class StarsTransactionPeerPlayMarket(TypedDict, total=False):
    _: Literal["starsTransactionPeerPlayMarket"]

class StarsTransactionPeerPremiumBot(TypedDict, total=False):
    _: Literal["starsTransactionPeerPremiumBot"]

class StarsTransactionPeerFragment(TypedDict, total=False):
    _: Literal["starsTransactionPeerFragment"]

class StarsTransactionPeer(TypedDict, total=False):
    _: Literal["starsTransactionPeer"]
    peer: dict[str, Any] | Any

class StarsTransactionPeerAds(TypedDict, total=False):
    _: Literal["starsTransactionPeerAds"]

class StarsTransactionPeerAPI(TypedDict, total=False):
    _: Literal["starsTransactionPeerAPI"]

class StarsTopupOption(TypedDict, total=False):
    _: Literal["starsTopupOption"]
    extended: bool
    stars: int
    store_product: str
    currency: str
    amount: int

class StarsTransaction(TypedDict, total=False):
    _: Literal["starsTransaction"]
    refund: bool
    pending: bool
    failed: bool
    gift: bool
    reaction: bool
    stargift_upgrade: bool
    business_transfer: bool
    stargift_resale: bool
    posts_search: bool
    stargift_prepaid_upgrade: bool
    stargift_drop_original_details: bool
    phonegroup_message: bool
    stargift_auction_bid: bool
    offer: bool
    id: str
    amount: dict[str, Any] | Any
    date: int
    peer: dict[str, Any] | Any
    title: str
    description: str
    photo: dict[str, Any] | Any
    transaction_date: int
    transaction_url: str
    bot_payload: bytes
    msg_id: int
    extended_media: list[dict[str, Any] | Any]
    subscription_period: int
    giveaway_post_id: int
    stargift: dict[str, Any] | Any
    floodskip_number: int
    starref_commission_permille: int
    starref_peer: dict[str, Any] | Any
    starref_amount: dict[str, Any] | Any
    paid_messages: int
    premium_gift_months: int
    ads_proceeds_from_date: int
    ads_proceeds_to_date: int

class PaymentsStarsStatus(TypedDict, total=False):
    _: Literal["payments.starsStatus"]
    balance: dict[str, Any] | Any
    subscriptions: list[dict[str, Any] | Any]
    subscriptions_next_offset: str
    subscriptions_missing_balance: int
    history: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class FoundStory(TypedDict, total=False):
    _: Literal["foundStory"]
    peer: dict[str, Any] | Any
    story: dict[str, Any] | Any

class StoriesFoundStories(TypedDict, total=False):
    _: Literal["stories.foundStories"]
    count: int
    stories: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class GeoPointAddress(TypedDict, total=False):
    _: Literal["geoPointAddress"]
    country_iso2: str
    state: str
    city: str
    street: str

class StarsRevenueStatus(TypedDict, total=False):
    _: Literal["starsRevenueStatus"]
    withdrawal_enabled: bool
    current_balance: dict[str, Any] | Any
    available_balance: dict[str, Any] | Any
    overall_revenue: dict[str, Any] | Any
    next_withdrawal_at: int

class PaymentsStarsRevenueStats(TypedDict, total=False):
    _: Literal["payments.starsRevenueStats"]
    top_hours_graph: dict[str, Any] | Any
    revenue_graph: dict[str, Any] | Any
    status: dict[str, Any] | Any
    usd_rate: float

class PaymentsStarsRevenueWithdrawalUrl(TypedDict, total=False):
    _: Literal["payments.starsRevenueWithdrawalUrl"]
    url: str

class PaymentsStarsRevenueAdsAccountUrl(TypedDict, total=False):
    _: Literal["payments.starsRevenueAdsAccountUrl"]
    url: str

class InputStarsTransaction(TypedDict, total=False):
    _: Literal["inputStarsTransaction"]
    refund: bool
    id: str

class StarsGiftOption(TypedDict, total=False):
    _: Literal["starsGiftOption"]
    extended: bool
    stars: int
    store_product: str
    currency: str
    amount: int

class BotsPopularAppBots(TypedDict, total=False):
    _: Literal["bots.popularAppBots"]
    next_offset: str
    users: list[dict[str, Any] | Any]

class BotPreviewMedia(TypedDict, total=False):
    _: Literal["botPreviewMedia"]
    date: int
    media: dict[str, Any] | Any

class BotsPreviewInfo(TypedDict, total=False):
    _: Literal["bots.previewInfo"]
    media: list[dict[str, Any] | Any]
    lang_codes: list[str]

class StarsSubscriptionPricing(TypedDict, total=False):
    _: Literal["starsSubscriptionPricing"]
    period: int
    amount: int

class StarsSubscription(TypedDict, total=False):
    _: Literal["starsSubscription"]
    canceled: bool
    can_refulfill: bool
    missing_balance: bool
    bot_canceled: bool
    id: str
    peer: dict[str, Any] | Any
    until_date: int
    pricing: dict[str, Any] | Any
    chat_invite_hash: str
    title: str
    photo: dict[str, Any] | Any
    invoice_slug: str

class MessageReactor(TypedDict, total=False):
    _: Literal["messageReactor"]
    top: bool
    my: bool
    anonymous: bool
    peer_id: dict[str, Any] | Any
    count: int

class StarsGiveawayOption(TypedDict, total=False):
    _: Literal["starsGiveawayOption"]
    extended: bool
    default: bool
    stars: int
    yearly_boosts: int
    store_product: str
    currency: str
    amount: int
    winners: list[dict[str, Any] | Any]

class StarsGiveawayWinnersOption(TypedDict, total=False):
    _: Literal["starsGiveawayWinnersOption"]
    default: bool
    users: int
    per_user_stars: int

class StarGift(TypedDict, total=False):
    _: Literal["starGift"]
    limited: bool
    sold_out: bool
    birthday: bool
    require_premium: bool
    limited_per_user: bool
    peer_color_available: bool
    auction: bool
    new: bool
    id: int
    sticker: dict[str, Any] | Any
    stars: int
    availability_remains: int
    availability_total: int
    availability_resale: int
    convert_stars: int
    first_sale_date: int
    last_sale_date: int
    upgrade_stars: int
    resell_min_stars: int
    title: str
    released_by: dict[str, Any] | Any
    per_user_total: int
    per_user_remains: int
    locked_until_date: int
    auction_slug: str
    gifts_per_round: int
    auction_start_date: int
    upgrade_variants: int
    background: dict[str, Any] | Any

class StarGiftUnique(TypedDict, total=False):
    _: Literal["starGiftUnique"]
    require_premium: bool
    resale_ton_only: bool
    theme_available: bool
    burned: bool
    crafted: bool
    onchain_sale: bool
    fixed_sale: bool
    my_sale: bool
    offer_min_amount: int
    fee_bps: int
    id: int
    gift_id: int
    title: str
    slug: str
    num: int
    owner_id: dict[str, Any] | Any
    owner_name: str
    owner_address: str
    attributes: list[dict[str, Any] | Any]
    availability_issued: int
    availability_total: int
    gift_address: str
    resell_amount: list[dict[str, Any] | Any]
    released_by: dict[str, Any] | Any
    value_amount: int
    value_currency: str
    value_usd_amount: int
    theme_peer: dict[str, Any] | Any
    peer_color: dict[str, Any] | Any
    host_id: dict[str, Any] | Any
    offer_min_stars: int
    craft_chance_permille: int

class PaymentsStarGiftsNotModified(TypedDict, total=False):
    _: Literal["payments.starGiftsNotModified"]

class PaymentsStarGifts(TypedDict, total=False):
    _: Literal["payments.starGifts"]
    hash: int
    gifts: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessageReportOption(TypedDict, total=False):
    _: Literal["messageReportOption"]
    text: str
    option: bytes

class ReportResultChooseOption(TypedDict, total=False):
    _: Literal["reportResultChooseOption"]
    title: str
    options: list[dict[str, Any] | Any]

class ReportResultAddComment(TypedDict, total=False):
    _: Literal["reportResultAddComment"]
    optional: bool
    option: bytes

class ReportResultReported(TypedDict, total=False):
    _: Literal["reportResultReported"]

class MessagesBotPreparedInlineMessage(TypedDict, total=False):
    _: Literal["messages.botPreparedInlineMessage"]
    id: str
    expire_date: int

class MessagesPreparedInlineMessage(TypedDict, total=False):
    _: Literal["messages.preparedInlineMessage"]
    query_id: int
    result: dict[str, Any] | Any
    peer_types: list[dict[str, Any] | Any]
    cache_time: int
    users: list[dict[str, Any] | Any]

class BotAppSettings(TypedDict, total=False):
    _: Literal["botAppSettings"]
    placeholder_path: bytes
    background_color: int
    background_dark_color: int
    header_color: int
    header_dark_color: int

class StarRefProgram(TypedDict, total=False):
    _: Literal["starRefProgram"]
    bot_id: int
    commission_permille: int
    duration_months: int
    end_date: int
    daily_revenue_per_user: dict[str, Any] | Any

class ConnectedBotStarRef(TypedDict, total=False):
    _: Literal["connectedBotStarRef"]
    revoked: bool
    url: str
    date: int
    bot_id: int
    commission_permille: int
    duration_months: int
    participants: int
    revenue: int

class PaymentsConnectedStarRefBots(TypedDict, total=False):
    _: Literal["payments.connectedStarRefBots"]
    count: int
    connected_bots: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class PaymentsSuggestedStarRefBots(TypedDict, total=False):
    _: Literal["payments.suggestedStarRefBots"]
    count: int
    suggested_bots: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class StarsAmount(TypedDict, total=False):
    _: Literal["starsAmount"]
    amount: int
    nanos: int

class StarsTonAmount(TypedDict, total=False):
    _: Literal["starsTonAmount"]
    amount: int

class MessagesFoundStickersNotModified(TypedDict, total=False):
    _: Literal["messages.foundStickersNotModified"]
    next_offset: int

class MessagesFoundStickers(TypedDict, total=False):
    _: Literal["messages.foundStickers"]
    next_offset: int
    hash: int
    stickers: list[dict[str, Any] | Any]

class BotVerifierSettings(TypedDict, total=False):
    _: Literal["botVerifierSettings"]
    can_modify_custom_description: bool
    icon: int
    company: str
    custom_description: dict[str, Any] | Any

class BotVerification(TypedDict, total=False):
    _: Literal["botVerification"]
    bot_id: int
    icon: int
    description: dict[str, Any] | Any

class StarGiftAttributeModel(TypedDict, total=False):
    _: Literal["starGiftAttributeModel"]
    crafted: bool
    name: str
    document: dict[str, Any] | Any
    rarity: dict[str, Any] | Any

class StarGiftAttributePattern(TypedDict, total=False):
    _: Literal["starGiftAttributePattern"]
    name: str
    document: dict[str, Any] | Any
    rarity: dict[str, Any] | Any

class StarGiftAttributeBackdrop(TypedDict, total=False):
    _: Literal["starGiftAttributeBackdrop"]
    name: str
    backdrop_id: int
    center_color: int
    edge_color: int
    pattern_color: int
    text_color: int
    rarity: dict[str, Any] | Any

class StarGiftAttributeOriginalDetails(TypedDict, total=False):
    _: Literal["starGiftAttributeOriginalDetails"]
    sender_id: dict[str, Any] | Any
    recipient_id: dict[str, Any] | Any
    date: int
    message: dict[str, Any] | Any

class PaymentsStarGiftUpgradePreview(TypedDict, total=False):
    _: Literal["payments.starGiftUpgradePreview"]
    sample_attributes: list[dict[str, Any] | Any]
    prices: list[dict[str, Any] | Any]
    next_prices: list[dict[str, Any] | Any]

class UsersUsers(TypedDict, total=False):
    _: Literal["users.users"]
    users: list[dict[str, Any] | Any]

class UsersUsersSlice(TypedDict, total=False):
    _: Literal["users.usersSlice"]
    count: int
    users: list[dict[str, Any] | Any]

class PaymentsUniqueStarGift(TypedDict, total=False):
    _: Literal["payments.uniqueStarGift"]
    gift: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesWebPagePreview(TypedDict, total=False):
    _: Literal["messages.webPagePreview"]
    media: dict[str, Any] | Any
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class SavedStarGift(TypedDict, total=False):
    _: Literal["savedStarGift"]
    name_hidden: bool
    unsaved: bool
    refunded: bool
    can_upgrade: bool
    pinned_to_top: bool
    upgrade_separate: bool
    from_id: dict[str, Any] | Any
    date: int
    gift: dict[str, Any] | Any
    message: dict[str, Any] | Any
    msg_id: int
    saved_id: int
    convert_stars: int
    upgrade_stars: int
    can_export_at: int
    transfer_stars: int
    can_transfer_at: int
    can_resell_at: int
    collection_id: list[int]
    prepaid_upgrade_hash: str
    drop_original_details_stars: int
    gift_num: int
    can_craft_at: int

class PaymentsSavedStarGifts(TypedDict, total=False):
    _: Literal["payments.savedStarGifts"]
    count: int
    chat_notifications_enabled: bool
    gifts: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputSavedStarGiftUser(TypedDict, total=False):
    _: Literal["inputSavedStarGiftUser"]
    msg_id: int

class InputSavedStarGiftChat(TypedDict, total=False):
    _: Literal["inputSavedStarGiftChat"]
    peer: dict[str, Any] | Any
    saved_id: int

class InputSavedStarGiftSlug(TypedDict, total=False):
    _: Literal["inputSavedStarGiftSlug"]
    slug: str

class PaymentsStarGiftWithdrawalUrl(TypedDict, total=False):
    _: Literal["payments.starGiftWithdrawalUrl"]
    url: str

class PaidReactionPrivacyDefault(TypedDict, total=False):
    _: Literal["paidReactionPrivacyDefault"]

class PaidReactionPrivacyAnonymous(TypedDict, total=False):
    _: Literal["paidReactionPrivacyAnonymous"]

class PaidReactionPrivacyPeer(TypedDict, total=False):
    _: Literal["paidReactionPrivacyPeer"]
    peer: dict[str, Any] | Any

class AccountPaidMessagesRevenue(TypedDict, total=False):
    _: Literal["account.paidMessagesRevenue"]
    stars_amount: int

class RequirementToContactEmpty(TypedDict, total=False):
    _: Literal["requirementToContactEmpty"]

class RequirementToContactPremium(TypedDict, total=False):
    _: Literal["requirementToContactPremium"]

class RequirementToContactPaidMessages(TypedDict, total=False):
    _: Literal["requirementToContactPaidMessages"]
    stars_amount: int

class BusinessBotRights(TypedDict, total=False):
    _: Literal["businessBotRights"]
    reply: bool
    read_messages: bool
    delete_sent_messages: bool
    delete_received_messages: bool
    edit_name: bool
    edit_bio: bool
    edit_profile_photo: bool
    edit_username: bool
    view_gifts: bool
    sell_gifts: bool
    change_gift_settings: bool
    transfer_and_upgrade_gifts: bool
    transfer_stars: bool
    manage_stories: bool

class DisallowedGiftsSettings(TypedDict, total=False):
    _: Literal["disallowedGiftsSettings"]
    disallow_unlimited_stargifts: bool
    disallow_limited_stargifts: bool
    disallow_unique_stargifts: bool
    disallow_premium_gifts: bool
    disallow_stargifts_from_channels: bool

class SponsoredPeer(TypedDict, total=False):
    _: Literal["sponsoredPeer"]
    random_id: bytes
    peer: dict[str, Any] | Any
    sponsor_info: str
    additional_info: str

class ContactsSponsoredPeersEmpty(TypedDict, total=False):
    _: Literal["contacts.sponsoredPeersEmpty"]

class ContactsSponsoredPeers(TypedDict, total=False):
    _: Literal["contacts.sponsoredPeers"]
    peers: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class StarGiftAttributeIdModel(TypedDict, total=False):
    _: Literal["starGiftAttributeIdModel"]
    document_id: int

class StarGiftAttributeIdPattern(TypedDict, total=False):
    _: Literal["starGiftAttributeIdPattern"]
    document_id: int

class StarGiftAttributeIdBackdrop(TypedDict, total=False):
    _: Literal["starGiftAttributeIdBackdrop"]
    backdrop_id: int

class StarGiftAttributeCounter(TypedDict, total=False):
    _: Literal["starGiftAttributeCounter"]
    attribute: dict[str, Any] | Any
    count: int

class PaymentsResaleStarGifts(TypedDict, total=False):
    _: Literal["payments.resaleStarGifts"]
    count: int
    gifts: list[dict[str, Any] | Any]
    next_offset: str
    attributes: list[dict[str, Any] | Any]
    attributes_hash: int
    chats: list[dict[str, Any] | Any]
    counters: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class StoriesCanSendStoryCount(TypedDict, total=False):
    _: Literal["stories.canSendStoryCount"]
    count_remains: int

class PendingSuggestion(TypedDict, total=False):
    _: Literal["pendingSuggestion"]
    suggestion: str
    title: dict[str, Any] | Any
    description: dict[str, Any] | Any
    url: str

class TodoItem(TypedDict, total=False):
    _: Literal["todoItem"]
    id: int
    title: dict[str, Any] | Any

class TodoList(TypedDict, total=False):
    _: Literal["todoList"]
    others_can_append: bool
    others_can_complete: bool
    title: dict[str, Any] | Any
    list: list[dict[str, Any] | Any]

class TodoCompletion(TypedDict, total=False):
    _: Literal["todoCompletion"]
    id: int
    completed_by: dict[str, Any] | Any
    date: int

class SuggestedPost(TypedDict, total=False):
    _: Literal["suggestedPost"]
    accepted: bool
    rejected: bool
    price: dict[str, Any] | Any
    schedule_date: int

class StarsRating(TypedDict, total=False):
    _: Literal["starsRating"]
    level: int
    current_level_stars: int
    stars: int
    next_level_stars: int

class StarGiftCollection(TypedDict, total=False):
    _: Literal["starGiftCollection"]
    collection_id: int
    title: str
    icon: dict[str, Any] | Any
    gifts_count: int
    hash: int

class PaymentsStarGiftCollectionsNotModified(TypedDict, total=False):
    _: Literal["payments.starGiftCollectionsNotModified"]

class PaymentsStarGiftCollections(TypedDict, total=False):
    _: Literal["payments.starGiftCollections"]
    collections: list[dict[str, Any] | Any]

class StoryAlbum(TypedDict, total=False):
    _: Literal["storyAlbum"]
    album_id: int
    title: str
    icon_photo: dict[str, Any] | Any
    icon_video: dict[str, Any] | Any

class StoriesAlbumsNotModified(TypedDict, total=False):
    _: Literal["stories.albumsNotModified"]

class StoriesAlbums(TypedDict, total=False):
    _: Literal["stories.albums"]
    hash: int
    albums: list[dict[str, Any] | Any]

class SearchPostsFlood(TypedDict, total=False):
    _: Literal["searchPostsFlood"]
    query_is_free: bool
    total_daily: int
    remains: int
    wait_till: int
    stars_amount: int

class PaymentsUniqueStarGiftValueInfo(TypedDict, total=False):
    _: Literal["payments.uniqueStarGiftValueInfo"]
    last_sale_on_fragment: bool
    value_is_average: bool
    currency: str
    value: int
    initial_sale_date: int
    initial_sale_stars: int
    initial_sale_price: int
    last_sale_date: int
    last_sale_price: int
    floor_price: int
    average_price: int
    listed_count: int
    fragment_listed_count: int
    fragment_listed_url: str

class ProfileTabPosts(TypedDict, total=False):
    _: Literal["profileTabPosts"]

class ProfileTabGifts(TypedDict, total=False):
    _: Literal["profileTabGifts"]

class ProfileTabMedia(TypedDict, total=False):
    _: Literal["profileTabMedia"]

class ProfileTabFiles(TypedDict, total=False):
    _: Literal["profileTabFiles"]

class ProfileTabMusic(TypedDict, total=False):
    _: Literal["profileTabMusic"]

class ProfileTabVoice(TypedDict, total=False):
    _: Literal["profileTabVoice"]

class ProfileTabLinks(TypedDict, total=False):
    _: Literal["profileTabLinks"]

class ProfileTabGifs(TypedDict, total=False):
    _: Literal["profileTabGifs"]

class UsersSavedMusicNotModified(TypedDict, total=False):
    _: Literal["users.savedMusicNotModified"]
    count: int

class UsersSavedMusic(TypedDict, total=False):
    _: Literal["users.savedMusic"]
    count: int
    documents: list[dict[str, Any] | Any]

class AccountSavedMusicIdsNotModified(TypedDict, total=False):
    _: Literal["account.savedMusicIdsNotModified"]

class AccountSavedMusicIds(TypedDict, total=False):
    _: Literal["account.savedMusicIds"]
    ids: list[int]

class PaymentsCheckCanSendGiftResultOk(TypedDict, total=False):
    _: Literal["payments.checkCanSendGiftResultOk"]

class PaymentsCheckCanSendGiftResultFail(TypedDict, total=False):
    _: Literal["payments.checkCanSendGiftResultFail"]
    reason: dict[str, Any] | Any

class InputChatThemeEmpty(TypedDict, total=False):
    _: Literal["inputChatThemeEmpty"]

class InputChatTheme(TypedDict, total=False):
    _: Literal["inputChatTheme"]
    emoticon: str

class InputChatThemeUniqueGift(TypedDict, total=False):
    _: Literal["inputChatThemeUniqueGift"]
    slug: str

class StarGiftUpgradePrice(TypedDict, total=False):
    _: Literal["starGiftUpgradePrice"]
    date: int
    upgrade_stars: int

class GroupCallMessage(TypedDict, total=False):
    _: Literal["groupCallMessage"]
    from_admin: bool
    id: int
    from_id: dict[str, Any] | Any
    date: int
    message: dict[str, Any] | Any
    paid_message_stars: int

class GroupCallDonor(TypedDict, total=False):
    _: Literal["groupCallDonor"]
    top: bool
    my: bool
    peer_id: dict[str, Any] | Any
    stars: int

class PhoneGroupCallStars(TypedDict, total=False):
    _: Literal["phone.groupCallStars"]
    total_stars: int
    top_donors: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class RecentStory(TypedDict, total=False):
    _: Literal["recentStory"]
    live: bool
    max_id: int

class AuctionBidLevel(TypedDict, total=False):
    _: Literal["auctionBidLevel"]
    pos: int
    amount: int
    date: int

class StarGiftAuctionStateNotModified(TypedDict, total=False):
    _: Literal["starGiftAuctionStateNotModified"]

class StarGiftAuctionState(TypedDict, total=False):
    _: Literal["starGiftAuctionState"]
    version: int
    start_date: int
    end_date: int
    min_bid_amount: int
    bid_levels: list[dict[str, Any] | Any]
    top_bidders: list[int]
    next_round_at: int
    last_gift_num: int
    gifts_left: int
    current_round: int
    total_rounds: int
    rounds: list[dict[str, Any] | Any]

class StarGiftAuctionStateFinished(TypedDict, total=False):
    _: Literal["starGiftAuctionStateFinished"]
    start_date: int
    end_date: int
    average_price: int
    listed_count: int
    fragment_listed_count: int
    fragment_listed_url: str

class StarGiftAuctionUserState(TypedDict, total=False):
    _: Literal["starGiftAuctionUserState"]
    returned: bool
    bid_amount: int
    bid_date: int
    min_bid_amount: int
    bid_peer: dict[str, Any] | Any
    acquired_count: int

class PaymentsStarGiftAuctionState(TypedDict, total=False):
    _: Literal["payments.starGiftAuctionState"]
    gift: dict[str, Any] | Any
    state: dict[str, Any] | Any
    user_state: dict[str, Any] | Any
    timeout: int
    users: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]

class StarGiftAuctionAcquiredGift(TypedDict, total=False):
    _: Literal["starGiftAuctionAcquiredGift"]
    name_hidden: bool
    peer: dict[str, Any] | Any
    date: int
    bid_amount: int
    round: int
    pos: int
    message: dict[str, Any] | Any
    gift_num: int

class PaymentsStarGiftAuctionAcquiredGifts(TypedDict, total=False):
    _: Literal["payments.starGiftAuctionAcquiredGifts"]
    gifts: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]

class StarGiftActiveAuctionState(TypedDict, total=False):
    _: Literal["starGiftActiveAuctionState"]
    gift: dict[str, Any] | Any
    state: dict[str, Any] | Any
    user_state: dict[str, Any] | Any

class PaymentsStarGiftActiveAuctionsNotModified(TypedDict, total=False):
    _: Literal["payments.starGiftActiveAuctionsNotModified"]

class PaymentsStarGiftActiveAuctions(TypedDict, total=False):
    _: Literal["payments.starGiftActiveAuctions"]
    auctions: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]

class InputStarGiftAuction(TypedDict, total=False):
    _: Literal["inputStarGiftAuction"]
    gift_id: int

class InputStarGiftAuctionSlug(TypedDict, total=False):
    _: Literal["inputStarGiftAuctionSlug"]
    slug: str

class Passkey(TypedDict, total=False):
    _: Literal["passkey"]
    id: str
    name: str
    date: int
    software_emoji_id: int
    last_usage_date: int

class AccountPasskeys(TypedDict, total=False):
    _: Literal["account.passkeys"]
    passkeys: list[dict[str, Any] | Any]

class AccountPasskeyRegistrationOptions(TypedDict, total=False):
    _: Literal["account.passkeyRegistrationOptions"]
    options: dict[str, Any] | Any

class AuthPasskeyLoginOptions(TypedDict, total=False):
    _: Literal["auth.passkeyLoginOptions"]
    options: dict[str, Any] | Any

class InputPasskeyResponseRegister(TypedDict, total=False):
    _: Literal["inputPasskeyResponseRegister"]
    client_data: dict[str, Any] | Any
    attestation_data: bytes

class InputPasskeyResponseLogin(TypedDict, total=False):
    _: Literal["inputPasskeyResponseLogin"]
    client_data: dict[str, Any] | Any
    authenticator_data: bytes
    signature: bytes
    user_handle: str

class InputPasskeyCredentialPublicKey(TypedDict, total=False):
    _: Literal["inputPasskeyCredentialPublicKey"]
    id: str
    raw_id: str
    response: dict[str, Any] | Any

class StarGiftBackground(TypedDict, total=False):
    _: Literal["starGiftBackground"]
    center_color: int
    edge_color: int
    text_color: int

class StarGiftAuctionRound(TypedDict, total=False):
    _: Literal["starGiftAuctionRound"]
    num: int
    duration: int

class StarGiftAuctionRoundExtendable(TypedDict, total=False):
    _: Literal["starGiftAuctionRoundExtendable"]
    num: int
    duration: int
    extend_top: int
    extend_window: int

class PaymentsStarGiftUpgradeAttributes(TypedDict, total=False):
    _: Literal["payments.starGiftUpgradeAttributes"]
    attributes: list[dict[str, Any] | Any]

class MessagesEmojiGameOutcome(TypedDict, total=False):
    _: Literal["messages.emojiGameOutcome"]
    seed: bytes
    stake_ton_amount: int
    ton_amount: int

class MessagesEmojiGameUnavailable(TypedDict, total=False):
    _: Literal["messages.emojiGameUnavailable"]

class MessagesEmojiGameDiceInfo(TypedDict, total=False):
    _: Literal["messages.emojiGameDiceInfo"]
    game_hash: str
    prev_stake: int
    current_streak: int
    params: list[int]
    plays_left: int

class StarGiftAttributeRarity(TypedDict, total=False):
    _: Literal["starGiftAttributeRarity"]
    permille: int

class StarGiftAttributeRarityUncommon(TypedDict, total=False):
    _: Literal["starGiftAttributeRarityUncommon"]

class StarGiftAttributeRarityRare(TypedDict, total=False):
    _: Literal["starGiftAttributeRarityRare"]

class StarGiftAttributeRarityEpic(TypedDict, total=False):
    _: Literal["starGiftAttributeRarityEpic"]

class StarGiftAttributeRarityLegendary(TypedDict, total=False):
    _: Literal["starGiftAttributeRarityLegendary"]

class KeyboardButtonStyle(TypedDict, total=False):
    _: Literal["keyboardButtonStyle"]
    bg_primary: bool
    bg_danger: bool
    bg_success: bool
    icon: int

class InputMessageReadMetric(TypedDict, total=False):
    _: Literal["inputMessageReadMetric"]
    msg_id: int
    view_id: int
    time_in_view_ms: int
    active_time_in_view_ms: int
    height_to_viewport_ratio_permille: int
    seen_range_ratio_permille: int
    recommendation_id: int
    recommendation_rank: int
    recommendation_role: str
    surface: str
    event_time: int

class BotsExportedBotToken(TypedDict, total=False):
    _: Literal["bots.exportedBotToken"]
    token: str

class BotsRequestedButton(TypedDict, total=False):
    _: Literal["bots.requestedButton"]
    webapp_req_id: str

class MessagesComposedMessageWithAI(TypedDict, total=False):
    _: Literal["messages.composedMessageWithAI"]
    result_text: dict[str, Any] | Any
    diff_text: dict[str, Any] | Any

class StatsPollStats(TypedDict, total=False):
    _: Literal["stats.pollStats"]
    votes_graph: dict[str, Any] | Any

class InputAiComposeToneDefault(TypedDict, total=False):
    _: Literal["inputAiComposeToneDefault"]
    tone: str

class InputAiComposeToneID(TypedDict, total=False):
    _: Literal["inputAiComposeToneID"]
    id: int
    access_hash: int

class InputAiComposeToneSlug(TypedDict, total=False):
    _: Literal["inputAiComposeToneSlug"]
    slug: str

class InputAiComposeToneSingleUse(TypedDict, total=False):
    _: Literal["inputAiComposeToneSingleUse"]
    custom_prompt: str

class AiComposeTone(TypedDict, total=False):
    _: Literal["aiComposeTone"]
    creator: bool
    id: int
    access_hash: int
    slug: str
    title: str
    emoji_id: int
    prompt: str
    installs_count: int
    author_id: int
    example_english: dict[str, Any] | Any

class AiComposeToneDefault(TypedDict, total=False):
    _: Literal["aiComposeToneDefault"]
    tone: str
    emoji_id: int
    title: str

class AicomposeTonesNotModified(TypedDict, total=False):
    _: Literal["aicompose.tonesNotModified"]

class AicomposeTones(TypedDict, total=False):
    _: Literal["aicompose.tones"]
    hash: int
    tones: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class AiComposeToneExample(TypedDict, total=False):
    _: Literal["aiComposeToneExample"]
    to: dict[str, Any] | Any

class BotsAccessSettings(TypedDict, total=False):
    _: Literal["bots.accessSettings"]
    restricted: bool
    add_users: list[dict[str, Any] | Any]

class MessagesChatInviteJoinResultOk(TypedDict, total=False):
    _: Literal["messages.chatInviteJoinResultOk"]
    updates: dict[str, Any] | Any

class MessagesChatInviteJoinResultWebView(TypedDict, total=False):
    _: Literal["messages.chatInviteJoinResultWebView"]
    bot_id: int
    query_id: int
    users: list[dict[str, Any] | Any]

class JoinChatBotResultApproved(TypedDict, total=False):
    _: Literal["joinChatBotResultApproved"]

class JoinChatBotResultDeclined(TypedDict, total=False):
    _: Literal["joinChatBotResultDeclined"]

class JoinChatBotResultQueued(TypedDict, total=False):
    _: Literal["joinChatBotResultQueued"]

class JoinChatBotResultWebView(TypedDict, total=False):
    _: Literal["joinChatBotResultWebView"]
    url: str

class WebDomainException(TypedDict, total=False):
    _: Literal["webDomainException"]
    domain: str
    url: str
    title: str
    favicon: int

class AccountWebBrowserSettingsNotModified(TypedDict, total=False):
    _: Literal["account.webBrowserSettingsNotModified"]

class AccountWebBrowserSettings(TypedDict, total=False):
    _: Literal["account.webBrowserSettings"]
    open_external_browser: bool
    display_close_button: bool
    external_exceptions: list[dict[str, Any] | Any]
    inapp_exceptions: list[dict[str, Any] | Any]
    hash: int

class InputRichFilePhoto(TypedDict, total=False):
    _: Literal["inputRichFilePhoto"]
    id: str
    photo: dict[str, Any] | Any

class InputRichFileDocument(TypedDict, total=False):
    _: Literal["inputRichFileDocument"]
    id: str
    document: dict[str, Any] | Any

class InputRichMessage(TypedDict, total=False):
    _: Literal["inputRichMessage"]
    rtl: bool
    noautolink: bool
    blocks: list[dict[str, Any] | Any]
    photos: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class InputRichMessageHTML(TypedDict, total=False):
    _: Literal["inputRichMessageHTML"]
    rtl: bool
    noautolink: bool
    html: str
    files: list[dict[str, Any] | Any]

class InputRichMessageMarkdown(TypedDict, total=False):
    _: Literal["inputRichMessageMarkdown"]
    rtl: bool
    noautolink: bool
    markdown: str
    files: list[dict[str, Any] | Any]

class RichMessage(TypedDict, total=False):
    _: Literal["richMessage"]
    rtl: bool
    part: bool
    blocks: list[dict[str, Any] | Any]
    photos: list[dict[str, Any] | Any]
    documents: list[dict[str, Any] | Any]

class CommunityPeer(TypedDict, total=False):
    _: Literal["communityPeer"]
    can_view_history: bool
    visible: bool
    peer: dict[str, Any] | Any

class CommunityPeerRequest(TypedDict, total=False):
    _: Literal["communityPeerRequest"]
    visible: bool
    peer: dict[str, Any] | Any
    requested_by: int
    date: int

class CommunitiesPeerLinkRequests(TypedDict, total=False):
    _: Literal["communities.peerLinkRequests"]
    total_count: int
    requests: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class EphemeralMessage(TypedDict, total=False):
    _: Literal["ephemeralMessage"]
    out: bool
    welcome_template: bool
    invert_media: bool
    noforwards: bool
    id: int
    from_id: dict[str, Any] | Any
    peer_id: dict[str, Any] | Any
    receiver_id: int
    top_msg_id: int
    date: int
    message: str
    entities: list[dict[str, Any] | Any]
    media: dict[str, Any] | Any
    reply_markup: dict[str, Any] | Any
    reply_to: dict[str, Any] | Any
    rich_message: dict[str, Any] | Any
    chat_instance: int
    anchor_msg_id: int

class CommunitiesParticipantJoinedChats(TypedDict, total=False):
    _: Literal["communities.participantJoinedChats"]
    creator_chat_ids: list[int]
    joined_chat_ids: list[int]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class MessagesTranslatedRichMessage(TypedDict, total=False):
    _: Literal["messages.translatedRichMessage"]
    result: list[dict[str, Any] | Any]

class MessagesComposedRichMessageWithAI(TypedDict, total=False):
    _: Literal["messages.composedRichMessageWithAI"]
    result: dict[str, Any] | Any

class ButtonTypeDefault(TypedDict, total=False):
    _: Literal["buttonTypeDefault"]

class ButtonTypeRequestPhone(TypedDict, total=False):
    _: Literal["buttonTypeRequestPhone"]

class ButtonTypeRequestGeoLocation(TypedDict, total=False):
    _: Literal["buttonTypeRequestGeoLocation"]

class ButtonTypeRequestPoll(TypedDict, total=False):
    _: Literal["buttonTypeRequestPoll"]
    quiz: bool

class ButtonTypeRequestPeer(TypedDict, total=False):
    _: Literal["buttonTypeRequestPeer"]
    button_id: int
    peer_type: dict[str, Any] | Any
    max_quantity: int

class InputButtonTypeRequestPeer(TypedDict, total=False):
    _: Literal["inputButtonTypeRequestPeer"]
    name_requested: bool
    username_requested: bool
    photo_requested: bool
    button_id: int
    peer_type: dict[str, Any] | Any
    max_quantity: int

class ButtonTypeSimpleWebView(TypedDict, total=False):
    _: Literal["buttonTypeSimpleWebView"]
    url: str

class InlineButtonTypeUrl(TypedDict, total=False):
    _: Literal["inlineButtonTypeUrl"]
    url: str

class InlineButtonTypeUrlAuth(TypedDict, total=False):
    _: Literal["inlineButtonTypeUrlAuth"]
    fwd_text: str
    url: str
    button_id: int

class InputInlineButtonTypeUrlAuth(TypedDict, total=False):
    _: Literal["inputInlineButtonTypeUrlAuth"]
    request_write_access: bool
    fwd_text: str
    url: str
    bot: dict[str, Any] | Any

class InlineButtonTypeWebView(TypedDict, total=False):
    _: Literal["inlineButtonTypeWebView"]
    url: str

class InlineButtonTypeCallback(TypedDict, total=False):
    _: Literal["inlineButtonTypeCallback"]
    requires_password: bool
    data: bytes

class InlineButtonTypeGame(TypedDict, total=False):
    _: Literal["inlineButtonTypeGame"]

class InlineButtonTypeBuy(TypedDict, total=False):
    _: Literal["inlineButtonTypeBuy"]

class InlineButtonTypeSwitchInline(TypedDict, total=False):
    _: Literal["inlineButtonTypeSwitchInline"]
    same_peer: bool
    query: str
    peer_types: list[dict[str, Any] | Any]

class InlineButtonTypeUserProfile(TypedDict, total=False):
    _: Literal["inlineButtonTypeUserProfile"]
    user_id: int

class InputInlineButtonTypeUserProfile(TypedDict, total=False):
    _: Literal["inputInlineButtonTypeUserProfile"]
    user_id: dict[str, Any] | Any

class InlineButtonTypeCopy(TypedDict, total=False):
    _: Literal["inlineButtonTypeCopy"]
    copy_text: str

class InlineButtonTypeDisabled(TypedDict, total=False):
    _: Literal["inlineButtonTypeDisabled"]

class KeyboardInlineButton(TypedDict, total=False):
    _: Literal["keyboardInlineButton"]
    style: dict[str, Any] | Any
    text: str
    type: dict[str, Any] | Any

class KeyboardInlineButtonRow(TypedDict, total=False):
    _: Literal["keyboardInlineButtonRow"]
    buttons: list[dict[str, Any] | Any]

class RichButtonStyle(TypedDict, total=False):
    _: Literal["richButtonStyle"]
    bg_primary: bool
    bg_danger: bool
    bg_success: bool
    link: bool

class PageButton(TypedDict, total=False):
    _: Literal["pageButton"]
    text: dict[str, Any] | Any
    type: dict[str, Any] | Any
    style: dict[str, Any] | Any

class EphemeralWelcomeMessagesNotModified(TypedDict, total=False):
    _: Literal["ephemeral.welcomeMessagesNotModified"]

class EphemeralWelcomeMessages(TypedDict, total=False):
    _: Literal["ephemeral.welcomeMessages"]
    hash: int
    messages: list[dict[str, Any] | Any]

class CurrencyRate(TypedDict, total=False):
    _: Literal["currencyRate"]
    currency: str
    rate: float

class PaymentsCurrencyRates(TypedDict, total=False):
    _: Literal["payments.currencyRates"]
    rates: list[dict[str, Any] | Any]

class ToncenterApiResponse(TypedDict, total=False):
    _: Literal["toncenter.apiResponse"]
    response: dict[str, Any] | Any

class ToncenterStreamingUrl(TypedDict, total=False):
    _: Literal["toncenter.streamingUrl"]
    url: str
    expires: int

class OnrampMethodAvailability(TypedDict, total=False):
    _: Literal["onrampMethodAvailability"]
    available: bool
    payment_method: str

class OnrampProviderInfo(TypedDict, total=False):
    _: Literal["onrampProviderInfo"]
    supports_base_currencies: bool
    supports_limits: bool
    supports_quote: bool
    id: str
    name: str
    crypto_currencies: list[str]

class OnrampAvailability(TypedDict, total=False):
    _: Literal["onrampAvailability"]
    allowed: bool
    buy_allowed: bool
    country_code: str
    state: str
    methods: list[dict[str, Any] | Any]

class OnrampLimits(TypedDict, total=False):
    _: Literal["onrampLimits"]
    base_currency: str
    base_min_amount: str
    base_max_amount: str
    crypto_min_amount: str
    crypto_max_amount: str
    payment_method: str

class OnrampQuote(TypedDict, total=False):
    _: Literal["onrampQuote"]
    base_currency: str
    base_amount: str
    crypto_currency: str
    crypto_amount: str
    crypto_price: str
    fee_amount: str
    extra_fee_amount: str
    network_fee_amount: str
    total_amount: str
    payment_method: str
    expires_date: int

class OnrampSession(TypedDict, total=False):
    _: Literal["onrampSession"]
    provider: str
    session_id: str
    url: str
    expires_date: int

class WalletStateEmpty(TypedDict, total=False):
    _: Literal["walletStateEmpty"]
    creating: bool

class WalletState(TypedDict, total=False):
    _: Literal["walletState"]
    backup_enabled: bool
    can_export_phrase: bool
    can_enable_backup: bool
    address: str
    public_key: bytes
    balance: int

class WalletUserAddress(TypedDict, total=False):
    _: Literal["walletUserAddress"]
    user_id: int
    address: str
    public_key: bytes

class WalletUserAddresses(TypedDict, total=False):
    _: Literal["wallet.userAddresses"]
    addresses: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class WalletTransactionPeerUser(TypedDict, total=False):
    _: Literal["walletTransactionPeerUser"]
    user_id: int
    address: str
    domain: str

class WalletTransactionPeerAddress(TypedDict, total=False):
    _: Literal["walletTransactionPeerAddress"]
    address: str
    domain: str

class WalletTransactionPeerOnramp(TypedDict, total=False):
    _: Literal["walletTransactionPeerOnramp"]
    address: str
    domain: str
    provider_name: str

class WalletTransactionPeerUnsupported(TypedDict, total=False):
    _: Literal["walletTransactionPeerUnsupported"]

class WalletTransactionPeerChannel(TypedDict, total=False):
    _: Literal["walletTransactionPeerChannel"]
    channel_id: int
    address: str
    domain: str

class WalletTransactionPeerTelegramGift(TypedDict, total=False):
    _: Literal["walletTransactionPeerTelegramGift"]
    own_profile: bool

class WalletTransactionPeerOnchainGift(TypedDict, total=False):
    _: Literal["walletTransactionPeerOnchainGift"]
    action: dict[str, Any] | Any

class WalletTransactionPeerStaking(TypedDict, total=False):
    _: Literal["walletTransactionPeerStaking"]
    action: dict[str, Any] | Any

class WalletTransaction(TypedDict, total=False):
    _: Literal["walletTransaction"]
    incoming: bool
    gasless: bool
    failed: bool
    key_change: bool
    comment_encrypted: bool
    suspected_spam: bool
    id: str
    amount: int
    fee: int
    date: int
    peer: dict[str, Any] | Any
    comment: str
    tx_hash: str
    nft: dict[str, Any] | Any

class WalletTransactions(TypedDict, total=False):
    _: Literal["wallet.transactions"]
    balance: int
    transactions: list[dict[str, Any] | Any]
    next_offset: str
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class WalletSecretPhraseParts(TypedDict, total=False):
    _: Literal["wallet.secretPhraseParts"]
    token: str
    dcs: list[int]

class WalletEncryptedSecretPhrasePart(TypedDict, total=False):
    _: Literal["wallet.encryptedSecretPhrasePart"]
    data: bytes

class WalletHolderDc(TypedDict, total=False):
    _: Literal["wallet.holderDc"]
    dc: int
    public_key: bytes

class WalletProofChallenge(TypedDict, total=False):
    _: Literal["wallet.proofChallenge"]
    payload: str
    expires: int
    domain: str

class WalletOwnershipProof(TypedDict, total=False):
    _: Literal["walletOwnershipProof"]
    timestamp: int
    signature: bytes

class InputWalletNew(TypedDict, total=False):
    _: Literal["inputWalletNew"]

class InputWalletImported(TypedDict, total=False):
    _: Literal["inputWalletImported"]
    public_key: bytes
    anchor_public_key: bytes
    proof: dict[str, Any] | Any

class TonConnectManifest(TypedDict, total=False):
    _: Literal["tonConnectManifest"]
    url: str
    name: str
    icon: dict[str, Any] | Any

class TonConnectSession(TypedDict, total=False):
    _: Literal["tonConnectSession"]
    pending: bool
    closing: bool
    closed: bool
    id: int
    dapp_client_id: str
    client_id: str
    nonce: bytes
    manifest: dict[str, Any] | Any
    manifest_error: int
    date: int

class WalletTonConnectChallenge(TypedDict, total=False):
    _: Literal["wallet.tonConnectChallenge"]
    challenge: bytes
    event_id: int

class TonConnectNextEventId(TypedDict, total=False):
    _: Literal["tonConnectNextEventId"]
    event_id: int

class TonConnectRequest(TypedDict, total=False):
    _: Literal["tonConnectRequest"]
    session_id: int
    msg_id: int
    body: bytes
    expires: int
    topic: str
    trace_id: str

class WalletTonConnectPending(TypedDict, total=False):
    _: Literal["wallet.tonConnectPending"]
    session: dict[str, Any] | Any
    requests: list[dict[str, Any] | Any]

class WalletTonConnectSessions(TypedDict, total=False):
    _: Literal["wallet.tonConnectSessions"]
    sessions: list[dict[str, Any] | Any]

class WalletExistingBalance(TypedDict, total=False):
    _: Literal["wallet.existingBalance"]
    has_balance: bool
    url: str

class WalletNftAttribute(TypedDict, total=False):
    _: Literal["wallet.nftAttribute"]
    trait_type: str
    value: str

class WalletNftItem(TypedDict, total=False):
    _: Literal["wallet.nftItem"]
    collection_address: str
    address: str
    owner_address: str
    index: str
    name: str
    description: str
    image: dict[str, Any] | Any
    image_small: dict[str, Any] | Any
    content_url: dict[str, Any] | Any
    lottie: dict[str, Any] | Any
    attributes: list[dict[str, Any] | Any]
    extra: dict[str, Any] | Any
    gift: dict[str, Any] | Any

class WalletNftItems(TypedDict, total=False):
    _: Literal["wallet.nftItems"]
    items: list[dict[str, Any] | Any]
    next_offset: str

class AuthFirebasePnvIntent(TypedDict, total=False):
    _: Literal["auth.firebasePnvIntent"]
    nonce: str
    digital_credential_payload: str

class InputTonConnectOauthSession(TypedDict, total=False):
    _: Literal["inputTonConnectOauthSession"]
    session_id: int
    challenge_answer: bytes
    body: bytes
    proof: dict[str, Any] | Any

class ExportedNoPaidMessagesToken(TypedDict, total=False):
    _: Literal["exportedNoPaidMessagesToken"]
    token: str
    url: str
    expires: int

class ShareThemeDefault(TypedDict, total=False):
    _: Literal["shareThemeDefault"]

class ShareThemeEmojiBackdrop(TypedDict, total=False):
    _: Literal["shareThemeEmojiBackdrop"]
    backdrop_id: int
    emojis: list[dict[str, Any] | Any]

class ShareThemeGift(TypedDict, total=False):
    _: Literal["shareThemeGift"]
    stargift: dict[str, Any] | Any

class InputShareThemeGift(TypedDict, total=False):
    _: Literal["inputShareThemeGift"]
    stargift: dict[str, Any] | Any

class ShareThemeBackdropOption(TypedDict, total=False):
    _: Literal["shareThemeBackdropOption"]
    backdrop_id: int
    name: str
    center_color: int
    edge_color: int
    pattern_color: int
    text_color: int

class ShareThemeBackdropsNotModified(TypedDict, total=False):
    _: Literal["shareThemeBackdropsNotModified"]

class ShareThemeBackdrops(TypedDict, total=False):
    _: Literal["shareThemeBackdrops"]
    hash: int
    backdrops: list[dict[str, Any] | Any]

class InputWalletCardSticker(TypedDict, total=False):
    _: Literal["inputWalletCardSticker"]
    coordinates: dict[str, Any] | Any
    nft_address: str

class WalletCardSticker(TypedDict, total=False):
    _: Literal["wallet.cardSticker"]
    coordinates: dict[str, Any] | Any
    nft: dict[str, Any] | Any

class WalletCard(TypedDict, total=False):
    _: Literal["wallet.card"]
    stickers: list[dict[str, Any] | Any]
    bg_nft_item: dict[str, Any] | Any
    address: str
    balance: int

class PaymentsStarGiftDepositPayload(TypedDict, total=False):
    _: Literal["payments.starGiftDepositPayload"]
    nft_address: str
    payload: bytes
    amount: int

class UserWallet(TypedDict, total=False):
    _: Literal["userWallet"]
    address: str
    balance: int
    public_key: bytes
    state_init: bytes

class WidgetQueryTypeData(TypedDict, total=False):
    _: Literal["widgetQueryTypeData"]
    with_wallet: bool

class WidgetQueryTypeSignData(TypedDict, total=False):
    _: Literal["widgetQueryTypeSignData"]
    wallet: dict[str, Any] | Any
    sign_data: dict[str, Any] | Any

class WidgetQueryTypeSentTransaction(TypedDict, total=False):
    _: Literal["widgetQueryTypeSentTransaction"]
    wallet: dict[str, Any] | Any
    msg_hash: str

class MessagesBotWidgetQueryAnswer(TypedDict, total=False):
    _: Literal["messages.botWidgetQueryAnswer"]
    result: str

class MessagesWidgetPublicDataNotModified(TypedDict, total=False):
    _: Literal["messages.widgetPublicDataNotModified"]
    period: int

class MessagesWidgetPublicData(TypedDict, total=False):
    _: Literal["messages.widgetPublicData"]
    hash: int
    data: str
    period: int

class WalletOnchainGiftActionBuy(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionBuy"]

class WalletOnchainGiftActionDelist(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionDelist"]

class WalletOnchainGiftActionChangePrice(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionChangePrice"]
    old_price: int
    new_price: int

class WalletOnchainGiftActionOfferCreate(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionOfferCreate"]
    offer_address: str
    counterparty_address: str
    price: int
    amount: int
    service_fee: int
    expires_at: int

class WalletOnchainGiftActionOfferAccept(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionOfferAccept"]
    buyer: bool
    offer_address: str
    counterparty_address: str
    price: int
    service_fee: int

class WalletOnchainGiftActionOfferCancel(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionOfferCancel"]
    offer_address: str
    counterparty_address: str
    price: int
    refund_amount: int
    fine: int

class WalletOnchainGiftActionOfferDecline(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionOfferDecline"]
    offer_address: str
    counterparty_address: str
    price: int
    refund_amount: int

class WalletOnchainGiftActionOfferExpire(TypedDict, total=False):
    _: Literal["walletOnchainGiftActionOfferExpire"]
    offer_address: str
    counterparty_address: str
    price: int
    refund_amount: int

class PaymentsStarGiftOnchainSalePayload(TypedDict, total=False):
    _: Literal["payments.starGiftOnchainSalePayload"]
    gasless_available: bool
    nft_address: str
    amount: int
    payload: bytes

class PaymentsStarGiftOnchainFixedSalePayload(TypedDict, total=False):
    _: Literal["payments.starGiftOnchainFixedSalePayload"]
    sale_address: str
    messages: list[dict[str, Any] | Any]
    gasless_messages: list[dict[str, Any] | Any]

class PaymentsStarGiftOnchainOfferTxInitState(TypedDict, total=False):
    _: Literal["payments.starGiftOnchainOfferTxInitState"]
    code: bytes
    data: bytes

class PaymentsStarGiftOnchainOfferTxMessage(TypedDict, total=False):
    _: Literal["payments.starGiftOnchainOfferTxMessage"]
    destination: str
    value: int
    mode: int
    body: bytes
    init_state: dict[str, Any] | Any

class PaymentsStarGiftOnchainOfferTx(TypedDict, total=False):
    _: Literal["payments.starGiftOnchainOfferTx"]
    offer_id: int
    offer_address: str
    expires_at: int
    message: dict[str, Any] | Any
    gasless_message: dict[str, Any] | Any
    rent_budget: int
    execution_allowance: int
    forward_amount: int
    fine: int

class InputAiComposeStyle(TypedDict, total=False):
    _: Literal["inputAiComposeStyle"]
    emojify: bool
    proofread: bool
    tone: dict[str, Any] | Any
    to_lang: str

class TranscriptionModel(TypedDict, total=False):
    _: Literal["transcriptionModel"]
    document: dict[str, Any] | Any
    languages: list[str]
    version: int

class BotProfileWidget(TypedDict, total=False):
    _: Literal["botProfileWidget"]
    can_query: bool
    background_query: bool
    payload: bytes
    public_data: str
    public_data_hash: int
    chat_data: str

class FeedPosition(TypedDict, total=False):
    _: Literal["feedPosition"]
    date: int
    peer: dict[str, Any] | Any
    id: int

class FeedFeedMessagesNotModified(TypedDict, total=False):
    _: Literal["feed.feedMessagesNotModified"]
    settings: dict[str, Any] | Any

class FeedFeedMessages(TypedDict, total=False):
    _: Literal["feed.feedMessages"]
    settings: dict[str, Any] | Any
    max_position: dict[str, Any] | Any
    min_position: dict[str, Any] | Any
    read_max_position: dict[str, Any] | Any
    messages: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]

class FeedItemMessage(TypedDict, total=False):
    _: Literal["feedItemMessage"]
    message: dict[str, Any] | Any

class FeedItemMessageGroup(TypedDict, total=False):
    _: Literal["feedItemMessageGroup"]
    messages: list[dict[str, Any] | Any]

class FeedItemInterestCategories(TypedDict, total=False):
    _: Literal["feedItemInterestCategories"]

class FeedForYouFeed(TypedDict, total=False):
    _: Literal["feed.forYouFeed"]
    items: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    recommendation_id: int

class FeedInterestCategory(TypedDict, total=False):
    _: Literal["feed.interestCategory"]
    id: int
    title: str
    emoji: str
    emoji_document_id: int

class FeedInterestCategoriesNotModified(TypedDict, total=False):
    _: Literal["feed.interestCategoriesNotModified"]

class FeedInterestCategories(TypedDict, total=False):
    _: Literal["feed.interestCategories"]
    categories: list[dict[str, Any] | Any]
    selected: list[int]

class InputFeedEvent(TypedDict, total=False):
    _: Literal["inputFeedEvent"]
    peer: dict[str, Any] | Any
    msg_id: int
    action: str
    surface: str
    recommendation_id: int
    recommendation_rank: int
    recommendation_role: str
    kind: str
    duration_ms: int
    event_time: int
    random_id: int

class VoipModel(TypedDict, total=False):
    _: Literal["voipModel"]
    document: dict[str, Any] | Any
    version: int

class WalletStakingInfo(TypedDict, total=False):
    _: Literal["walletStakingInfo"]
    halted: bool
    deposits_closed: bool
    apr: float
    staked: int
    available: int
    pending_ton: int
    round_closes_at: int

class WalletStakingPrepared(TypedDict, total=False):
    _: Literal["walletStakingPrepared"]
    destination: str
    value: int
    body: bytes

class WalletStakingActionDeposit(TypedDict, total=False):
    _: Literal["walletStakingActionDeposit"]

class WalletStakingActionWithdraw(TypedDict, total=False):
    _: Literal["walletStakingActionWithdraw"]

class WalletStakingActionWithdrawPending(TypedDict, total=False):
    _: Literal["walletStakingActionWithdrawPending"]

class InputSimInfo(TypedDict, total=False):
    _: Literal["inputSimInfo"]
    ambiguous: bool
    subscription_id: int
    carrier: str
    ios_token: str

class InputSimBindDiagnosticSubscription(TypedDict, total=False):
    _: Literal["inputSimBindDiagnosticSubscription"]
    subscription_id: int
    slot_index: int
    sim_state: int
    home_mcc_mnc: str

class InputSimBindDiagnosticEvent(TypedDict, total=False):
    _: Literal["inputSimBindDiagnosticEvent"]
    sim_present: bool
    sim_changed: bool
    event_id: str
    correlation_id: str
    trigger: str
    network: str
    client_date: int
    subscriptions: list[dict[str, Any] | Any]
    active_subscription_count: int
    background_seconds: int
    check_duration_ms: int
    reason: str
    ui_event: str
    local_bound_subscription_id: int
    code_entry: str
    retriever_result: str
    retriever_error: str
    cached_state_age_seconds: int
    last_server_outcome: str
    sim: dict[str, Any] | Any

class AccountSimBindState(TypedDict, total=False):
    _: Literal["account.simBindState"]
    bound: bool
    primary: bool
    weak: bool
    required: bool
    restricted: bool
    until_date: int

class AccountSimBindChallenge(TypedDict, total=False):
    _: Literal["account.simBindChallenge"]
    token: str
    expires: int
    numbers: list[str]

class FeedSourcesSettings(TypedDict, total=False):
    _: Literal["feedSourcesSettings"]
    exclude_archive: bool
    filter_ids: list[int]

class FeedSettings(TypedDict, total=False):
    _: Literal["feedSettings"]
    exclude_archive: bool
    open_added: bool
    expanded_view: bool
    filter_ids: list[int]
    for_you_translate_to_lang: str
    for_you_do_not_translate_langs: list[str]

class InputFeedPost(TypedDict, total=False):
    _: Literal["inputFeedPost"]
    peer: dict[str, Any] | Any
    msg_id: int

class InputFeedPostText(TypedDict, total=False):
    _: Literal["inputFeedPostText"]
    text: dict[str, Any] | Any

class FeedHiddenChannel(TypedDict, total=False):
    _: Literal["feed.hiddenChannel"]
    peer: dict[str, Any] | Any
    hidden_at: int

class FeedHiddenChannels(TypedDict, total=False):
    _: Literal["feed.hiddenChannels"]
    count: int
    items: list[dict[str, Any] | Any]
    chats: list[dict[str, Any] | Any]
    users: list[dict[str, Any] | Any]
    next_offset: str

class MTProtoInvokerStub:
    @overload
    async def invoke(self, method: Literal["invokeAfterMsg"], *, msg_id: int = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeAfterMsgs"], *, msg_ids: list[int] = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["initConnection"], *, api_id: int = ..., device_model: str = ..., system_version: str = ..., app_version: str = ..., system_lang_code: str = ..., lang_pack: str = ..., lang_code: str = ..., proxy: dict[str, Any] | Any | None = ..., params: dict[str, Any] | Any | None = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithLayer"], *, layer: int = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithoutUpdates"], *, query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithMessagesRange"], *, range: dict[str, Any] | Any = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithTakeout"], *, takeout_id: int = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithBusinessConnection"], *, connection_id: str = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithGooglePlayIntegrity"], *, nonce: str = ..., token: str = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithApnsSecret"], *, nonce: str = ..., secret: str = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["invokeWithReCaptcha"], *, token: str = ..., query: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.sendCode"], *, phone_number: str = ..., api_id: int = ..., api_hash: str = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.signUp"], *, no_joined_notifications: bool | None = ..., phone_number: str = ..., phone_code_hash: str = ..., first_name: str = ..., last_name: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.signIn"], *, phone_number: str = ..., phone_code_hash: str = ..., phone_code: str | None = ..., email_verification: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.logOut"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.resetAuthorizations"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.exportAuthorization"], *, dc_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.importAuthorization"], *, id: int = ..., bytes: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.bindTempAuthKey"], *, perm_auth_key_id: int = ..., nonce: int = ..., expires_at: int = ..., encrypted_message: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.importBotAuthorization"], *, flags: int = ..., api_id: int = ..., api_hash: str = ..., bot_auth_token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.checkPassword"], *, password: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.requestPasswordRecovery"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.recoverPassword"], *, code: str = ..., new_settings: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.resendCode"], *, phone_number: str = ..., phone_code_hash: str = ..., reason: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.cancelCode"], *, phone_number: str = ..., phone_code_hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.dropTempAuthKeys"], *, except_auth_keys: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.exportLoginToken"], *, api_id: int = ..., api_hash: str = ..., except_ids: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.importLoginToken"], *, token: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.acceptLoginToken"], *, token: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.checkRecoveryPassword"], *, code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.importWebTokenAuthorization"], *, api_id: int = ..., api_hash: str = ..., web_auth_token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.requestFirebaseSms"], *, phone_number: str = ..., phone_code_hash: str = ..., safety_net_token: str | None = ..., play_integrity_token: str | None = ..., ios_push_secret: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.resetLoginEmail"], *, phone_number: str = ..., phone_code_hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.reportMissingCode"], *, phone_number: str = ..., phone_code_hash: str = ..., mnc: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.checkPaidAuth"], *, phone_number: str = ..., phone_code_hash: str = ..., form_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.initPasskeyLogin"], *, api_id: int = ..., api_hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.finishPasskeyLogin"], *, credential: dict[str, Any] | Any = ..., from_dc_id: int | None = ..., from_auth_key_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.cancelWebTokenAuthorization"], *, web_auth_token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.initFirebasePnvLogin"], *, except_ids: list[int] | None = ..., api_id: int = ..., api_hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.finishFirebasePnvLogin"], *, google_token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["auth.firebasePnvSignUp"], *, no_joined_notifications: bool | None = ..., first_name: str = ..., last_name: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.registerDevice"], *, no_muted: bool | None = ..., token_type: int = ..., token: str = ..., app_sandbox: bool = ..., secret: bytes = ..., other_uids: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.unregisterDevice"], *, token_type: int = ..., token: str = ..., other_uids: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateNotifySettings"], *, peer: dict[str, Any] | Any = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getNotifySettings"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetNotifySettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateProfile"], *, first_name: str | None = ..., last_name: str | None = ..., about: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateStatus"], *, offline: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getWallPapers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.reportPeer"], *, peer: dict[str, Any] | Any = ..., reason: dict[str, Any] | Any = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.checkUsername"], *, username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateUsername"], *, username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getPrivacy"], *, key: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setPrivacy"], *, key: dict[str, Any] | Any = ..., rules: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deleteAccount"], *, reason: str = ..., password: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAccountTTL"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setAccountTTL"], *, ttl: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.sendChangePhoneCode"], *, phone_number: str = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.changePhone"], *, phone_number: str = ..., phone_code_hash: str = ..., phone_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateDeviceLocked"], *, period: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAuthorizations"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetAuthorization"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getPassword"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getPasswordSettings"], *, password: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updatePasswordSettings"], *, password: dict[str, Any] | Any = ..., new_settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.sendConfirmPhoneCode"], *, hash: str = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.confirmPhone"], *, phone_code_hash: str = ..., phone_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getTmpPassword"], *, password: dict[str, Any] | Any = ..., period: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getWebAuthorizations"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetWebAuthorization"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetWebAuthorizations"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAllSecureValues"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getSecureValue"], *, types: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveSecureValue"], *, value: dict[str, Any] | Any = ..., secure_secret_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deleteSecureValue"], *, types: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAuthorizationForm"], *, bot_id: int = ..., scope: str = ..., public_key: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.acceptAuthorization"], *, bot_id: int = ..., scope: str = ..., public_key: str = ..., value_hashes: list[dict[str, Any] | Any] = ..., credentials: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.sendVerifyPhoneCode"], *, phone_number: str = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.verifyPhone"], *, phone_number: str = ..., phone_code_hash: str = ..., phone_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.sendVerifyEmailCode"], *, purpose: dict[str, Any] | Any = ..., email: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.verifyEmail"], *, purpose: dict[str, Any] | Any = ..., verification: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.initTakeoutSession"], *, contacts: bool | None = ..., message_users: bool | None = ..., message_chats: bool | None = ..., message_megagroups: bool | None = ..., message_channels: bool | None = ..., files: bool | None = ..., file_max_size: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.finishTakeoutSession"], *, success: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.confirmPasswordEmail"], *, code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resendPasswordEmail"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.cancelPasswordEmail"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getContactSignUpNotification"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setContactSignUpNotification"], *, silent: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getNotifyExceptions"], *, compare_sound: bool | None = ..., compare_stories: bool | None = ..., peer: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getWallPaper"], *, wallpaper: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.uploadWallPaper"], *, for_chat: bool | None = ..., file: dict[str, Any] | Any = ..., mime_type: str = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveWallPaper"], *, wallpaper: dict[str, Any] | Any = ..., unsave: bool = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.installWallPaper"], *, wallpaper: dict[str, Any] | Any = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetWallPapers"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAutoDownloadSettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveAutoDownloadSettings"], *, low: bool | None = ..., high: bool | None = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.uploadTheme"], *, file: dict[str, Any] | Any = ..., thumb: dict[str, Any] | Any | None = ..., file_name: str = ..., mime_type: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.createTheme"], *, slug: str = ..., title: str = ..., document: dict[str, Any] | Any | None = ..., settings: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateTheme"], *, format: str = ..., theme: dict[str, Any] | Any = ..., slug: str | None = ..., title: str | None = ..., document: dict[str, Any] | Any | None = ..., settings: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveTheme"], *, theme: dict[str, Any] | Any = ..., unsave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.installTheme"], *, dark: bool | None = ..., theme: dict[str, Any] | Any | None = ..., format: str | None = ..., base_theme: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getTheme"], *, format: str = ..., theme: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getThemes"], *, format: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setContentSettings"], *, sensitive_enabled: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getContentSettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getMultiWallPapers"], *, wallpapers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getGlobalPrivacySettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setGlobalPrivacySettings"], *, settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.reportProfilePhoto"], *, peer: dict[str, Any] | Any = ..., photo_id: dict[str, Any] | Any = ..., reason: dict[str, Any] | Any = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resetPassword"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.declinePasswordReset"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getChatThemes"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setAuthorizationTTL"], *, authorization_ttl_days: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.changeAuthorizationSettings"], *, confirmed: bool | None = ..., hash: int = ..., encrypted_requests_disabled: bool | None = ..., call_requests_disabled: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getSavedRingtones"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveRingtone"], *, id: dict[str, Any] | Any = ..., unsave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.uploadRingtone"], *, file: dict[str, Any] | Any = ..., file_name: str = ..., mime_type: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateEmojiStatus"], *, emoji_status: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getDefaultEmojiStatuses"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getRecentEmojiStatuses"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.clearRecentEmojiStatuses"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.reorderUsernames"], *, order: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.toggleUsername"], *, username: str = ..., active: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getDefaultProfilePhotoEmojis"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getDefaultGroupPhotoEmojis"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getAutoSaveSettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveAutoSaveSettings"], *, users: bool | None = ..., chats: bool | None = ..., broadcasts: bool | None = ..., peer: dict[str, Any] | Any | None = ..., settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deleteAutoSaveExceptions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.invalidateSignInCodes"], *, codes: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateColor"], *, for_profile: bool | None = ..., color: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getDefaultBackgroundEmojis"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getChannelDefaultEmojiStatuses"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getChannelRestrictedStatusEmojis"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBusinessWorkHours"], *, business_work_hours: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBusinessLocation"], *, geo_point: dict[str, Any] | Any | None = ..., address: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBusinessGreetingMessage"], *, message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBusinessAwayMessage"], *, message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateConnectedBot"], *, deleted: bool | None = ..., rights: dict[str, Any] | Any | None = ..., bot: dict[str, Any] | Any = ..., recipients: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getConnectedBots"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getBotBusinessConnection"], *, connection_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBusinessIntro"], *, intro: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.toggleConnectedBotPaused"], *, peer: dict[str, Any] | Any = ..., paused: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.disablePeerConnectedBot"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateBirthday"], *, birthday: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.createBusinessChatLink"], *, link: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.editBusinessChatLink"], *, slug: str = ..., link: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deleteBusinessChatLink"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getBusinessChatLinks"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.resolveBusinessChatLink"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updatePersonalChannel"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.toggleSponsoredMessages"], *, enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getReactionsNotifySettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setReactionsNotifySettings"], *, settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getCollectibleEmojiStatuses"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getPaidMessagesRevenue"], *, parent_peer: dict[str, Any] | Any | None = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.toggleNoPaidMessagesException"], *, refund_charged: bool | None = ..., require_payment: bool | None = ..., parent_peer: dict[str, Any] | Any | None = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.setMainProfileTab"], *, tab: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.saveMusic"], *, unsave: bool | None = ..., id: dict[str, Any] | Any = ..., after_id: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getSavedMusicIds"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getUniqueGiftChatThemes"], *, offset: str = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.initPasskeyRegistration"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.registerPasskey"], *, credential: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getPasskeys"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deletePasskey"], *, id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.confirmBotConnection"], *, bot_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getWebBrowserSettings"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.updateWebBrowserSettings"], *, open_external_browser: bool | None = ..., display_close_button: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.toggleWebBrowserSettingsException"], *, delete: bool | None = ..., open_external_browser: bool | None = ..., url: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.deleteWebBrowserSettingsExceptions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.requestSimBind"], *, settings: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.confirmSimBind"], *, phone_code_hash: str = ..., phone_code: str = ..., sim: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.requestSimBindOutbound"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.confirmSimBindOutbound"], *, token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.getSimBindState"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.reportSimState"], *, sim_present: bool | None = ..., sim_changed: bool | None = ..., sim: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["account.reportSimBindDiagnostics"], *, events: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.getUsers"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.getFullUser"], *, id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.setSecureValueErrors"], *, id: dict[str, Any] | Any = ..., errors: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.getRequirementsToContact"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.getSavedMusic"], *, id: dict[str, Any] | Any = ..., offset: int = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.getSavedMusicByID"], *, id: dict[str, Any] | Any = ..., documents: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["users.suggestBirthday"], *, id: dict[str, Any] | Any = ..., birthday: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getContactIDs"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getStatuses"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getContacts"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.importContacts"], *, contacts: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.deleteContacts"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.deleteByPhones"], *, phones: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.block"], *, my_stories_from: bool | None = ..., id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.unblock"], *, my_stories_from: bool | None = ..., id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getBlocked"], *, my_stories_from: bool | None = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.search"], *, broadcasts: bool | None = ..., bots: bool | None = ..., q: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.resolveUsername"], *, username: str = ..., referer: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getTopPeers"], *, correspondents: bool | None = ..., bots_pm: bool | None = ..., bots_inline: bool | None = ..., phone_calls: bool | None = ..., forward_users: bool | None = ..., forward_chats: bool | None = ..., groups: bool | None = ..., channels: bool | None = ..., bots_app: bool | None = ..., bots_guestchat: bool | None = ..., offset: int = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.resetTopPeerRating"], *, category: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.resetSaved"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getSaved"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.toggleTopPeers"], *, enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.addContact"], *, add_phone_privacy_exception: bool | None = ..., id: dict[str, Any] | Any = ..., first_name: str = ..., last_name: str = ..., phone: str = ..., note: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.acceptContact"], *, id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getLocated"], *, background: bool | None = ..., geo_point: dict[str, Any] | Any = ..., self_expires: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.blockFromReplies"], *, delete_message: bool | None = ..., delete_history: bool | None = ..., report_spam: bool | None = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.resolvePhone"], *, phone: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.exportContactToken"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.importContactToken"], *, token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.editCloseFriends"], *, id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.setBlocked"], *, my_stories_from: bool | None = ..., id: list[dict[str, Any] | Any] = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getBirthdays"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.getSponsoredPeers"], *, q: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.updateContactNote"], *, id: dict[str, Any] | Any = ..., note: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.exportNoPaidMessagesToken"], *, revoke: bool | None = ..., temporary: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["contacts.importNoPaidMessagesToken"], *, user_id: dict[str, Any] | Any = ..., token: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessages"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDialogs"], *, exclude_pinned: bool | None = ..., folder_id: int | None = ..., offset_date: int = ..., offset_id: int = ..., offset_peer: dict[str, Any] | Any = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getHistory"], *, peer: dict[str, Any] | Any = ..., offset_id: int = ..., offset_date: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.search"], *, peer: dict[str, Any] | Any = ..., q: str = ..., from_id: dict[str, Any] | Any | None = ..., saved_peer_id: dict[str, Any] | Any | None = ..., saved_reaction: list[dict[str, Any] | Any] | None = ..., top_msg_id: int | None = ..., filter: dict[str, Any] | Any = ..., min_date: int = ..., max_date: int = ..., offset_id: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readHistory"], *, peer: dict[str, Any] | Any = ..., max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteHistory"], *, just_clear: bool | None = ..., revoke: bool | None = ..., peer: dict[str, Any] | Any = ..., max_id: int = ..., min_date: int | None = ..., max_date: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteMessages"], *, revoke: bool | None = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.receivedMessages"], *, max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setTyping"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., action: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendMessage"], *, no_webpage: bool | None = ..., silent: bool | None = ..., background: bool | None = ..., clear_draft: bool | None = ..., noforwards: bool | None = ..., update_stickersets_order: bool | None = ..., invert_media: bool | None = ..., allow_paid_floodskip: bool | None = ..., peer: dict[str, Any] | Any = ..., reply_to: dict[str, Any] | Any | None = ..., message: str = ..., random_id: int = ..., reply_markup: dict[str, Any] | Any | None = ..., entities: list[dict[str, Any] | Any] | None = ..., schedule_date: int | None = ..., schedule_repeat_period: int | None = ..., send_as: dict[str, Any] | Any | None = ..., quick_reply_shortcut: dict[str, Any] | Any | None = ..., effect: int | None = ..., allow_paid_stars: int | None = ..., suggested_post: dict[str, Any] | Any | None = ..., rich_message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendMedia"], *, silent: bool | None = ..., background: bool | None = ..., clear_draft: bool | None = ..., noforwards: bool | None = ..., update_stickersets_order: bool | None = ..., invert_media: bool | None = ..., allow_paid_floodskip: bool | None = ..., peer: dict[str, Any] | Any = ..., reply_to: dict[str, Any] | Any | None = ..., media: dict[str, Any] | Any = ..., message: str = ..., random_id: int = ..., reply_markup: dict[str, Any] | Any | None = ..., entities: list[dict[str, Any] | Any] | None = ..., schedule_date: int | None = ..., schedule_repeat_period: int | None = ..., send_as: dict[str, Any] | Any | None = ..., quick_reply_shortcut: dict[str, Any] | Any | None = ..., effect: int | None = ..., allow_paid_stars: int | None = ..., suggested_post: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.forwardMessages"], *, silent: bool | None = ..., background: bool | None = ..., with_my_score: bool | None = ..., drop_author: bool | None = ..., drop_media_captions: bool | None = ..., noforwards: bool | None = ..., allow_paid_floodskip: bool | None = ..., from_ephemeral: bool | None = ..., from_peer: dict[str, Any] | Any = ..., id: list[int] = ..., random_id: list[int] = ..., to_peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., reply_to: dict[str, Any] | Any | None = ..., schedule_date: int | None = ..., schedule_repeat_period: int | None = ..., send_as: dict[str, Any] | Any | None = ..., quick_reply_shortcut: dict[str, Any] | Any | None = ..., effect: int | None = ..., video_timestamp: int | None = ..., allow_paid_stars: int | None = ..., suggested_post: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportSpam"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPeerSettings"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.report"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ..., option: bytes = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getChats"], *, id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFullChat"], *, chat_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatTitle"], *, chat_id: int = ..., title: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatPhoto"], *, chat_id: int = ..., photo: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.addChatUser"], *, chat_id: int = ..., user_id: dict[str, Any] | Any = ..., fwd_limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteChatUser"], *, revoke_history: bool | None = ..., chat_id: int = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.createChat"], *, users: list[dict[str, Any] | Any] = ..., title: str = ..., ttl_period: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDhConfig"], *, version: int = ..., random_length: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestEncryption"], *, user_id: dict[str, Any] | Any = ..., random_id: int = ..., g_a: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.acceptEncryption"], *, peer: dict[str, Any] | Any = ..., g_b: bytes = ..., key_fingerprint: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.discardEncryption"], *, delete_history: bool | None = ..., chat_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setEncryptedTyping"], *, peer: dict[str, Any] | Any = ..., typing: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readEncryptedHistory"], *, peer: dict[str, Any] | Any = ..., max_date: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendEncrypted"], *, silent: bool | None = ..., peer: dict[str, Any] | Any = ..., random_id: int = ..., data: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendEncryptedFile"], *, silent: bool | None = ..., peer: dict[str, Any] | Any = ..., random_id: int = ..., data: bytes = ..., file: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendEncryptedService"], *, peer: dict[str, Any] | Any = ..., random_id: int = ..., data: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.receivedQueue"], *, max_qts: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportEncryptedSpam"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readMessageContents"], *, id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getStickers"], *, emoticon: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAllStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getWebPagePreview"], *, message: str = ..., entities: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.exportChatInvite"], *, legacy_revoke_permanent: bool | None = ..., request_needed: bool | None = ..., peer: dict[str, Any] | Any = ..., expire_date: int | None = ..., usage_limit: int | None = ..., title: str | None = ..., subscription_pricing: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.checkChatInvite"], *, hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.importChatInvite"], *, hash: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getStickerSet"], *, stickerset: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.installStickerSet"], *, stickerset: dict[str, Any] | Any = ..., archived: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.uninstallStickerSet"], *, stickerset: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.startBot"], *, bot: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ..., random_id: int = ..., start_param: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessagesViews"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ..., increment: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatAdmin"], *, chat_id: int = ..., user_id: dict[str, Any] | Any = ..., is_admin: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.migrateChat"], *, chat_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchGlobal"], *, broadcasts_only: bool | None = ..., groups_only: bool | None = ..., users_only: bool | None = ..., folder_id: int | None = ..., community: dict[str, Any] | Any | None = ..., q: str = ..., filter: dict[str, Any] | Any = ..., min_date: int = ..., max_date: int = ..., offset_rate: int = ..., offset_peer: dict[str, Any] | Any = ..., offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reorderStickerSets"], *, masks: bool | None = ..., emojis: bool | None = ..., order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDocumentByHash"], *, sha256: bytes = ..., size: int = ..., mime_type: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSavedGifs"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.saveGif"], *, id: dict[str, Any] | Any = ..., unsave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getInlineBotResults"], *, bot: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ..., geo_point: dict[str, Any] | Any | None = ..., query: str = ..., offset: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setInlineBotResults"], *, gallery: bool | None = ..., private: bool | None = ..., query_id: int = ..., results: list[dict[str, Any] | Any] = ..., cache_time: int = ..., next_offset: str | None = ..., switch_pm: dict[str, Any] | Any | None = ..., switch_webview: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendInlineBotResult"], *, silent: bool | None = ..., background: bool | None = ..., clear_draft: bool | None = ..., hide_via: bool | None = ..., peer: dict[str, Any] | Any = ..., reply_to: dict[str, Any] | Any | None = ..., random_id: int = ..., query_id: int = ..., id: str = ..., schedule_date: int | None = ..., send_as: dict[str, Any] | Any | None = ..., quick_reply_shortcut: dict[str, Any] | Any | None = ..., allow_paid_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessageEditData"], *, peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editMessage"], *, no_webpage: bool | None = ..., invert_media: bool | None = ..., peer: dict[str, Any] | Any = ..., id: int = ..., message: str | None = ..., media: dict[str, Any] | Any | None = ..., reply_markup: dict[str, Any] | Any | None = ..., entities: list[dict[str, Any] | Any] | None = ..., schedule_date: int | None = ..., schedule_repeat_period: int | None = ..., quick_reply_shortcut_id: int | None = ..., rich_message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editInlineBotMessage"], *, no_webpage: bool | None = ..., invert_media: bool | None = ..., id: dict[str, Any] | Any = ..., message: str | None = ..., media: dict[str, Any] | Any | None = ..., reply_markup: dict[str, Any] | Any | None = ..., entities: list[dict[str, Any] | Any] | None = ..., rich_message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getBotCallbackAnswer"], *, game: bool | None = ..., peer: dict[str, Any] | Any = ..., msg_id: int = ..., data: bytes | None = ..., password: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setBotCallbackAnswer"], *, alert: bool | None = ..., query_id: int = ..., message: str | None = ..., url: str | None = ..., cache_time: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPeerDialogs"], *, peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.saveDraft"], *, no_webpage: bool | None = ..., invert_media: bool | None = ..., reply_to: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any = ..., message: str = ..., entities: list[dict[str, Any] | Any] | None = ..., media: dict[str, Any] | Any | None = ..., effect: int | None = ..., suggested_post: dict[str, Any] | Any | None = ..., rich_message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAllDrafts"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFeaturedStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readFeaturedStickers"], *, id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getRecentStickers"], *, attached: bool | None = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.saveRecentSticker"], *, attached: bool | None = ..., id: dict[str, Any] | Any = ..., unsave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.clearRecentStickers"], *, attached: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getArchivedStickers"], *, masks: bool | None = ..., emojis: bool | None = ..., offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMaskStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAttachedStickers"], *, media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setGameScore"], *, edit_message: bool | None = ..., force: bool | None = ..., peer: dict[str, Any] | Any = ..., id: int = ..., user_id: dict[str, Any] | Any = ..., score: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setInlineGameScore"], *, edit_message: bool | None = ..., force: bool | None = ..., id: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ..., score: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getGameHighScores"], *, peer: dict[str, Any] | Any = ..., id: int = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getInlineGameHighScores"], *, id: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getCommonChats"], *, user_id: dict[str, Any] | Any = ..., max_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getWebPage"], *, url: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleDialogPin"], *, pinned: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reorderPinnedDialogs"], *, force: bool | None = ..., folder_id: int = ..., order: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPinnedDialogs"], *, folder_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setBotShippingResults"], *, query_id: int = ..., error: str | None = ..., shipping_options: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setBotPrecheckoutResults"], *, success: bool | None = ..., query_id: int = ..., error: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.uploadMedia"], *, business_connection_id: str | None = ..., peer: dict[str, Any] | Any = ..., media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendScreenshotNotification"], *, peer: dict[str, Any] | Any = ..., reply_to: dict[str, Any] | Any = ..., random_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFavedStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.faveSticker"], *, id: dict[str, Any] | Any = ..., unfave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getUnreadMentions"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., offset_id: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readMentions"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getRecentLocations"], *, peer: dict[str, Any] | Any = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendMultiMedia"], *, silent: bool | None = ..., background: bool | None = ..., clear_draft: bool | None = ..., noforwards: bool | None = ..., update_stickersets_order: bool | None = ..., invert_media: bool | None = ..., allow_paid_floodskip: bool | None = ..., peer: dict[str, Any] | Any = ..., reply_to: dict[str, Any] | Any | None = ..., multi_media: list[dict[str, Any] | Any] = ..., schedule_date: int | None = ..., send_as: dict[str, Any] | Any | None = ..., quick_reply_shortcut: dict[str, Any] | Any | None = ..., effect: int | None = ..., allow_paid_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.uploadEncryptedFile"], *, peer: dict[str, Any] | Any = ..., file: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchStickerSets"], *, exclude_featured: bool | None = ..., q: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSplitRanges"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.markDialogUnread"], *, unread: bool | None = ..., parent_peer: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDialogUnreadMarks"], *, parent_peer: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.clearAllDrafts"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.updatePinnedMessage"], *, silent: bool | None = ..., unpin: bool | None = ..., pm_oneside: bool | None = ..., peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendVote"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., options: list[bytes] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPollResults"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., poll_hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getOnlines"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatAbout"], *, peer: dict[str, Any] | Any = ..., about: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatDefaultBannedRights"], *, peer: dict[str, Any] | Any = ..., banned_rights: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiKeywords"], *, lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiKeywordsDifference"], *, lang_code: str = ..., from_version: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiKeywordsLanguages"], *, lang_codes: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiURL"], *, lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSearchCounters"], *, peer: dict[str, Any] | Any = ..., saved_peer_id: dict[str, Any] | Any | None = ..., top_msg_id: int | None = ..., filters: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestUrlAuth"], *, peer: dict[str, Any] | Any | None = ..., msg_id: int | None = ..., button_id: int | None = ..., url: str | None = ..., in_app_origin: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.acceptUrlAuth"], *, write_allowed: bool | None = ..., share_phone_number: bool | None = ..., peer: dict[str, Any] | Any | None = ..., msg_id: int | None = ..., button_id: int | None = ..., url: str | None = ..., match_code: str | None = ..., tonconnect_session: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.hidePeerSettingsBar"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getScheduledHistory"], *, peer: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getScheduledMessages"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendScheduledMessages"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteScheduledMessages"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPollVotes"], *, peer: dict[str, Any] | Any = ..., id: int = ..., option: bytes | None = ..., offset: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleStickerSets"], *, uninstall: bool | None = ..., archive: bool | None = ..., unarchive: bool | None = ..., stickersets: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDialogFilters"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSuggestedDialogFilters"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.updateDialogFilter"], *, id: int = ..., filter: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.updateDialogFiltersOrder"], *, order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getOldFeaturedStickers"], *, offset: int = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getReplies"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., offset_id: int = ..., offset_date: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDiscussionMessage"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readDiscussion"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., read_max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.unpinAllMessages"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., saved_peer_id: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteChat"], *, chat_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deletePhoneCallHistory"], *, revoke: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.checkHistoryImport"], *, import_head: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.initHistoryImport"], *, peer: dict[str, Any] | Any = ..., file: dict[str, Any] | Any = ..., media_count: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.uploadImportedMedia"], *, peer: dict[str, Any] | Any = ..., import_id: int = ..., file_name: str = ..., media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.startHistoryImport"], *, peer: dict[str, Any] | Any = ..., import_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getExportedChatInvites"], *, revoked: bool | None = ..., peer: dict[str, Any] | Any = ..., admin_id: dict[str, Any] | Any = ..., offset_date: int | None = ..., offset_link: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getExportedChatInvite"], *, peer: dict[str, Any] | Any = ..., link: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editExportedChatInvite"], *, revoked: bool | None = ..., peer: dict[str, Any] | Any = ..., link: str = ..., expire_date: int | None = ..., usage_limit: int | None = ..., request_needed: bool | None = ..., title: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteRevokedExportedChatInvites"], *, peer: dict[str, Any] | Any = ..., admin_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteExportedChatInvite"], *, peer: dict[str, Any] | Any = ..., link: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAdminsWithInvites"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getChatInviteImporters"], *, requested: bool | None = ..., subscription_expired: bool | None = ..., peer: dict[str, Any] | Any = ..., link: str | None = ..., q: str | None = ..., offset_date: int = ..., offset_user: dict[str, Any] | Any = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setHistoryTTL"], *, peer: dict[str, Any] | Any = ..., period: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.checkHistoryImportPeer"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setChatTheme"], *, peer: dict[str, Any] | Any = ..., theme: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessageReadParticipants"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSearchResultsCalendar"], *, peer: dict[str, Any] | Any = ..., saved_peer_id: dict[str, Any] | Any | None = ..., filter: dict[str, Any] | Any = ..., offset_id: int = ..., offset_date: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSearchResultsPositions"], *, peer: dict[str, Any] | Any = ..., saved_peer_id: dict[str, Any] | Any | None = ..., filter: dict[str, Any] | Any = ..., offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.hideChatJoinRequest"], *, approved: bool | None = ..., peer: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.hideAllChatJoinRequests"], *, approved: bool | None = ..., peer: dict[str, Any] | Any = ..., link: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleNoForwards"], *, peer: dict[str, Any] | Any = ..., enabled: bool = ..., request_msg_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.saveDefaultSendAs"], *, peer: dict[str, Any] | Any = ..., send_as: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendReaction"], *, big: bool | None = ..., add_to_recent: bool | None = ..., peer: dict[str, Any] | Any = ..., msg_id: int = ..., reaction: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessagesReactions"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMessageReactionsList"], *, peer: dict[str, Any] | Any = ..., id: int = ..., reaction: dict[str, Any] | Any | None = ..., offset: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setChatAvailableReactions"], *, peer: dict[str, Any] | Any = ..., available_reactions: dict[str, Any] | Any = ..., reactions_limit: int | None = ..., paid_enabled: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAvailableReactions"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setDefaultReaction"], *, reaction: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.translateText"], *, peer: dict[str, Any] | Any | None = ..., id: list[int] | None = ..., text: list[dict[str, Any] | Any] | None = ..., to_lang: str = ..., tone: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getUnreadReactions"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., saved_peer_id: dict[str, Any] | Any | None = ..., offset_id: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readReactions"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., saved_peer_id: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchSentMedia"], *, q: str = ..., filter: dict[str, Any] | Any = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAttachMenuBots"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAttachMenuBot"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleBotInAttachMenu"], *, write_allowed: bool | None = ..., bot: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestWebView"], *, from_bot_menu: bool | None = ..., silent: bool | None = ..., compact: bool | None = ..., fullscreen: bool | None = ..., peer: dict[str, Any] | Any = ..., bot: dict[str, Any] | Any = ..., url: str | None = ..., start_param: str | None = ..., theme_params: dict[str, Any] | Any | None = ..., platform: str = ..., reply_to: dict[str, Any] | Any | None = ..., send_as: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.prolongWebView"], *, silent: bool | None = ..., peer: dict[str, Any] | Any = ..., bot: dict[str, Any] | Any = ..., query_id: int = ..., reply_to: dict[str, Any] | Any | None = ..., send_as: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestSimpleWebView"], *, from_switch_webview: bool | None = ..., from_side_menu: bool | None = ..., compact: bool | None = ..., fullscreen: bool | None = ..., bot: dict[str, Any] | Any = ..., url: str | None = ..., start_param: str | None = ..., theme_params: dict[str, Any] | Any | None = ..., platform: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendWebViewResultMessage"], *, bot_query_id: str = ..., result: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendWebViewData"], *, bot: dict[str, Any] | Any = ..., random_id: int = ..., button_text: str = ..., data: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.transcribeAudio"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.rateTranscribedAudio"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., transcription_id: int = ..., good: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getCustomEmojiDocuments"], *, document_id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFeaturedEmojiStickers"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportReaction"], *, peer: dict[str, Any] | Any = ..., id: int = ..., reaction_peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getTopReactions"], *, limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getRecentReactions"], *, limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.clearRecentReactions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getExtendedMedia"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setDefaultHistoryTTL"], *, period: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDefaultHistoryTTL"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendBotRequestedPeer"], *, peer: dict[str, Any] | Any = ..., msg_id: int | None = ..., webapp_req_id: str | None = ..., button_id: int = ..., requested_peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiGroups"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiStatusGroups"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiProfilePhotoGroups"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchCustomEmoji"], *, emoticon: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.togglePeerTranslations"], *, disabled: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getBotApp"], *, app: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestAppWebView"], *, write_allowed: bool | None = ..., compact: bool | None = ..., fullscreen: bool | None = ..., peer: dict[str, Any] | Any = ..., app: dict[str, Any] | Any = ..., start_param: str | None = ..., theme_params: dict[str, Any] | Any | None = ..., platform: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setChatWallPaper"], *, for_both: bool | None = ..., revert: bool | None = ..., peer: dict[str, Any] | Any = ..., wallpaper: dict[str, Any] | Any | None = ..., settings: dict[str, Any] | Any | None = ..., id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchEmojiStickerSets"], *, exclude_featured: bool | None = ..., q: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSavedDialogs"], *, exclude_pinned: bool | None = ..., parent_peer: dict[str, Any] | Any | None = ..., offset_date: int = ..., offset_id: int = ..., offset_peer: dict[str, Any] | Any = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSavedHistory"], *, parent_peer: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any = ..., offset_id: int = ..., offset_date: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteSavedHistory"], *, parent_peer: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any = ..., max_id: int = ..., min_date: int | None = ..., max_date: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPinnedSavedDialogs"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleSavedDialogPin"], *, pinned: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reorderPinnedSavedDialogs"], *, force: bool | None = ..., order: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSavedReactionTags"], *, peer: dict[str, Any] | Any | None = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.updateSavedReactionTag"], *, reaction: dict[str, Any] | Any = ..., title: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getDefaultTagReactions"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getOutboxReadDate"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getQuickReplies"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reorderQuickReplies"], *, order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.checkQuickReplyShortcut"], *, shortcut: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editQuickReplyShortcut"], *, shortcut_id: int = ..., shortcut: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteQuickReplyShortcut"], *, shortcut_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getQuickReplyMessages"], *, shortcut_id: int = ..., id: list[int] | None = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendQuickReplyMessages"], *, peer: dict[str, Any] | Any = ..., shortcut_id: int = ..., id: list[int] = ..., random_id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteQuickReplyMessages"], *, shortcut_id: int = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleDialogFilterTags"], *, enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getMyStickers"], *, offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiStickerGroups"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getAvailableEffects"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editFactCheck"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., text: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteFactCheck"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFactCheck"], *, peer: dict[str, Any] | Any = ..., msg_id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestMainWebView"], *, compact: bool | None = ..., fullscreen: bool | None = ..., peer: dict[str, Any] | Any = ..., bot: dict[str, Any] | Any = ..., start_param: str | None = ..., theme_params: dict[str, Any] | Any | None = ..., platform: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.sendPaidReaction"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., count: int = ..., random_id: int = ..., private: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.togglePaidReactionPrivacy"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., private: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPaidReactionPrivacy"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.viewSponsoredMessage"], *, random_id: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.clickSponsoredMessage"], *, media: bool | None = ..., fullscreen: bool | None = ..., random_id: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportSponsoredMessage"], *, random_id: bytes = ..., option: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSponsoredMessages"], *, peer: dict[str, Any] | Any = ..., msg_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.savePreparedInlineMessage"], *, result: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ..., peer_types: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPreparedInlineMessage"], *, bot: dict[str, Any] | Any = ..., id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.searchStickers"], *, emojis: bool | None = ..., q: str = ..., emoticon: str = ..., lang_code: list[str] = ..., offset: int = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportMessagesDelivery"], *, push: bool | None = ..., peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getSavedDialogsByID"], *, parent_peer: dict[str, Any] | Any | None = ..., ids: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readSavedHistory"], *, parent_peer: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ..., max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleTodoCompleted"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., completed: list[int] = ..., incompleted: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.appendTodoList"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., list: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.toggleSuggestedPostApproval"], *, reject: bool | None = ..., peer: dict[str, Any] | Any = ..., msg_id: int = ..., schedule_date: int | None = ..., reject_comment: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getForumTopics"], *, peer: dict[str, Any] | Any = ..., q: str | None = ..., icon_emoji_id: int | None = ..., closed: bool | None = ..., offset_date: int = ..., offset_id: int = ..., offset_topic: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getForumTopicsByID"], *, peer: dict[str, Any] | Any = ..., topics: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editForumTopic"], *, peer: dict[str, Any] | Any = ..., topic_id: int = ..., title: str | None = ..., icon_emoji_id: int | None = ..., closed: bool | None = ..., hidden: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.updatePinnedForumTopic"], *, peer: dict[str, Any] | Any = ..., topic_id: int = ..., pinned: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reorderPinnedForumTopics"], *, force: bool | None = ..., peer: dict[str, Any] | Any = ..., order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.createForumTopic"], *, title_missing: bool | None = ..., peer: dict[str, Any] | Any = ..., title: str = ..., icon_color: int | None = ..., icon_emoji_id: int | None = ..., random_id: int = ..., send_as: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteTopicHistory"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getEmojiGameInfo"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.summarizeText"], *, peer: dict[str, Any] | Any = ..., id: int = ..., to_lang: str | None = ..., tone: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatCreator"], *, peer: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ..., password: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getFutureChatCreatorAfterLeave"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editChatParticipantRank"], *, peer: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ..., rank: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.declineUrlAuth"], *, url: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.checkUrlAuthMatchCode"], *, url: str = ..., match_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.composeMessageWithAI"], *, proofread: bool | None = ..., emojify: bool | None = ..., text: dict[str, Any] | Any = ..., translate_to_lang: str | None = ..., tone: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportReadMetrics"], *, peer: dict[str, Any] | Any = ..., metrics: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportMusicListen"], *, id: dict[str, Any] | Any = ..., listened_duration: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.addPollAnswer"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., answer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deletePollAnswer"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., option: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getUnreadPollVotes"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ..., offset_id: int = ..., add_offset: int = ..., limit: int = ..., max_id: int = ..., min_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.readPollVotes"], *, peer: dict[str, Any] | Any = ..., top_msg_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setBotGuestChatResult"], *, query_id: int = ..., result: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteParticipantReactions"], *, peer: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.deleteParticipantReaction"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getPersonalChannelHistory"], *, user_id: dict[str, Any] | Any = ..., limit: int = ..., max_id: int = ..., min_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getRichMessage"], *, peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.translateRichMessage"], *, peer: dict[str, Any] | Any | None = ..., id: list[int] | None = ..., text: list[dict[str, Any] | Any] | None = ..., to_lang: str = ..., tone: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.composeRichMessageWithAI"], *, proofread: bool | None = ..., emojify: bool | None = ..., text: dict[str, Any] | Any | None = ..., translate_to_lang: str | None = ..., tone: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.requestChatJoinWebView"], *, query_id: int = ..., theme_params: dict[str, Any] | Any | None = ..., platform: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setShareTheme"], *, peer: dict[str, Any] | Any = ..., theme: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getShareThemeBackdrops"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getBotWidgetQueryAnswer"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., query_type: dict[str, Any] | Any = ..., data: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.setBotWidgetQueryAnswer"], *, query_id: int = ..., result: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editMessageWidgetData"], *, peer: dict[str, Any] | Any = ..., id: int = ..., public_data: str | None = ..., chat_data: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editInlineBotMessageWidgetData"], *, id: dict[str, Any] | Any = ..., public_data: str | None = ..., chat_data: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.editWidgetData"], *, widget_id: int = ..., public_data: str = ..., cache_time: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getWidgetPublicData"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.transcribeAudioFile"], *, file: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getTranscriptionLangs"], *, peer: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.inviteUsersToBot"], *, bot: dict[str, Any] | Any = ..., users: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getTranscriptionModels"], *, version: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportFeedEvents"], *, events: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.reportNotSpam"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["messages.getVoipModels"], *, version: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["updates.getState"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["updates.getDifference"], *, pts: int = ..., pts_limit: int | None = ..., pts_total_limit: int | None = ..., date: int = ..., qts: int = ..., qts_limit: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["updates.getChannelDifference"], *, force: bool | None = ..., channel: dict[str, Any] | Any = ..., filter: dict[str, Any] | Any = ..., pts: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["photos.updateProfilePhoto"], *, fallback: bool | None = ..., bot: dict[str, Any] | Any | None = ..., id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["photos.uploadProfilePhoto"], *, fallback: bool | None = ..., bot: dict[str, Any] | Any | None = ..., file: dict[str, Any] | Any | None = ..., video: dict[str, Any] | Any | None = ..., video_start_ts: float | None = ..., video_emoji_markup: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["photos.deletePhotos"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["photos.getUserPhotos"], *, user_id: dict[str, Any] | Any = ..., offset: int = ..., max_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["photos.uploadContactProfilePhoto"], *, suggest: bool | None = ..., save: bool | None = ..., user_id: dict[str, Any] | Any = ..., file: dict[str, Any] | Any | None = ..., video: dict[str, Any] | Any | None = ..., video_start_ts: float | None = ..., video_emoji_markup: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.saveFilePart"], *, file_id: int = ..., file_part: int = ..., bytes: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.getFile"], *, precise: bool | None = ..., cdn_supported: bool | None = ..., location: dict[str, Any] | Any = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.saveBigFilePart"], *, file_id: int = ..., file_part: int = ..., file_total_parts: int = ..., bytes: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.getWebFile"], *, location: dict[str, Any] | Any = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.getCdnFile"], *, file_token: bytes = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.reuploadCdnFile"], *, file_token: bytes = ..., request_token: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.getCdnFileHashes"], *, file_token: bytes = ..., offset: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["upload.getFileHashes"], *, location: dict[str, Any] | Any = ..., offset: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getConfig"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getNearestDc"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getAppUpdate"], *, source: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getInviteText"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getSupport"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.setBotUpdatesStatus"], *, pending_updates_count: int = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getCdnConfig"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getRecentMeUrls"], *, referer: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getTermsOfServiceUpdate"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.acceptTermsOfService"], *, id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getDeepLinkInfo"], *, path: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getAppConfig"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.saveAppLog"], *, events: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getPassportConfig"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getSupportName"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getUserInfo"], *, user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.editUserInfo"], *, user_id: dict[str, Any] | Any = ..., message: str = ..., entities: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getPromoData"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.hidePromoData"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.dismissSuggestion"], *, peer: dict[str, Any] | Any = ..., suggestion: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getCountriesList"], *, lang_code: str = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getPremiumPromo"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getPeerColors"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getPeerProfileColors"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["help.getTimezonesList"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.readHistory"], *, channel: dict[str, Any] | Any = ..., max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.deleteMessages"], *, channel: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.reportSpam"], *, channel: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getMessages"], *, channel: dict[str, Any] | Any = ..., id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getParticipants"], *, channel: dict[str, Any] | Any = ..., filter: dict[str, Any] | Any = ..., offset: int = ..., limit: int = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getParticipant"], *, channel: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getChannels"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getFullChannel"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.createChannel"], *, broadcast: bool | None = ..., megagroup: bool | None = ..., for_import: bool | None = ..., forum: bool | None = ..., title: str = ..., about: str = ..., geo_point: dict[str, Any] | Any | None = ..., address: str | None = ..., ttl_period: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editAdmin"], *, channel: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ..., admin_rights: dict[str, Any] | Any = ..., rank: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editTitle"], *, channel: dict[str, Any] | Any = ..., title: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editPhoto"], *, channel: dict[str, Any] | Any = ..., photo: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.checkUsername"], *, channel: dict[str, Any] | Any = ..., username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.updateUsername"], *, channel: dict[str, Any] | Any = ..., username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.joinChannel"], *, for_news: bool | None = ..., channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.leaveChannel"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.inviteToChannel"], *, channel: dict[str, Any] | Any = ..., users: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.deleteChannel"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.exportMessageLink"], *, grouped: bool | None = ..., thread: bool | None = ..., channel: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleSignatures"], *, signatures_enabled: bool | None = ..., profiles_enabled: bool | None = ..., channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getAdminedPublicChannels"], *, by_location: bool | None = ..., check_limit: bool | None = ..., for_personal: bool | None = ..., for_community_peer: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editBanned"], *, channel: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ..., banned_rights: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getAdminLog"], *, channel: dict[str, Any] | Any = ..., q: str = ..., events_filter: dict[str, Any] | Any | None = ..., admins: list[dict[str, Any] | Any] | None = ..., max_id: int = ..., min_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.setStickers"], *, channel: dict[str, Any] | Any = ..., stickerset: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.readMessageContents"], *, channel: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.deleteHistory"], *, for_everyone: bool | None = ..., channel: dict[str, Any] | Any = ..., max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.togglePreHistoryHidden"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getLeftChannels"], *, offset: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getGroupsForDiscussion"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.setDiscussionGroup"], *, broadcast: dict[str, Any] | Any = ..., group: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editLocation"], *, channel: dict[str, Any] | Any = ..., geo_point: dict[str, Any] | Any = ..., address: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleSlowMode"], *, channel: dict[str, Any] | Any = ..., seconds: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getInactiveChannels"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.convertToGigagroup"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getSendAs"], *, for_paid_reactions: bool | None = ..., for_live_stories: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.deleteParticipantHistory"], *, channel: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleJoinToSend"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleJoinRequest"], *, apply_to_invites: bool | None = ..., channel: dict[str, Any] | Any = ..., enabled: bool = ..., guard_bot: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.reorderUsernames"], *, channel: dict[str, Any] | Any = ..., order: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleUsername"], *, channel: dict[str, Any] | Any = ..., username: str = ..., active: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.deactivateAllUsernames"], *, channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleForum"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ..., tabs: bool = ..., sidebar: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleAntiSpam"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.reportAntiSpamFalsePositive"], *, channel: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleParticipantsHidden"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.updateColor"], *, for_profile: bool | None = ..., channel: dict[str, Any] | Any = ..., color: int | None = ..., background_emoji_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleViewForumAsMessages"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getChannelRecommendations"], *, channel: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.updateEmojiStatus"], *, channel: dict[str, Any] | Any = ..., emoji_status: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.setBoostsToUnblockRestrictions"], *, channel: dict[str, Any] | Any = ..., boosts: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.setEmojiStickers"], *, channel: dict[str, Any] | Any = ..., stickerset: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.restrictSponsoredMessages"], *, channel: dict[str, Any] | Any = ..., restricted: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.searchPosts"], *, hashtag: str | None = ..., query: str | None = ..., offset_rate: int = ..., offset_peer: dict[str, Any] | Any = ..., offset_id: int = ..., limit: int = ..., allow_paid_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.updatePaidMessagesPrice"], *, broadcast_messages_allowed: bool | None = ..., channel: dict[str, Any] | Any = ..., send_paid_messages_stars: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.toggleAutotranslation"], *, channel: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.getMessageAuthor"], *, channel: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.checkSearchPostsFlood"], *, query: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.setMainProfileTab"], *, channel: dict[str, Any] | Any = ..., tab: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["channels.editChannelNews"], *, channel: dict[str, Any] | Any = ..., news: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.sendCustomRequest"], *, custom_method: str = ..., params: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.answerWebhookJSONQuery"], *, query_id: int = ..., data: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotCommands"], *, scope: dict[str, Any] | Any = ..., lang_code: str = ..., commands: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.resetBotCommands"], *, scope: dict[str, Any] | Any = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getBotCommands"], *, scope: dict[str, Any] | Any = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotMenuButton"], *, user_id: dict[str, Any] | Any = ..., button: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getBotMenuButton"], *, user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotBroadcastDefaultAdminRights"], *, admin_rights: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotGroupDefaultAdminRights"], *, admin_rights: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotInfo"], *, bot: dict[str, Any] | Any | None = ..., lang_code: str = ..., name: str | None = ..., about: str | None = ..., description: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getBotInfo"], *, bot: dict[str, Any] | Any | None = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.reorderUsernames"], *, bot: dict[str, Any] | Any = ..., order: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.toggleUsername"], *, bot: dict[str, Any] | Any = ..., username: str = ..., active: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.canSendMessage"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.allowSendMessage"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.invokeWebViewCustomMethod"], *, bot: dict[str, Any] | Any = ..., custom_method: str = ..., params: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getPopularAppBots"], *, offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.addPreviewMedia"], *, bot: dict[str, Any] | Any = ..., lang_code: str = ..., media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.editPreviewMedia"], *, bot: dict[str, Any] | Any = ..., lang_code: str = ..., media: dict[str, Any] | Any = ..., new_media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.deletePreviewMedia"], *, bot: dict[str, Any] | Any = ..., lang_code: str = ..., media: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.reorderPreviewMedias"], *, bot: dict[str, Any] | Any = ..., lang_code: str = ..., order: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getPreviewInfo"], *, bot: dict[str, Any] | Any = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getPreviewMedias"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.updateUserEmojiStatus"], *, user_id: dict[str, Any] | Any = ..., emoji_status: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.toggleUserEmojiStatusPermission"], *, bot: dict[str, Any] | Any = ..., enabled: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.checkDownloadFileParams"], *, bot: dict[str, Any] | Any = ..., file_name: str = ..., url: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getAdminedBots"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.updateStarRefProgram"], *, bot: dict[str, Any] | Any = ..., commission_permille: int = ..., duration_months: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setCustomVerification"], *, enabled: bool | None = ..., bot: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any = ..., custom_description: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getBotRecommendations"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.checkUsername"], *, additional: bool | None = ..., username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.createBot"], *, via_deeplink: bool | None = ..., name: str = ..., username: str = ..., manager_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.exportBotToken"], *, bot: dict[str, Any] | Any = ..., revoke: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.requestWebViewButton"], *, user_id: dict[str, Any] | Any = ..., button: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getRequestedWebViewButton"], *, bot: dict[str, Any] | Any = ..., webapp_req_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getAccessSettings"], *, bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.editAccessSettings"], *, restricted: bool | None = ..., bot: dict[str, Any] | Any = ..., add_users: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setJoinChatResults"], *, query_id: int = ..., result: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.addUsername"], *, bot: dict[str, Any] | Any = ..., username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.removeUsername"], *, bot: dict[str, Any] | Any = ..., username: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.setBotSettings"], *, bot: dict[str, Any] | Any | None = ..., inline_mode: bool | None = ..., inline_placeholder: str | None = ..., inline_geo: bool | None = ..., inline_feedback: int | None = ..., nochats: bool | None = ..., chat_history: bool | None = ..., business: bool | None = ..., can_manage_bots: bool | None = ..., guestchat: bool | None = ..., guard: bool | None = ..., forum_view: bool | None = ..., forum_can_manage_topics: bool | None = ..., forum_sidebar: bool | None = ..., bot_to_bot_communication_mode: bool | None = ..., callback_mode: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getProfileWidgetQueryAnswer"], *, bot: dict[str, Any] | Any = ..., query_type: dict[str, Any] | Any = ..., data: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.editProfileWidgetData"], *, cache_time: int | None = ..., public_data: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.editProfileWidgetChatData"], *, user_id: dict[str, Any] | Any = ..., chat_data: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["bots.getProfileWidgetPublicData"], *, bot: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getPaymentForm"], *, invoice: dict[str, Any] | Any = ..., theme_params: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getPaymentReceipt"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.validateRequestedInfo"], *, save: bool | None = ..., invoice: dict[str, Any] | Any = ..., info: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.sendPaymentForm"], *, form_id: int = ..., invoice: dict[str, Any] | Any = ..., requested_info_id: str | None = ..., shipping_option_id: str | None = ..., credentials: dict[str, Any] | Any = ..., tip_amount: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getSavedInfo"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.clearSavedInfo"], *, credentials: bool | None = ..., info: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getBankCardData"], *, number: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.exportInvoice"], *, invoice_media: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.assignAppStoreTransaction"], *, receipt: bytes = ..., purpose: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.assignPlayMarketTransaction"], *, receipt: dict[str, Any] | Any = ..., purpose: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getPremiumGiftCodeOptions"], *, boost_peer: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.checkGiftCode"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.applyGiftCode"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getGiveawayInfo"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.launchPrepaidGiveaway"], *, peer: dict[str, Any] | Any = ..., giveaway_id: int = ..., purpose: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsTopupOptions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsStatus"], *, ton: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsTransactions"], *, inbound: bool | None = ..., outbound: bool | None = ..., ascending: bool | None = ..., ton: bool | None = ..., subscription_id: str | None = ..., peer: dict[str, Any] | Any = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.sendStarsForm"], *, form_id: int = ..., invoice: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.refundStarsCharge"], *, user_id: dict[str, Any] | Any = ..., charge_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsRevenueStats"], *, dark: bool | None = ..., ton: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsRevenueWithdrawalUrl"], *, ton: bool | None = ..., peer: dict[str, Any] | Any = ..., amount: int | None = ..., password: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsRevenueAdsAccountUrl"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsTransactionsByID"], *, ton: bool | None = ..., peer: dict[str, Any] | Any = ..., id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsGiftOptions"], *, user_id: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsSubscriptions"], *, missing_balance: bool | None = ..., peer: dict[str, Any] | Any = ..., offset: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.changeStarsSubscription"], *, peer: dict[str, Any] | Any = ..., subscription_id: str = ..., canceled: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.fulfillStarsSubscription"], *, peer: dict[str, Any] | Any = ..., subscription_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarsGiveawayOptions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGifts"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.saveStarGift"], *, unsave: bool | None = ..., stargift: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.convertStarGift"], *, stargift: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.botCancelStarsSubscription"], *, restore: bool | None = ..., user_id: dict[str, Any] | Any = ..., charge_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getConnectedStarRefBots"], *, peer: dict[str, Any] | Any = ..., offset_date: int | None = ..., offset_link: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getConnectedStarRefBot"], *, peer: dict[str, Any] | Any = ..., bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getSuggestedStarRefBots"], *, order_by_revenue: bool | None = ..., order_by_date: bool | None = ..., peer: dict[str, Any] | Any = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.connectStarRefBot"], *, peer: dict[str, Any] | Any = ..., bot: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.editConnectedStarRefBot"], *, revoked: bool | None = ..., peer: dict[str, Any] | Any = ..., link: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftUpgradePreview"], *, gift_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.upgradeStarGift"], *, keep_original_details: bool | None = ..., stargift: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.transferStarGift"], *, stargift: dict[str, Any] | Any = ..., to_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getUniqueStarGift"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getSavedStarGifts"], *, exclude_unsaved: bool | None = ..., exclude_saved: bool | None = ..., exclude_unlimited: bool | None = ..., exclude_unique: bool | None = ..., sort_by_value: bool | None = ..., exclude_upgradable: bool | None = ..., exclude_unupgradable: bool | None = ..., peer_color_available: bool | None = ..., exclude_hosted: bool | None = ..., peer: dict[str, Any] | Any = ..., collection_id: int | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getSavedStarGift"], *, stargift: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftWithdrawalUrl"], *, stargift: dict[str, Any] | Any = ..., tmp_password: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.toggleChatStarGiftNotifications"], *, enabled: bool | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.toggleStarGiftsPinnedToTop"], *, peer: dict[str, Any] | Any = ..., stargift: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.canPurchaseStore"], *, purpose: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getResaleStarGifts"], *, sort_by_price: bool | None = ..., sort_by_num: bool | None = ..., for_craft: bool | None = ..., stars_only: bool | None = ..., ton_only: bool | None = ..., fragment_only: bool | None = ..., attributes_hash: int | None = ..., gift_id: int = ..., attributes: list[dict[str, Any] | Any] | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.updateStarGiftPrice"], *, stargift: dict[str, Any] | Any = ..., resell_amount: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.createStarGiftCollection"], *, peer: dict[str, Any] | Any = ..., title: str = ..., stargift: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.updateStarGiftCollection"], *, peer: dict[str, Any] | Any = ..., collection_id: int = ..., title: str | None = ..., delete_stargift: list[dict[str, Any] | Any] | None = ..., add_stargift: list[dict[str, Any] | Any] | None = ..., order: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.reorderStarGiftCollections"], *, peer: dict[str, Any] | Any = ..., order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.deleteStarGiftCollection"], *, peer: dict[str, Any] | Any = ..., collection_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftCollections"], *, peer: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getUniqueStarGiftValueInfo"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.checkCanSendGift"], *, gift_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftAuctionState"], *, auction: dict[str, Any] | Any = ..., version: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftAuctionAcquiredGifts"], *, gift_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftActiveAuctions"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.resolveStarGiftOffer"], *, decline: bool | None = ..., offer_msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.sendStarGiftOffer"], *, peer: dict[str, Any] | Any = ..., slug: str = ..., price: dict[str, Any] | Any = ..., duration: int = ..., random_id: int = ..., allow_paid_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getStarGiftUpgradeAttributes"], *, gift_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getCraftStarGifts"], *, gift_id: int = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.craftStarGift"], *, stargift: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getCurrencyRates"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getOnrampProviders"], *, crypto_currency: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getOnrampBaseCurrencies"], *, provider: str = ..., crypto_currency: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getOnrampAvailability"], *, provider: str = ..., crypto_currency: str = ..., base_currency: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getOnrampLimits"], *, provider: str = ..., crypto_currency: str = ..., base_currency: str = ..., payment_method: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getOnrampQuote"], *, provider: str = ..., crypto_currency: str = ..., base_currency: str = ..., base_amount: str | None = ..., crypto_amount: str | None = ..., payment_method: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.createOnrampSession"], *, provider: str = ..., crypto_currency: str = ..., address: str = ..., payment_method: str | None = ..., base_currency: str | None = ..., base_amount: str | None = ..., memo: str | None = ..., theme: str | None = ..., success_return_url: str | None = ..., fail_return_url: str | None = ..., crypto_amount: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.withdrawStarGift"], *, keep_on_profile: bool | None = ..., stargift: dict[str, Any] | Any = ..., tmp_password: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.depositStarGift"], *, hide_sender: bool | None = ..., peer: dict[str, Any] | Any = ..., slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.displayStarGift"], *, peer: dict[str, Any] | Any | None = ..., slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.deleteStarGift"], *, stargift: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.withdrawStarsRevenueToWallet"], *, ton: bool | None = ..., peer: dict[str, Any] | Any = ..., amount: int | None = ..., tmp_password: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.buyStarGiftOnchain"], *, show_name: bool | None = ..., slug: str = ..., expected_amount: int = ..., peer: dict[str, Any] | Any | None = ..., message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.updateStarGiftOnchainPrice"], *, slug: str = ..., amount: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.cancelStarGiftOnchainSale"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.sendStarGiftOnchainOffer"], *, slug: str = ..., amount: int = ..., duration: int = ..., random_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.acceptStarGiftOnchainOffer"], *, offer_msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.declineStarGiftOnchainOffer"], *, offer_msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.cancelStarGiftOnchainOffer"], *, offer_msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["payments.getResaleStarGiftsMerged"], *, sort_by_price: bool | None = ..., sort_by_num: bool | None = ..., sort_desc: bool | None = ..., stars_only: bool | None = ..., ton_only: bool | None = ..., attributes_hash: int | None = ..., gift_ids: list[int] = ..., attributes: list[dict[str, Any] | Any] | None = ..., query: str | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.createStickerSet"], *, masks: bool | None = ..., emojis: bool | None = ..., text_color: bool | None = ..., user_id: dict[str, Any] | Any = ..., title: str = ..., short_name: str = ..., thumb: dict[str, Any] | Any | None = ..., stickers: list[dict[str, Any] | Any] = ..., software: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.removeStickerFromSet"], *, sticker: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.changeStickerPosition"], *, sticker: dict[str, Any] | Any = ..., position: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.addStickerToSet"], *, stickerset: dict[str, Any] | Any = ..., sticker: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.setStickerSetThumb"], *, stickerset: dict[str, Any] | Any = ..., thumb: dict[str, Any] | Any | None = ..., thumb_document_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.checkShortName"], *, short_name: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.suggestShortName"], *, title: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.changeSticker"], *, sticker: dict[str, Any] | Any = ..., emoji: str | None = ..., mask_coords: dict[str, Any] | Any | None = ..., keywords: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.renameStickerSet"], *, stickerset: dict[str, Any] | Any = ..., title: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.deleteStickerSet"], *, stickerset: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stickers.replaceSticker"], *, sticker: dict[str, Any] | Any = ..., new_sticker: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getCallConfig"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.requestCall"], *, video: bool | None = ..., user_id: dict[str, Any] | Any = ..., random_id: int = ..., g_a_hash: bytes = ..., protocol: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.acceptCall"], *, peer: dict[str, Any] | Any = ..., g_b: bytes = ..., protocol: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.confirmCall"], *, peer: dict[str, Any] | Any = ..., g_a: bytes = ..., key_fingerprint: int = ..., protocol: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.receivedCall"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.discardCall"], *, video: bool | None = ..., peer: dict[str, Any] | Any = ..., duration: int = ..., reason: dict[str, Any] | Any = ..., connection_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.setCallRating"], *, user_initiative: bool | None = ..., peer: dict[str, Any] | Any = ..., rating: int = ..., comment: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.saveCallDebug"], *, peer: dict[str, Any] | Any = ..., debug: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.sendSignalingData"], *, peer: dict[str, Any] | Any = ..., data: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.createGroupCall"], *, rtmp_stream: bool | None = ..., peer: dict[str, Any] | Any = ..., random_id: int = ..., title: str | None = ..., schedule_date: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.joinGroupCall"], *, muted: bool | None = ..., video_stopped: bool | None = ..., call: dict[str, Any] | Any = ..., join_as: dict[str, Any] | Any = ..., invite_hash: str | None = ..., public_key: int | None = ..., block: bytes | None = ..., params: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.leaveGroupCall"], *, call: dict[str, Any] | Any = ..., source: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.inviteToGroupCall"], *, call: dict[str, Any] | Any = ..., users: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.discardGroupCall"], *, call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.toggleGroupCallSettings"], *, reset_invite_hash: bool | None = ..., call: dict[str, Any] | Any = ..., join_muted: bool | None = ..., messages_enabled: bool | None = ..., send_paid_messages_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCall"], *, call: dict[str, Any] | Any = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupParticipants"], *, call: dict[str, Any] | Any = ..., ids: list[dict[str, Any] | Any] = ..., sources: list[int] = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.checkGroupCall"], *, call: dict[str, Any] | Any = ..., sources: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.toggleGroupCallRecord"], *, start: bool | None = ..., video: bool | None = ..., call: dict[str, Any] | Any = ..., title: str | None = ..., video_portrait: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.editGroupCallParticipant"], *, call: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ..., muted: bool | None = ..., volume: int | None = ..., raise_hand: bool | None = ..., video_stopped: bool | None = ..., video_paused: bool | None = ..., presentation_paused: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.editGroupCallTitle"], *, call: dict[str, Any] | Any = ..., title: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCallJoinAs"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.exportGroupCallInvite"], *, can_self_unmute: bool | None = ..., call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.toggleGroupCallStartSubscription"], *, call: dict[str, Any] | Any = ..., subscribed: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.startScheduledGroupCall"], *, call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.saveDefaultGroupCallJoinAs"], *, peer: dict[str, Any] | Any = ..., join_as: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.joinGroupCallPresentation"], *, call: dict[str, Any] | Any = ..., params: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.leaveGroupCallPresentation"], *, call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCallStreamChannels"], *, call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCallStreamRtmpUrl"], *, live_story: bool | None = ..., peer: dict[str, Any] | Any = ..., revoke: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.saveCallLog"], *, peer: dict[str, Any] | Any = ..., file: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.createConferenceCall"], *, muted: bool | None = ..., video_stopped: bool | None = ..., join: bool | None = ..., random_id: int = ..., public_key: int | None = ..., block: bytes | None = ..., params: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.deleteConferenceCallParticipants"], *, only_left: bool | None = ..., kick: bool | None = ..., call: dict[str, Any] | Any = ..., ids: list[int] = ..., block: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.sendConferenceCallBroadcast"], *, call: dict[str, Any] | Any = ..., block: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.inviteConferenceCallParticipant"], *, video: bool | None = ..., call: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.declineConferenceCallInvite"], *, msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCallChainBlocks"], *, call: dict[str, Any] | Any = ..., sub_chain_id: int = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.sendGroupCallMessage"], *, call: dict[str, Any] | Any = ..., random_id: int = ..., message: dict[str, Any] | Any = ..., allow_paid_stars: int | None = ..., send_as: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.sendGroupCallEncryptedMessage"], *, call: dict[str, Any] | Any = ..., encrypted_message: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.deleteGroupCallMessages"], *, report_spam: bool | None = ..., call: dict[str, Any] | Any = ..., messages: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.deleteGroupCallParticipantMessages"], *, report_spam: bool | None = ..., call: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.getGroupCallStars"], *, call: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["phone.saveDefaultSendAs"], *, call: dict[str, Any] | Any = ..., send_as: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["langpack.getLangPack"], *, lang_pack: str = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["langpack.getStrings"], *, lang_pack: str = ..., lang_code: str = ..., keys: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["langpack.getDifference"], *, lang_pack: str = ..., lang_code: str = ..., from_version: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["langpack.getLanguages"], *, lang_pack: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["langpack.getLanguage"], *, lang_pack: str = ..., lang_code: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["folders.editPeerFolders"], *, folder_peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getBroadcastStats"], *, dark: bool | None = ..., channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.loadAsyncGraph"], *, token: str = ..., x: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getMegagroupStats"], *, dark: bool | None = ..., channel: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getMessagePublicForwards"], *, channel: dict[str, Any] | Any = ..., msg_id: int = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getMessageStats"], *, dark: bool | None = ..., channel: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getStoryStats"], *, dark: bool | None = ..., peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getStoryPublicForwards"], *, peer: dict[str, Any] | Any = ..., id: int = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stats.getPollStats"], *, dark: bool | None = ..., peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.exportChatlistInvite"], *, chatlist: dict[str, Any] | Any = ..., title: str = ..., peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.deleteExportedInvite"], *, chatlist: dict[str, Any] | Any = ..., slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.editExportedInvite"], *, chatlist: dict[str, Any] | Any = ..., slug: str = ..., title: str | None = ..., peers: list[dict[str, Any] | Any] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.getExportedInvites"], *, chatlist: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.checkChatlistInvite"], *, slug: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.joinChatlistInvite"], *, slug: str = ..., peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.getChatlistUpdates"], *, chatlist: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.joinChatlistUpdates"], *, chatlist: dict[str, Any] | Any = ..., peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.hideChatlistUpdates"], *, chatlist: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.getLeaveChatlistSuggestions"], *, chatlist: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["chatlists.leaveChatlist"], *, chatlist: dict[str, Any] | Any = ..., peers: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.canSendStory"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.sendStory"], *, pinned: bool | None = ..., noforwards: bool | None = ..., fwd_modified: bool | None = ..., peer: dict[str, Any] | Any = ..., media: dict[str, Any] | Any = ..., media_areas: list[dict[str, Any] | Any] | None = ..., caption: str | None = ..., entities: list[dict[str, Any] | Any] | None = ..., privacy_rules: list[dict[str, Any] | Any] = ..., random_id: int = ..., period: int | None = ..., fwd_from_id: dict[str, Any] | Any | None = ..., fwd_from_story: int | None = ..., albums: list[int] | None = ..., music: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.editStory"], *, peer: dict[str, Any] | Any = ..., id: int = ..., media: dict[str, Any] | Any | None = ..., media_areas: list[dict[str, Any] | Any] | None = ..., caption: str | None = ..., entities: list[dict[str, Any] | Any] | None = ..., privacy_rules: list[dict[str, Any] | Any] | None = ..., music: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.deleteStories"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.togglePinned"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ..., pinned: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getAllStories"], *, next: bool | None = ..., hidden: bool | None = ..., state: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getPinnedStories"], *, peer: dict[str, Any] | Any = ..., offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getStoriesArchive"], *, peer: dict[str, Any] | Any = ..., offset_id: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getStoriesByID"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.toggleAllStoriesHidden"], *, hidden: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.readStories"], *, peer: dict[str, Any] | Any = ..., max_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.incrementStoryViews"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getStoryViewsList"], *, just_contacts: bool | None = ..., reactions_first: bool | None = ..., forwards_first: bool | None = ..., peer: dict[str, Any] | Any = ..., q: str | None = ..., id: int = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getStoriesViews"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.exportStoryLink"], *, peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.report"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ..., option: bytes = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.activateStealthMode"], *, past: bool | None = ..., future: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.sendReaction"], *, add_to_recent: bool | None = ..., peer: dict[str, Any] | Any = ..., story_id: int = ..., reaction: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getPeerStories"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getAllReadPeerStories"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getPeerMaxIDs"], *, id: list[dict[str, Any] | Any] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getChatsToSend"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.togglePeerStoriesHidden"], *, peer: dict[str, Any] | Any = ..., hidden: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getStoryReactionsList"], *, forwards_first: bool | None = ..., peer: dict[str, Any] | Any = ..., id: int = ..., reaction: dict[str, Any] | Any | None = ..., offset: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.togglePinnedToTop"], *, peer: dict[str, Any] | Any = ..., id: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.searchPosts"], *, hashtag: str | None = ..., area: dict[str, Any] | Any | None = ..., peer: dict[str, Any] | Any | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.createAlbum"], *, peer: dict[str, Any] | Any = ..., title: str = ..., stories: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.updateAlbum"], *, peer: dict[str, Any] | Any = ..., album_id: int = ..., title: str | None = ..., delete_stories: list[int] | None = ..., add_stories: list[int] | None = ..., order: list[int] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.reorderAlbums"], *, peer: dict[str, Any] | Any = ..., order: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.deleteAlbum"], *, peer: dict[str, Any] | Any = ..., album_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getAlbums"], *, peer: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.getAlbumStories"], *, peer: dict[str, Any] | Any = ..., album_id: int = ..., offset: int = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["stories.startLive"], *, pinned: bool | None = ..., noforwards: bool | None = ..., rtmp_stream: bool | None = ..., peer: dict[str, Any] | Any = ..., caption: str | None = ..., entities: list[dict[str, Any] | Any] | None = ..., privacy_rules: list[dict[str, Any] | Any] = ..., random_id: int = ..., messages_enabled: bool | None = ..., send_paid_messages_stars: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["premium.getBoostsList"], *, gifts: bool | None = ..., peer: dict[str, Any] | Any = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["premium.getMyBoosts"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["premium.applyBoost"], *, slots: list[int] | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["premium.getBoostsStatus"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["premium.getUserBoosts"], *, peer: dict[str, Any] | Any = ..., user_id: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.isEligibleToJoin"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.join"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.leave"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.updateSettings"], *, allow_international: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.getStatus"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.getSmsJob"], *, job_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["smsjobs.finishJob"], *, job_id: str = ..., error: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["fragment.getCollectibleInfo"], *, collectible: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.createTone"], *, display_author: bool | None = ..., emoji_id: int = ..., title: str = ..., prompt: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.updateTone"], *, tone: dict[str, Any] | Any = ..., display_author: bool | None = ..., emoji_id: int | None = ..., title: str | None = ..., prompt: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.saveTone"], *, tone: dict[str, Any] | Any = ..., unsave: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.deleteTone"], *, tone: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.getTone"], *, tone: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.getTones"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.getToneExample"], *, tone: dict[str, Any] | Any = ..., num: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["aicompose.setChatStyle"], *, peer: dict[str, Any] | Any = ..., style: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.create"], *, hidden: bool | None = ..., title: str = ..., about: str | None = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.togglePeerLink"], *, visible: bool | None = ..., hidden: bool | None = ..., deleted: bool | None = ..., community: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.getJoinedCommunities"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.toggleCommunityCollapsedInDialogs"], *, collapsed: bool | None = ..., community: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.getPeerLinkRequests"], *, community: dict[str, Any] | Any = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.togglePeerLinkRequestApproval"], *, reject: bool | None = ..., community: dict[str, Any] | Any = ..., peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.toggleAllPeerLinkRequestApproval"], *, reject: bool | None = ..., community: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.toggleParticipantBanned"], *, unban: bool | None = ..., community: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["communities.getParticipantJoinedChats"], *, community: dict[str, Any] | Any = ..., participant: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.sendMessage"], *, invert_media: bool | None = ..., welcome: bool | None = ..., anchor: bool | None = ..., noforwards: bool | None = ..., peer: dict[str, Any] | Any | None = ..., receiver_id: dict[str, Any] | Any = ..., query_id: int | None = ..., message: str = ..., entities: list[dict[str, Any] | Any] | None = ..., media: dict[str, Any] | Any | None = ..., reply_markup: dict[str, Any] | Any | None = ..., rich_message: dict[str, Any] | Any | None = ..., random_id: int = ..., reply_to: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.deleteMessage"], *, peer: dict[str, Any] | Any | None = ..., receiver_id: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.reportMessage"], *, peer: dict[str, Any] | Any = ..., id: int = ..., option: bytes = ..., message: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.getCallbackAnswer"], *, peer: dict[str, Any] | Any = ..., id: int = ..., data: bytes | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.editMessage"], *, invert_media: bool | None = ..., welcome: bool | None = ..., peer: dict[str, Any] | Any | None = ..., receiver_id: dict[str, Any] | Any = ..., id: int = ..., message: str | None = ..., media: dict[str, Any] | Any | None = ..., entities: list[dict[str, Any] | Any] | None = ..., reply_markup: dict[str, Any] | Any | None = ..., rich_message: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.deleteWelcomeMessage"], *, peer: dict[str, Any] | Any = ..., id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.deleteAllWelcomeMessages"], *, peer: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["ephemeral.getWelcomeMessages"], *, peer: dict[str, Any] | Any = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["toncenter.performApiRequest"], *, post: bool | None = ..., endpoint: str = ..., query: str | None = ..., payload: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["toncenter.getStreamingUrl"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getState"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getUserAddresses"], *, force: bool | None = ..., id: list[dict[str, Any] | Any] = ..., addresses: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getTransactions"], *, inbound: bool | None = ..., outbound: bool | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getTransactionsByIDs"], *, id: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getTransactionsByMsgHash"], *, msg_hash: list[str] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.exportSecretPhrase"], *, password: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.fetchEncryptedSecretPhrasePart"], *, token: str = ..., public_key: bytes = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.replaceWallet"], *, wallet: dict[str, Any] | Any = ..., password: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.disableBackup"], *, password: dict[str, Any] | Any | None = ..., new_public_key: bytes | None = ..., proof: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getBackupHolderDcs"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.enableBackup"], *, parts: list[bytes] = ..., new_public_key: bytes | None = ..., proof: dict[str, Any] | Any | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getProofChallenge"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.sendTransfer"], *, data_normal: bytes = ..., data_gasless: bytes | None = ..., user_id: dict[str, Any] | Any = ..., random_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getGaslessInfo"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getExistingWaltBalance"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getNfts"], *, offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectCreateSession"], *, dapp_client_id: str = ..., manifest_url: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectRegisterKey"], *, session_id: int = ..., client_id: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectSubmitConnectResult"], *, error: bool | None = ..., session_id: int = ..., challenge_answer: bytes = ..., body: bytes = ..., trace_id: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectGetPending"], *, dapp_client_id: str | None = ..., session_id: int | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectClaimRequest"], *, declined: bool | None = ..., session_id: int = ..., msg_id: int = ..., app_request_id: str = ..., challenge_answer: bytes | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectSubmitResponse"], *, session_id: int = ..., msg_id: int = ..., body: bytes = ..., trace_id: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectNextEventId"], *, session_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectCloseSession"], *, session_id: int = ..., body: bytes | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.tonConnectGetSessions"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.setCardStickers"], *, stickers: list[dict[str, Any] | Any] = ..., bg_nft_address: str | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.getStakingInfo"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.stake"], *, stake_all: bool | None = ..., amount: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["wallet.unstake"], *, withdraw_all: bool | None = ..., amount: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getFeed"], *, offset_to_max_read: bool | None = ..., filter_id: int = ..., settings: dict[str, Any] | Any | None = ..., offset_position: dict[str, Any] | Any | None = ..., add_offset: int = ..., limit: int = ..., max_position: dict[str, Any] | Any | None = ..., min_position: dict[str, Any] | Any | None = ..., hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.readFeed"], *, filter_id: int = ..., max_position: dict[str, Any] | Any = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getForYou"], *, refresh: bool | None = ..., query: str | None = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getInterestCategories"], *, hash: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.setInterestCategories"], *, category_ids: list[int] = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.likePost"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.dislikePost"], *, peer: dict[str, Any] | Any = ..., msg_id: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getSponsoredMessages"], *, for_you: bool | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getSettings"]) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.setSelectedTab"], *, open_added: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.setExpandedView"], *, expanded_view: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.setForYouSettings"], *, translate_to_lang: str | None = ..., do_not_translate_langs: list[str] | None = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.translatePosts"], *, posts: list[dict[str, Any] | Any] = ..., to_lang: str = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.getHiddenChannels"], *, query: str | None = ..., offset: str = ..., limit: int = ...) -> Any: ...
    @overload
    async def invoke(self, method: Literal["feed.setChannelHidden"], *, channel: dict[str, Any] | Any = ..., hidden: bool = ...) -> Any: ...
    @overload
    async def invoke(self, method: str, **params: Any) -> Any: ...
