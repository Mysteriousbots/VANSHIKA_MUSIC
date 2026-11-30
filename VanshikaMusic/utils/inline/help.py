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
from typing import Union

from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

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


def help_pannel(_, START: Union[bool, int] = None):
    first = [
        _btn(
            text=_["CLOSE_BUTTON"],
            emoji_id="5397982951369622729",
            callback_data="close",
            style=ButtonStyle.DANGER,
        )
    ]
    second = [
        _btn(
            text=_["BACK_BUTTON"],
            emoji_id="5890925363067886150",
            callback_data="settingsback_helper",
            style=auto_color(),
        ),
    ]
    mark = second if START else first
    upl = InlineKeyboardMarkup(
        [
            [
                _btn(
                    text=_["H_B_1"],
                    emoji_id="5386534612962915793",
                    callback_data="help_callback hb1",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_2"],
                    emoji_id="6032608126480421344",
                    callback_data="help_callback hb2",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_3"],
                    emoji_id="5258079378159453410",
                    callback_data="help_callback hb3",
                    style=auto_color(),
                ),
            ],
            [
                _btn(
                    text=_["H_B_4"],
                    emoji_id="5397982951369622729",
                    callback_data="help_callback hb4",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_5"],
                    emoji_id="5335005820138564214",
                    callback_data="help_callback hb5",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_6"],
                    emoji_id="5258500422393415126",
                    callback_data="help_callback hb6",
                    style=auto_color(),
                ),
            ],
            [
                _btn(
                    text=_["H_B_7"],
                    emoji_id="5341357711697134290",
                    callback_data="help_callback hb7",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_8"],
                    emoji_id="5936088245560419529",
                    callback_data="help_callback hb8",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_9"],
                    emoji_id="5246734896356936944",
                    callback_data="help_callback hb9",
                    style=auto_color(),
                ),
            ],
            [
                _btn(
                    text=_["H_B_10"],
                    emoji_id="5258332798409783582",
                    callback_data="help_callback hb10",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_11"],
                    emoji_id="5222472119295684375",
                    callback_data="help_callback hb11",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_12"],
                    emoji_id="5463321769152636818",
                    callback_data="help_callback hb12",
                    style=auto_color(),
                ),
            ],
            [
                _btn(
                    text=_["H_B_13"],
                    emoji_id="6172372349476671667",
                    callback_data="help_callback hb13",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_14"],
                    emoji_id="5334665104677941170",
                    callback_data="help_callback hb14",
                    style=auto_color(),
                ),
                _btn(
                    text=_["H_B_15"],
                    emoji_id="6152351737383493164",
                    callback_data="help_callback hb15",
                    style=auto_color(),
                ),
            ],
            mark,
        ]
    )
    return upl


def help_back_markup(_):
    upl = InlineKeyboardMarkup(
        [
            [
                _btn(
                    text=_["BACK_BUTTON"],
                    emoji_id="5890925363067886150",
                    callback_data="settings_back_helper",
                    style=auto_color(),
                ),
            ]
        ]
    )
    return upl


def private_help_panel(_):
    buttons = [
        [
            _btn(
                text=_["S_B_4"],
                emoji_id="5222108309795908493",
                url=f"https://t.me/{app.username}?start=help",
                style=auto_color(),
            ),
        ],
    ]
    return buttons
