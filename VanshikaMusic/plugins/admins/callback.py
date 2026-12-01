# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 Developed & Maintained by: Rohan (https://github.com/Mysteriousbots)
# 📅 Copyright © 2026 – All Rights Reserved
# -----------------------------------------------

import asyncio
import inspect
import os
import random

from pyrogram import filters
from pyrogram.enums import ButtonStyle
from pyrogram.handlers import MessageHandler
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from VanshikaMusic import LOGGER, YouTube, app
from VanshikaMusic.core.call import (
    Vanshika,
    _cache_download,
    _cache_upload_bg,
    _is_autoplay_enabled,
    _record_history,
    _safe_gen_thumb,
    is_autoplay_busy,
)
from VanshikaMusic.misc import SUDOERS, db
from VanshikaMusic.utils.database import (
    get_active_chats,
    get_lang,
    get_upvote_count,
    is_active_chat,
    is_music_playing,
    is_nonadmin_chat,
    music_off,
    music_on,
    set_loop,
)
from VanshikaMusic.utils.decorators.language import languageCB
from VanshikaMusic.utils.formatters import seconds_to_min
from VanshikaMusic.utils.inline import close_markup, stream_markup, stream_markup_timer
from VanshikaMusic.utils.inline.play import AUTOPLAY_CACHE
from VanshikaMusic.utils.stream.autoclear import auto_clean
from config import (
    BANNED_USERS,
    SOUNCLOUD_IMG_URL,
    STREAM_IMG_URL,
    TELEGRAM_AUDIO_URL,
    TELEGRAM_VIDEO_URL,
    adminlist,
    confirmer,
    votemode,
)
from strings import get_string

checker = {}
upvoters = {}


async def _safe_edit_cb(CallbackQuery, text, reply_markup=None):
    try:
        await CallbackQuery.edit_message_text(text, reply_markup=reply_markup)
    except Exception:
        try:
            await CallbackQuery.edit_message_caption(text, reply_markup=reply_markup)
        except Exception:
            pass


