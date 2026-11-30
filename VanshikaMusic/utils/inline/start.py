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

import inspect
import random

from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton

import config
from VanshikaMusic import app

COLOR_STYLES = [
    ButtonStyle.PRIMARY,
    ButtonStyle.SUCCESS,
    ButtonStyle.DANGER,
    ButtonStyle.DEFAULT,
]

_SUPPORTS_ICON = (
    "icon_custom_emoji_id" in inspect.signature(InlineKeyboardButton.__init__).parameters
)


def auto_color():
    return random.choice(COLOR_STYLES)


def _btn(text, emoji_id=None, **kwargs):
    if _SUPPORTS_ICON and emoji_id:
        kwargs["icon_custom_emoji_id"] = str(emoji_id)
    return InlineKeyboardButton(text=text, **kwargs)


def _source_url():
    repo = getattr(config, "UPSTREAM_REPO", "") or ""
    if isinstance(repo, str) and repo.startswith(("http://", "https://")):
        return repo
    return config.SUPPORT_CHANNEL


def start_panel(_):
    buttons = [
        [
            _btn(
                text=_["S_B_1"],
                emoji_id="6172341958288086900",
                url=f"https://t.me/{app.username}?startgroup=true",
                style=auto_color(),
            ),
            _btn(
                text=_["S_B_2"],
                emoji_id="5463298868387012237",
                url=config.SUPPORT_GROUP,
                style=auto_color(),
            ),
        ],
    ]
    return buttons


def private_panel(_):
    buttons = [
        [
            _btn(
                text=_["S_B_3"],
                emoji_id="6172341958288086900",
                url=f"https://t.me/{app.username}?startgroup=true",
                style=auto_color(),
            )
        ],
        [
            _btn(
                text=_["S_B_5"],
                emoji_id="6041685260687642937",
                user_id=config.OWNER_ID,
                style=auto_color(),
            ),
            _btn(
                text=_["S_B_2"],
                emoji_id="5463298868387012237",
                url=config.SUPPORT_GROUP,
                style=auto_color(),
            ),
        ],
        [
            _btn(
                text=_["S_B_6"],
                emoji_id="5258079378159453410",
                url=config.SUPPORT_CHANNEL,
                style=auto_color(),
            ),
            _btn(
                text=_["S_B_7"],
                emoji_id="5258332798409783582",
                url=_source_url(),
                style=auto_color(),
            ),
        ],
        [
            _btn(
                text=_["S_B_4"],
                emoji_id="5222108309795908493",
                callback_data="settings_back_helper",
                style=auto_color(),
            )
        ],
    ]
    return buttons
