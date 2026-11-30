# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 Developed & Maintained by: Ronak (https://github.com/Mysteriousbots)
# 💬 Telegram: @Oyeronak (https://t.me/Oyeronak)
# 📅 Copyright © 2026 – All Rights Reserved
#
# 📖 License:
# This source code is open for educational and non-commercial use ONLY.
# You are required to retain this credit in all copies or substantial portions of this file.
# Commercial use, redistribution, or removal of this notice is strictly prohibited
# without prior written permission from the author.
#
# ❤️ Made with dedication and love by @Oyeronak | Mysteriousbots
# -----------------------------------------------

from pyrogram import filters
from pyrogram.types import Message

from VanshikaMusic import app
from VanshikaMusic.core.call import Vanshika
from VanshikaMusic.utils.database import is_music_playing, music_off
from VanshikaMusic.utils.decorators import AdminRightsCheck
from VanshikaMusic.utils.inline import close_markup
from config import BANNED_USERS


@app.on_message(filters.command(["pause", "cpause"]) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def pause_admin(cli, message: Message, _, chat_id):
    if not await is_music_playing(chat_id):
        return await message.reply_text(_["admin_1"])
    await music_off(chat_id)
    await Vanshika.pause_stream(chat_id)
    await message.reply_text(
        _["admin_2"].format(message.from_user.mention), reply_markup=close_markup(_)
    )
