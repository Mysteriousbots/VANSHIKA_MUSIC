# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 Developed & Maintained by: Rohan (https://github.com/Mysteriousbots)
# 📅 Copyright © 2026 – All Rights Reserved
# -----------------------------------------------

import asyncio
import inspect

from pyrogram import filters
from pyrogram.enums import ButtonStyle, ChatMemberStatus
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from VanshikaMusic import LOGGER, app
from VanshikaMusic.core.call import Vanshika
from VanshikaMusic.core.mongo import mongodb
from VanshikaMusic.misc import SUDOERS, db
from VanshikaMusic.utils.database import get_active_chats, group_assistant
from config import BANNED_USERS

vclog_db = mongodb.vclogger

_VC_MEMBERS = {}
_USER_MENTION_CACHE = {}

_HAS_ICON = (
    "icon_custom_emoji_id"
    in inspect.signature(InlineKeyboardButton.__init__).parameters
)


def _btn(text, eid=None, **kw):
    if _HAS_ICON and eid:
        kw["icon_custom_emoji_id"] = str(eid)
    return InlineKeyboardButton(text=text, **kw)


async def is_vclog_enabled(chat_id: int) -> bool:
    try:
        doc = await vclog_db.find_one({"chat_id": int(chat_id)})
        if doc is None:
            return True
        return bool(doc.get("enabled", True))
    except Exception:
        return True


async def set_vclog_enabled(chat_id: int, enabled: bool):
    await vclog_db.update_one(
        {"chat_id": int(chat_id)},
        {"$set": {"enabled": bool(enabled)}},
        upsert=True,
    )


async def _is_admin(chat_id: int, user_id: int) -> bool:
    if user_id in SUDOERS:
        return True
    try:
        member = await app.get_chat_member(chat_id, user_id)
        return member.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER)
    except Exception:
        return False


def _vclog_text(mode: bool) -> str:
    status = "ᴇɴᴀʙʟᴇᴅ" if mode else "ᴅɪsᴀʙʟᴇᴅ"
    return (
        '<blockquote><emoji id="6152351737383493164">🎧</emoji> '
        "<b>ᴠᴄ ʟᴏɢɢᴇʀ</b>\n\n"
        "sᴇɴᴅs ᴀ ᴄʟᴇᴀɴ ᴘʀᴇᴍɪᴜᴍ ᴀʟᴇʀᴛ ᴡʜᴇɴ sᴏᴍᴇᴏɴᴇ ᴊᴏɪɴs ᴏʀ ʟᴇᴀᴠᴇs ᴛʜᴇ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ.\n\n"
        f"<b>• sᴛᴀᴛᴜs :</b> <code>{status}</code></blockquote>"
    )


def _vclog_markup(chat_id: int, mode: bool) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                _btn(
                    text="ᴠᴄ ʟᴏɢɢᴇʀ : ᴏɴ" if mode else "ᴠᴄ ʟᴏɢɢᴇʀ : ᴏꜰꜰ",
                    eid="5222108309795908493" if mode else "5377377257356537351",
                    callback_data=f"vclog_toggle|{chat_id}",
                    style=ButtonStyle.SUCCESS if mode else ButtonStyle.DANGER,
                )
            ],
            [
                _btn(
                    text="ᴄʟᴏsᴇ",
                    eid="5397982951369622729",
                    callback_data="close",
                    style=ButtonStyle.DEFAULT,
                )
            ],
        ]
    )


async def _auto_delete(msg: Message, delay: int = 8):
    await asyncio.sleep(delay)
    try:
        await msg.delete()
    except Exception:
        pass


async def _get_mention(user_id: int) -> str:
    uid = int(user_id)
    if uid in _USER_MENTION_CACHE:
        return _USER_MENTION_CACHE[uid]
    try:
        user = await app.get_users(uid)
        mention = user.mention
    except Exception:
        mention = f'<a href="tg://user?id={uid}">ᴜsᴇʀ</a>'
    if len(_USER_MENTION_CACHE) > 500:
        _USER_MENTION_CACHE.clear()
    _USER_MENTION_CACHE[uid] = mention
    return mention


def _get_skip_ids() -> set:
    skip = set()
    if getattr(app, "id", None):
        skip.add(int(app.id))
    for attr in ("userbot1", "userbot2", "userbot3", "userbot4", "userbot5"):
        ub = getattr(Vanshika, attr, None)
        me = getattr(ub, "me", None)
        if me and getattr(me, "id", None):
            skip.add(int(me.id))
    return skip


@app.on_message(filters.command(["vclogger", "vclog"]) & filters.group & ~BANNED_USERS)
async def vclogger_cmd(client, message: Message):
    if not message.from_user or not await _is_admin(message.chat.id, message.from_user.id):
        return await message.reply_text(
            '<blockquote><emoji id="5386534612962915793">🥷</emoji> '
            "<b>ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴄʜᴀɴɢᴇ ᴠᴄ ʟᴏɢɢᴇʀ.</b></blockquote>"
        )

    chat_id = message.chat.id
    if len(message.command) >= 2:
        arg = message.command[1].strip().lower()
        if arg in ("on", "enable"):
            await set_vclog_enabled(chat_id, True)
            return await message.reply_text(
                _vclog_text(True), reply_markup=_vclog_markup(chat_id, True)
            )
        if arg in ("off", "disable"):
            await set_vclog_enabled(chat_id, False)
            return await message.reply_text(
                _vclog_text(False), reply_markup=_vclog_markup(chat_id, False)
            )

    mode = await is_vclog_enabled(chat_id)
    await message.reply_text(
        _vclog_text(mode), reply_markup=_vclog_markup(chat_id, mode)
    )


