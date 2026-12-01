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

import asyncio
import importlib

from pyrogram import idle
from pytgcalls.exceptions import NoActiveGroupCall

import config
from VanshikaMusic import LOGGER, app, userbot
from VanshikaMusic.core.call import Vanshika
from VanshikaMusic.misc import sudo
from VanshikaMusic.plugins import ALL_MODULES
from VanshikaMusic.utils.database import get_banned_users, get_gbanned
from config import BANNED_USERS


async def init():
    if (
        not config.STRING1
        and not config.STRING2
        and not config.STRING3
        and not config.STRING4
        and not config.STRING5
    ):
        LOGGER(__name__).error("Assistant client variables not defined, exiting...")
        exit()
    await sudo()
    try:
        users = await get_gbanned()
        for user_id in users:
            BANNED_USERS.add(user_id)
        users = await get_banned_users()
        for user_id in users:
            BANNED_USERS.add(user_id)
    except:
        pass
    await app.start()
    for all_module in ALL_MODULES:
        importlib.import_module("VanshikaMusic.plugins" + all_module)
    LOGGER("VanshikaMusic.plugins").info("Successfully Imported Modules...")
    await userbot.start()
    await Vanshika.start()
    try:
        await Vanshika.stream_call("https://te.legra.ph/file/29f784eb49d230ab62e9e.mp4")
    except NoActiveGroupCall:
        LOGGER("VanshikaMusic").error(
            "Please turn on the videochat of your log group/channel.\n\nStopping Bot..."
        )
        exit()
    except:
        pass
    await Vanshika.decorators()
    LOGGER("VanshikaMusic").info(
        "\n"
        "\033[1;31m❖ ══════════════════════════════════════════════════════════ ❖\033[0m\n"
        "\033[1;31m██╗   ██╗ █████╗ ███╗   ██╗███████╗██╗  ██╗██╗██╗  ██╗ █████╗ \033[0m\n"
        "\033[1;31m██║   ██║██╔══██╗████╗  ██║██╔════╝██║  ██║██║██║ ██╔╝██╔══██╗\033[0m\n"
        "\033[1;35m██║   ██║███████║██╔██╗ ██║███████╗███████║██║█████╔╝ ███████║\033[0m\n"
        "\033[1;35m╚██╗ ██╔╝██╔══██║██║╚██╗██║╚════██║██╔══██║██║██╔═██╗ ██╔══██║\033[0m\n"
        "\033[1;36m ╚████╔╝ ██║  ██║██║ ╚████║███████║██║  ██║██║██║  ██╗██║  ██║\033[0m\n"
        "\033[1;36m  ╚═══╝  ╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═╝╚═╝  ╚═╝\033[0m\n"
        "\033[1;31m❖ ══════════════════════════════════════════════════════════ ❖\033[0m\n"
        "\033[1;37m       ✨ ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ᴠᴀɴsʜɪᴋᴀ ᴍᴜsɪᴄ • ᴠᴄ ᴇɴɢɪɴᴇ ✨        \033[0m\n"
        "\033[1;33m         👑 𝗠𝗔𝗗𝗘 𝗕𝗬 𝗥𝗢𝗡𝗔𝗞  •  𝗠𝗬𝗦𝗧𝗘𝗥𝗜𝗢𝗨𝗦 𝗕𝗢𝗧𝗦 👑         \033[0m\n"
        "\033[1;35m✦ ────────────────────────────────────────────────────────── ✦\033[0m\n"
        "\033[1;32m   ▸ 𝗦𝗧𝗔𝗧𝗨𝗦   » \033[1;32m𝗢𝗡𝗟𝗜𝗡𝗘 & 𝗥𝗘𝗔𝗗𝗬 𝗧𝗢 𝗥𝗢𝗖𝗞 🔥\033[0m\n"
        "\033[1;36m   ▸ 𝗥𝗘𝗣𝗢     » \033[1;37m𝗩𝗔𝗡𝗦𝗛𝗜𝗞𝗔_𝗠𝗨𝗦𝗜𝗖\033[0m\n"
        "\033[1;35m   ▸ 𝗚𝗜𝗧𝗛𝗨𝗕   » \033[1;37m𝗠𝗬𝗦𝗧𝗘𝗥𝗜𝗢𝗨𝗦𝗕𝗢𝗧𝗦\033[0m\n"
        "\033[1;33m   ▸ 𝗖𝗢𝗡𝗧𝗔𝗖𝗧  » \033[1;37m@Oyeronak  |  @MYSTERIOUSXBOTS\033[0m\n"
        "\033[1;31m❖ ══════════════════════════════════════════════════════════ ❖\033[0m\n"
        "\033[1;36m   🎶 ᴜʟᴛʀᴀ-ʜᴅ ʟᴀɢ-ғʀᴇᴇ ᴛᴇʟᴇɢʀᴀᴍ ᴠᴄ ᴍᴜsɪᴄ sᴛʀᴇᴀᴍɪɴɢ ʙᴏᴛ 🎶   \033[0m\n"
        "\033[1;31m❖ ══════════════════════════════════════════════════════════ ❖\033[0m\n"
    )
    await idle()
    await app.stop()
    await userbot.stop()
    LOGGER("VanshikaMusic").info("𝗦𝗧𝗢𝗣𝗣𝗜𝗡𝗚 𝗩𝗔𝗡𝗦𝗛𝗜𝗞𝗔 𝗠𝗨𝗦𝗜𝗖 𝗕𝗢𝗧...")


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(init())