@app.on_callback_query(filters.regex(r"^PlayNow\|") & ~BANNED_USERS)
@languageCB
async def play_now_queue_cb(client, CallbackQuery, _):
    parts = CallbackQuery.data.strip().split("|")
    if len(parts) < 3:
        return await CallbackQuery.answer()
    chat_id = int(parts[1])
    qid = parts[2]

    if not await is_active_chat(chat_id):
        return await CallbackQuery.answer(_["general_5"], show_alert=True)
    if is_autoplay_busy(chat_id):
        return await CallbackQuery.answer("ʟᴏᴀᴅɪɴɢ ɴᴇxᴛ ᴛʀᴀᴄᴋ...", show_alert=False)

    is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
    if not is_non_admin and CallbackQuery.from_user.id not in SUDOERS:
        admins = adminlist.get(CallbackQuery.message.chat.id)
        if not admins:
            return await CallbackQuery.answer(_["admin_13"], show_alert=True)
        if CallbackQuery.from_user.id not in admins:
            return await CallbackQuery.answer(_["admin_14"], show_alert=True)

    check = db.get(chat_id)
    if not check or len(check) < 2:
        return await CallbackQuery.answer(
            "ᴛʀᴀᴄᴋ ᴀʟʀᴇᴀᴅʏ ᴘʟᴀʏᴇᴅ ᴏʀ ʀᴇᴍᴏᴠᴇᴅ.", show_alert=True
        )

    target_idx = None
    for i in range(1, len(check)):
        if str(check[i].get("qid", "")) == str(qid):
            target_idx = i
            break
    if target_idx is None:
        return await CallbackQuery.answer(
            "ᴛʀᴀᴄᴋ ᴀʟʀᴇᴀᴅʏ ᴘʟᴀʏᴇᴅ ᴏʀ ʀᴇᴍᴏᴠᴇᴅ.", show_alert=True
        )

    try:
        await CallbackQuery.answer("ᴘʟᴀʏɪɴɢ ɴᴏᴡ...", show_alert=False)
    except Exception:
        pass

    target = check.pop(target_idx)
    current = check.pop(0)
    if current:
        _record_history(chat_id, current.get("vidid", ""), current.get("title", ""))
        try:
            await auto_clean(current)
        except Exception:
            pass

    check.insert(0, target)
    queued = target["file"]
    title = (target["title"]).title()
    user = target["by"]
    duration = target["dur"]
    streamtype = target["streamtype"]
    videoid = target["vidid"]
    status = True if str(streamtype) == "video" else None
    db[chat_id][0]["played"] = 0

    mention = CallbackQuery.from_user.mention
    done_txt = (
        '<emoji id="5926907555396718571">🔥</emoji> <b>ᴘʟᴀʏᴇᴅ ɴᴏᴡ</b>\n'
        f"<b>├ ᴛʀᴀᴄᴋ :</b> {title[:27]}\n"
        f"<b>└ ʙʏ :</b> {mention}"
    )

    if "live_" in queued:
        n, link = await YouTube.video(videoid, True)
        if n == 0:
            return await CallbackQuery.message.reply_text(_["admin_7"].format(title))
        try:
            await Vanshika.skip_stream(chat_id, link, video=status)
        except Exception:
            return await CallbackQuery.message.reply_text(_["call_6"])
        img = await _safe_gen_thumb(videoid)
        button = stream_markup(_, chat_id)
        cap = _["stream_1"].format(
            f"https://t.me/{app.username}?start=info_{videoid}",
            title[:23],
            duration,
            user,
        )
        run = await CallbackQuery.message.reply_photo(
            photo=img, caption=cap, reply_markup=InlineKeyboardMarkup(button)
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "tg"
    elif "vid_" in queued:
        mystic = await CallbackQuery.message.reply_text(_["call_7"])
        from_cache = False
        file_path = await _cache_download(videoid, video=bool(status))
        if file_path:
            from_cache = True
        else:
            try:
                file_path, direct = await YouTube.download(
                    videoid, mystic, videoid=True, video=status
                )
            except Exception:
                return await mystic.edit_text(_["call_6"])
        if not file_path:
            return await mystic.edit_text(_["call_6"])
        db[chat_id][0]["file"] = file_path
        try:
            await Vanshika.skip_stream(chat_id, file_path, video=status)
        except Exception:
            return await mystic.edit_text(_["call_6"])
        asyncio.create_task(Vanshika.register_manual_track(chat_id, videoid, title))
        if not from_cache and os.path.isfile(str(file_path)):
            asyncio.create_task(
                _cache_upload_bg(videoid, file_path, title, duration, bool(status))
            )
        img = await _safe_gen_thumb(videoid)
        button = stream_markup(_, chat_id)
        try:
            await mystic.delete()
        except Exception:
            pass
        cap = _["stream_1"].format(
            f"https://t.me/{app.username}?start=info_{videoid}",
            title[:23],
            duration,
            user,
        )
        try:
            run = await CallbackQuery.message.reply_photo(
                photo=img, caption=cap, reply_markup=InlineKeyboardMarkup(button)
            )
        except Exception:
            run = await CallbackQuery.message.reply_photo(
                photo=STREAM_IMG_URL,
                caption=cap,
                reply_markup=InlineKeyboardMarkup(button),
            )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "stream"
    elif "index_" in queued:
        try:
            await Vanshika.skip_stream(chat_id, videoid, video=status)
        except Exception:
            return await CallbackQuery.message.reply_text(_["call_6"])
        button = stream_markup(_, chat_id)
        run = await CallbackQuery.message.reply_photo(
            photo=STREAM_IMG_URL,
            caption=_["stream_2"].format(user),
            reply_markup=InlineKeyboardMarkup(button),
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = "tg"
    else:
        try:
            await Vanshika.skip_stream(chat_id, queued, video=status)
        except Exception:
            return await CallbackQuery.message.reply_text(_["call_6"])
        asyncio.create_task(Vanshika.register_manual_track(chat_id, videoid, title))
        button = stream_markup(_, chat_id)
        if videoid == "telegram":
            photo = (
                TELEGRAM_AUDIO_URL
                if str(streamtype) == "audio"
                else TELEGRAM_VIDEO_URL
            )
            cap = _["stream_1"].format(
                config.SUPPORT_GROUP, title[:23], duration, user
            )
            markup_type = "tg"
        elif videoid == "soundcloud":
            photo = SOUNCLOUD_IMG_URL
            cap = _["stream_1"].format(
                config.SUPPORT_GROUP, title[:23], duration, user
            )
            markup_type = "tg"
        else:
            photo = await _safe_gen_thumb(videoid)
            cap = _["stream_1"].format(
                f"https://t.me/{app.username}?start=info_{videoid}",
                title[:23],
                duration,
                user,
            )
            markup_type = "stream"
        run = await CallbackQuery.message.reply_photo(
            photo=photo, caption=cap, reply_markup=InlineKeyboardMarkup(button)
        )
        db[chat_id][0]["mystic"] = run
        db[chat_id][0]["markup"] = markup_type

    await _safe_edit_cb(CallbackQuery, done_txt, reply_markup=close_markup(_))


@app.on_callback_query(filters.regex("ADMIN") & ~BANNED_USERS)
@languageCB
async def del_back_playlist(client, CallbackQuery, _):
    callback_data = CallbackQuery.data.strip()
    callback_request = callback_data.split(None, 1)[1]
    command, chat = callback_request.split("|")
    if "_" in str(chat):
        bet = chat.split("_")
        chat = bet[0]
        counter = bet[1]
    chat_id = int(chat)
    if not await is_active_chat(chat_id):
        return await CallbackQuery.answer(_["general_5"], show_alert=True)
    mention = CallbackQuery.from_user.mention
    if command == "UpVote":
        if chat_id not in votemode:
            votemode[chat_id] = {}
        if chat_id not in upvoters:
            upvoters[chat_id] = {}

        voters = (upvoters[chat_id]).get(CallbackQuery.message.id)
        if not voters:
            upvoters[chat_id][CallbackQuery.message.id] = []

        vote = (votemode[chat_id]).get(CallbackQuery.message.id)
        if not vote:
            votemode[chat_id][CallbackQuery.message.id] = 0

        if CallbackQuery.from_user.id in upvoters[chat_id][CallbackQuery.message.id]:
            (upvoters[chat_id][CallbackQuery.message.id]).remove(
                CallbackQuery.from_user.id
            )
            votemode[chat_id][CallbackQuery.message.id] -= 1
        else:
            (upvoters[chat_id][CallbackQuery.message.id]).append(
                CallbackQuery.from_user.id
            )
            votemode[chat_id][CallbackQuery.message.id] += 1
        upvote = await get_upvote_count(chat_id)
        get_upvotes = int(votemode[chat_id][CallbackQuery.message.id])
        if get_upvotes >= upvote:
            votemode[chat_id][CallbackQuery.message.id] = upvote
            try:
                exists = confirmer[chat_id][CallbackQuery.message.id]
                current = db[chat_id][0]
            except:
                return await CallbackQuery.edit_message_text("ғᴀɪʟᴇᴅ.")
            try:
                if current["vidid"] != exists["vidid"]:
                    return await CallbackQuery.edit_message_text(_["admin_35"])
                if current["file"] != exists["file"]:
                    return await CallbackQuery.edit_message_text(_["admin_35"])
            except:
                return await CallbackQuery.edit_message_text(_["admin_36"])
            try:
                await CallbackQuery.edit_message_text(_["admin_37"].format(upvote))
            except:
                pass
            command = counter
            mention = "ᴜᴘᴠᴏᴛᴇs"
        else:
            if (
                CallbackQuery.from_user.id
                in upvoters[chat_id][CallbackQuery.message.id]
            ):
                await CallbackQuery.answer(_["admin_38"], show_alert=True)
            else:
                await CallbackQuery.answer(_["admin_39"], show_alert=True)
            upl = InlineKeyboardMarkup(
                [
                    [
                        
