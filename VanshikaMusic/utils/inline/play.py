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

import math
import random

from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton

from VanshikaMusic.utils.formatters import time_to_seconds

COLOR_STYLES = [
    ButtonStyle.PRIMARY,
    ButtonStyle.SUCCESS,
    ButtonStyle.DANGER,
]

COLOURS_STYLE = [
    ButtonStyle.DEFAULT,
]

# Premium Custom Emoji IDs
EMOJI_ON = 5219899949281453881       # ✅
EMOJI_OFF = 5222400230133081714      # 💔
EMOJI_MUSIC = 5222472119295684375    # 🎶
EMOJI_MIC = 5258500422393415126      # 🎤
EMOJI_SPARKLE = 5805406692984232989  # ✨
EMOJI_FIRE = 5248995135781363257     # 🔥
EMOJI_BOLT = 5807414083388971488     # ⚡
EMOJI_SNOW = 5807945302124012062     # ❄️
EMOJI_SKULL = 5807842691060341877    # 💀
EMOJI_BOOM = 5219901967916084166     # 💥
EMOJI_SKULLL = 5967355281057779430
APON = 5229216287397273955
APOFF = 5229045394943536392
SB = 5215728741468104877
SF = 5215570025246647271

AUTOPLAY_CACHE = {}


def auto_color():
    return random.choice(COLORS_STYLES)


def set_autoplay_cache(chat_id: int, enabled: bool):
    AUTOPLAY_CACHE[int(chat_id)] = bool(enabled)


def get_autoplay_cache(chat_id: int) -> bool:
    return bool(AUTOPLAY_CACHE.get(int(chat_id), False))


def autoplay_inline_button(chat_id: int) -> InlineKeyboardButton:
    enabled = get_autoplay_cache(chat_id)
    return InlineKeyboardButton(
        text="ᴀᴘ" if enabled else "ᴀᴘ",
        callback_data=f"autoplay_toggle|{chat_id}",
        style=ButtonStyle.SUCCESS if enabled else ButtonStyle.DANGER,
        icon_custom_emoji_id=APON if enabled else APOFF,
    )


def track_markup(_, videoid, user_id, channel, fplay):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["P_B_1"],
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_MIC,
            ),
            InlineKeyboardButton(
                text=_["P_B_2"],
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_FIRE,
            ),
        ],
        [
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data=f"forceclose {videoid}|{user_id}",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULL,
            )
        ],
    ]
    return buttons


def stream_markup_timer(_, chat_id, played, dur):
    played_sec = time_to_seconds(played)
    duration_sec = time_to_seconds(dur) or 1
    percentage = (played_sec / duration_sec) * 100
    umm = math.floor(percentage)
    if 0 < umm <= 10:
        bar = "—————————"
    elif 10 < umm < 20:
        bar = "—♡————————"
    elif 20 <= umm < 30:
        bar = "——♡———————"
    elif 30 <= umm < 40:
        bar = "———♡——————"
    elif 40 <= umm < 50:
        bar = "————♡—————"
    elif 50 <= umm < 60:
        bar = "—————♡————"
    elif 60 <= umm < 70:
        bar = "——————♡———"
    elif 70 <= umm < 80:
        bar = "———————♡——"
    elif 80 <= umm < 95:
        bar = "————————♡—"
    else:
        bar = "—————————♡"

    buttons = [
        [
            InlineKeyboardButton(
                text=f"{played} {bar} {dur}",
                callback_data="GetTimer",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_MUSIC,
            )
        ],
        [
            InlineKeyboardButton(text="", callback_data=f"ADMIN Resume|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_BOLT),
            InlineKeyboardButton(text="", callback_data=f"ADMIN Pause|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SNOW),
            InlineKeyboardButton(text="", callback_data=f"ADMIN Replay|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SPARKLE),
            InlineKeyboardButton(text="", callback_data=f"ADMIN Skip|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_FIRE),
            InlineKeyboardButton(text="", callback_data=f"ADMIN Stop|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SKULL),
        ],
        [
            InlineKeyboardButton(text="20", callback_data=f"seek_backward_20|{chat_id}", style=auto_color(), icon_custom_emoji_id=SB),
            autoplay_inline_button(chat_id),
            InlineKeyboardButton(text="20", callback_data=f"seek_forward_20|{chat_id}", style=auto_color(), icon_custom_emoji_id=SF),
        ],
        [
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data="close",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULLL,
            )
        ],
    ]
    return buttons


def stream_markup(_, chat_id):
    buttons = [
        [
            InlineKeyboardButton(text="▷", callback_data=f"ADMIN Resume|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_BOLT),
            InlineKeyboardButton(text="ɪɪ", callback_data=f"ADMIN Pause|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SNOW),
            InlineKeyboardButton(text="↻", callback_data=f"ADMIN Replay|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SPARKLE),
            InlineKeyboardButton(text="‣‣ɪ", callback_data=f"ADMIN Skip|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_FIRE),
            InlineKeyboardButton(text="▢", callback_data=f"ADMIN Stop|{chat_id}", style=auto_color(), icon_custom_emoji_id=EMOJI_SKULL),
        ],
        [
            InlineKeyboardButton(text="‹-𝟸𝟶", callback_data=f"seek_backward_20|{chat_id}", style=auto_color(), icon_custom_emoji_id=SB),
            autoplay_inline_button(chat_id),
            InlineKeyboardButton(text="𝟸𝟶+›", callback_data=f"seek_forward_20|{chat_id}", style=auto_color(), icon_custom_emoji_id=SF),
        ],
        [
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data="close",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULLL,
            )
        ],
    ]
    return buttons


def playlist_markup(_, videoid, user_id, ptype, channel, fplay):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["P_B_1"],
                callback_data=f"VanshikaPlaylists {videoid}|{user_id}|{ptype}|a|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_MIC,
            ),
            InlineKeyboardButton(
                text=_["P_B_2"],
                callback_data=f"VanshikaPlaylists {videoid}|{user_id}|{ptype}|v|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_FIRE,
            ),
        ],
        [
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data=f"forceclose {videoid}|{user_id}",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULLL,
            ),
        ],
    ]
    return buttons


def livestream_markup(_, videoid, user_id, mode, channel, fplay):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["P_B_3"],
                callback_data=f"LiveStream {videoid}|{user_id}|{mode}|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_BOOM,
            ),
        ],
        [
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data=f"forceclose {videoid}|{user_id}",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULLL,
            ),
        ],
    ]
    return buttons


def slider_markup(_, videoid, user_id, query, query_type, channel, fplay):
    query = f"{query[:20]}"
    buttons = [
        [
            InlineKeyboardButton(
                text=_["P_B_1"],
                callback_data=f"MusicStream {videoid}|{user_id}|a|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_MIC,
            ),
            InlineKeyboardButton(
                text=_["P_B_2"],
                callback_data=f"MusicStream {videoid}|{user_id}|v|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_FIRE,
            ),
        ],
        [
            InlineKeyboardButton(
                text="◁",
                callback_data=f"slider B|{query_type}|{query}|{user_id}|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_SPARKLE,
            ),
            InlineKeyboardButton(
                text=_["CLOSE_BUTTON"],
                callback_data=f"forceclose {query}|{user_id}",
                style=ButtonStyle.DANGER,
                icon_custom_emoji_id=EMOJI_SKULLL,
            ),
            InlineKeyboardButton(
                text="▷",
                callback_data=f"slider F|{query_type}|{query}|{user_id}|{channel}|{fplay}",
                style=auto_color(),
                icon_custom_emoji_id=EMOJI_SPARKLE,
            ),
        ],
    ]
    return buttons
