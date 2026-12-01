# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 𝗠𝗔𝗗𝗘 𝗕𝗬 𝗠𝗬𝗦𝗧𝗘𝗥𝗜𝗢𝗨𝗦 𝗕𝗢𝗧 & 𝗥𝗢𝗡𝗔𝗞
# 🔗 GitHub: https://github.com/Mysteriousbots
# 📅 Copyright © 2026 – All Rights Reserved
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

CREDIT_LINE = "𝗠𝗔𝗗𝗘 𝗕𝗬 𝗠𝗬𝗦𝗧𝗘𝗥𝗜𝗢𝗨𝗦 𝗕𝗢𝗧𝗦 & 𝗥𝗢𝗡𝗔𝗞"
GITHUB_URL = "https://github.com/Mysteriousbots"
REPO_URL = "https://github.com/Mysteriousbots/VANSHIKA_MUSIC"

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
                    url=REPO_URL,
                    style=random.choice(_COLORS),
                ),
                _boot_btn(
                    text="ᴍʏsᴛᴇʀɪᴏᴜs ʙᴏᴛs",
                    eid="5116116063188157350",
                    url=GITHUB_URL,
                    style=random.choice(_COLORS),
                ),
            ]
        ]
    )


class Vanshika(Client):
    def __init__(self):
        LOGGER(__name__).info(f"Starting Bot... | {CREDIT_LINE}")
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
            f"<b>{self.mention} ɪs ɴᴏᴡ ᴏɴʟɪɴᴇ</b>\n\n"
            '<emoji id="5172834782823842584">✨</emoji> '
            f"<b>ɪᴅ :</b> <code>{self.id}</code>\n"
            '<emoji id="5084613633418199991">🦋</emoji> '
            f"<b>ɴᴀᴍᴇ :</b> {self.name}\n"
            '<emoji id="5116380246626534280">🛸</emoji> '
            f"<b>ᴜsᴇʀɴᴀᴍᴇ :</b> @{self.username}\n\n"
            '<emoji id="5116116063188157350">🥷</emoji> '
            f'<a href="{GITHUB_URL}"><b>{CREDIT_LINE}</b></a>'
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
            f"  {CREDIT_LINE}\n"
            f"  Bot Started : {self.name} (@{self.username})\n"
            f"  Repository  : {REPO_URL}\n"
            "=================================================="
        )

    async def stop(self):
        await super().stop()
