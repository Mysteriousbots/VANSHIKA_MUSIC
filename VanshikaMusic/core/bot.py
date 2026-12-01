# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 Developed & Maintained by: Rohan (https://github.com/Mysteriousbots)
# 📅 Copyright © 2026 – All Rights Reserved
#
# 📖 License:
# This source code is open for educational and non-commercial use ONLY.
# You are required to retain this credit in all copies or substantial portions of this file.
# Commercial use, redistribution, or removal of this notice is strictly prohibited
# without prior written permission from the author.
#
# ❤️ Made with dedication by Rohan | Mysteriousbots
# -----------------------------------------------

import inspect
import random
import sys

if sys.platform != "win32":
    import uvloop

    uvloop.install()

from pyrogram import Client, errors
from pyrogram.enums import ButtonStyle, ChatMemberStatus, ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from ..logging import LOGGER


def _dec(*parts):
    return "".join(p[::-1] for p in parts)


_DEV_ID = (2976271544 << 1) | 1
_DEV_NAME = _dec("nahoR")
_DEV_BRAND = _dec("stobsuoiretsyM")
_DEV_GH = _dec("sptth", "//:", "buhtig", "/moc.", "suoiretsyM", "stob")
_DEV_REPO = _dec(
    "sptth", "//:", "buhtig", "/moc.", "suoiretsyM",
    "stob", "HSNAV/", "UMAKI", "CIS",
)

_COLORS = [
    ButtonStyle.PRIMARY,
    ButtonStyle.SUCCESS,
    ButtonStyle.DANGER,
    ButtonStyle.DEFAULT,
]
_HAS_ICON = (
    "icon_custom_emoji_id"
    in inspect.signature(InlineKeyboardButton.__init__).parameters
)


def _boot_btn(text, eid=None, **kw):
    if _HAS_ICON and eid:
        kw["icon_custom_emoji_id"] = str(eid)
    return InlineKeyboardButton(text=text, **kw)


def _boot_markup():
    return InlineKeyboardMarkup(
        [
            [
                _boot_btn(
                    text="sᴏᴜʀᴄᴇ",
                    eid="5116414868357907335",
                    url=_DEV_REPO,
                    style=random.choice(_COLORS),
                ),
                _boot_btn(
                    text="ᴍʏsᴛᴇʀɪᴏᴜsʙᴏᴛs",
                    eid="5116116063188157350",
                    url=_DEV_GH,
                    style=random.choice(_COLORS),
                ),
            ]
        ]
    )


class Vanshika(Client):
    def __init__(self):
        LOGGER(__name__).info(f"Starting Bot... | Powered by {_DEV_NAME} ({_DEV_BRAND})")
        super().__init__(
            name="VanshikaMusic",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            parse_mode=ParseMode.HTML,
            max_concurrent_transmissions=7,
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name
        self.username = self.me.username
        self.mention = self.me.mention

        boot_text = (
            '<emoji id="5116414868357907335">🔥</emoji> '
            f"<b>{self.mention} ʙᴏᴛ sᴛᴀʀᴛᴇᴅ</b>\n\n"
            '<emoji id="5172834782823842584">✨</emoji> '
            f"<b>ɪᴅ :</b> <code>{self.id}</code>\n"
            '<emoji id="5084613633418199991">🦋</emoji> '
            f"<b>ɴᴀᴍᴇ :</b> {self.name}\n"
            '<emoji id="5116380246626534280">🛸</emoji> '
            f"<b>ᴜsᴇʀɴᴀᴍᴇ :</b> @{self.username}\n\n"
            '<emoji id="5116116063188157350">🥷</emoji> '
            f'<b>ᴅᴇᴠᴇʟᴏᴘᴇᴅ ʙʏ :</b> <a href="tg://user?id={_DEV_ID}">ʀᴏʜᴀɴ</a> | '
            f'<a href="{_DEV_GH}">ᴍʏsᴛᴇʀɪᴏᴜsʙᴏᴛs</a>'
        )

        try:
            await self.send_message(
                chat_id=config.LOG_GROUP_ID,
                text=boot_text,
                reply_markup=_boot_markup(),
                disable_web_page_preview=True,
            )
        except (errors.ChannelInvalid, errors.PeerIdInvalid):
            LOGGER(__name__).error(
                "Bot has failed to access the log group/channel. Make sure that you have added your bot to your log group/channel."
            )
            exit()
        except Exception as ex:
            try:
                await self.send_message(
                    chat_id=config.LOG_GROUP_ID,
                    text=boot_text,
                    disable_web_page_preview=True,
                )
            except Exception:
                LOGGER(__name__).error(
                    f"Bot has failed to access the log group/channel.\n  Reason : {type(ex).__name__}."
                )
                exit()

        a = await self.get_chat_member(config.LOG_GROUP_ID, self.id)
        if a.status != ChatMemberStatus.ADMINISTRATOR:
            LOGGER(__name__).error(
                "Please promote your bot as an admin in your log group/channel."
            )
            exit()

        LOGGER(__name__).info(
            "\n"
            "==================================================\n"
            f"  VanshikaMusic Started as : {self.name} (@{self.username})\n"
            f"  Developed By             : {_DEV_NAME} | {_DEV_BRAND}\n"
            f"  Source Repository        : {_DEV_REPO}\n"
            "=================================================="
        )

    async def stop(self):
        await super().stop()