@app.on_callback_query(filters.regex(r"^vclog_toggle\|") & ~BANNED_USERS)
async def vclog_toggle_cb(client, CallbackQuery: CallbackQuery):
    chat_id = int(CallbackQuery.data.split("|")[1])
    if not CallbackQuery.from_user or not await _is_admin(
        chat_id, CallbackQuery.from_user.id
    ):
        return await CallbackQuery.answer(
            "ᴏɴʟʏ ᴀᴅᴍɪɴs ᴄᴀɴ ᴛᴏɢɢʟᴇ ᴠᴄ ʟᴏɢɢᴇʀ!", show_alert=True
        )

    mode = await is_vclog_enabled(chat_id)
    new_mode = not mode
    await set_vclog_enabled(chat_id, new_mode)
    await CallbackQuery.answer(
        "ᴠᴄ ʟᴏɢɢᴇʀ : ᴏɴ" if new_mode else "ᴠᴄ ʟᴏɢɢᴇʀ : ᴏꜰꜰ", show_alert=False
    )
    try:
        await CallbackQuery.message.edit_text(
            _vclog_text(new_mode), reply_markup=_vclog_markup(chat_id, new_mode)
        )
    except Exception:
        pass


@app.on_message(filters.video_chat_started & filters.group)
async def vc_started_handler(client, message: Message):
    if not await is_vclog_enabled(message.chat.id):
        return
    try:
        msg = await message.reply_text(
            '<blockquote><emoji id="5258500422393415126">🎤</emoji> '
            "<b>ᴠᴏɪᴄᴇ ᴄʜᴀᴛ sᴛᴀʀᴛᴇᴅ</b></blockquote>"
        )
        asyncio.create_task(_auto_delete(msg, 8))
    except Exception:
        pass


@app.on_message(filters.video_chat_ended & filters.group)
async def vc_ended_handler(client, message: Message):
    _VC_MEMBERS.pop(message.chat.id, None)
    if not await is_vclog_enabled(message.chat.id):
        return
    try:
        msg = await message.reply_text(
            '<blockquote><emoji id="5377377257356537351">🌙</emoji> '
            "<b>ᴠᴏɪᴄᴇ ᴄʜᴀᴛ ᴇɴᴅᴇᴅ</b></blockquote>"
        )
        asyncio.create_task(_auto_delete(msg, 8))
    except Exception:
        pass


@app.on_message(filters.video_chat_members_invited & filters.group)
async def vc_invited_handler(client, message: Message):
    if not await is_vclog_enabled(message.chat.id):
        return
    if not message.video_chat_members_invited:
        return
    users = message.video_chat_members_invited.users or []
    if not users:
        return
    inviter = message.from_user.mention if message.from_user else "ᴀᴅᴍɪɴ"
    invited = ", ".join(u.mention for u in users[:5])
    try:
        msg = await message.reply_text(
            '<blockquote><emoji id="5463298868387012237">🫂</emoji> '
            f"<b>{inviter} ɪɴᴠɪᴛᴇᴅ {invited} ᴛᴏ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ.</b></blockquote>"
        )
        asyncio.create_task(_auto_delete(msg, 8))
    except Exception:
        pass


async def _vc_participant_watcher():
    while not await asyncio.sleep(4):
        try:
            active_chats = set(await get_active_chats())
            for stale in list(_VC_MEMBERS.keys()):
                if stale not in active_chats:
                    _VC_MEMBERS.pop(stale, None)

            if not active_chats:
                continue

            skip_ids = _get_skip_ids()

            for chat_id in list(active_chats):
                try:
                    playing = db.get(chat_id)
                    target_chat = (
                        playing[0].get("chat_id", chat_id)
                        if playing and isinstance(playing[0], dict)
                        else chat_id
                    )
                    if not await is_vclog_enabled(target_chat):
                        continue

                    assistant = await group_assistant(Vanshika, chat_id)
                    participants = await assistant.get_participants(chat_id)
                    current_ids = {
                        int(p.user_id)
                        for p in (participants or [])
                        if getattr(p, "user_id", None)
                        and int(p.user_id) not in skip_ids
                    }

                    if chat_id not in _VC_MEMBERS:
                        _VC_MEMBERS[chat_id] = current_ids
                        continue

                    prev_ids = _VC_MEMBERS[chat_id]
                    joined = current_ids - prev_ids
                    left = prev_ids - current_ids
                    _VC_MEMBERS[chat_id] = current_ids

                    for uid in list(joined)[:3]:
                        mention = await _get_mention(uid)
                        try:
                            sent = await app.send_message(
                                target_chat,
                                '<blockquote><emoji id="6152351737383493164">🎧</emoji> '
                                f"<b>{mention} ᴊᴏɪɴᴇᴅ ᴛʜᴇ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ.</b></blockquote>",
                            )
                            asyncio.create_task(_auto_delete(sent, 8))
                        except Exception:
                            pass

                    for uid in list(left)[:3]:
                        mention = await _get_mention(uid)
                        try:
                            sent = await app.send_message(
                                target_chat,
                                '<blockquote><emoji id="5377377257356537351">🌙</emoji> '
                                f"<b>{mention} ʟᴇꜰᴛ ᴛʜᴇ ᴠᴏɪᴄᴇ ᴄʜᴀᴛ.</b></blockquote>",
                            )
                            asyncio.create_task(_auto_delete(sent, 8))
                        except Exception:
                            pass
                except Exception:
                    continue
        except Exception as e:
            LOGGER(__name__).warning(f"VC logger watcher error: {e}")


asyncio.create_task(_vc_participant_watcher())
