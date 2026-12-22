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
import os
import shlex
from typing import Tuple

# Heroku dynos may not have the git executable at runtime. This must be set
# before GitPython is imported, otherwise importing it can crash the bot with
# "ImportError: Bad git executable" before startup finishes.
os.environ.setdefault("GIT_PYTHON_REFRESH", "quiet")

try:
    from git import Repo
    from git.exc import GitCommandError, InvalidGitRepositoryError
except Exception:
    Repo = None

    class GitCommandError(Exception):
        pass

    class InvalidGitRepositoryError(Exception):
        pass


import config

from ..logging import LOGGER


def install_req(cmd: str) -> Tuple[str, str, int, int]:
    async def install_requirements():
        args = shlex.split(cmd)
        process = await asyncio.create_subprocess_exec(
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        return (
            stdout.decode("utf-8", "replace").strip(),
            stderr.decode("utf-8", "replace").strip(),
            process.returncode,
            process.pid,
        )

    return asyncio.run(install_requirements())


def git():
    if Repo is None:
        LOGGER(__name__).warning(
            "Git executable not available on this host; skipping git update."
        )
        return False

    REPO_LINK = config.UPSTREAM_REPO
    if config.GIT_TOKEN:
        try:
            GIT_USERNAME = REPO_LINK.split("com/")[1].split("/")[0]
            TEMP_REPO = REPO_LINK.split("https://")[1]
            UPSTREAM_REPO = f"https://{GIT_USERNAME}:{config.GIT_TOKEN}@{TEMP_REPO}"
        except (IndexError, AttributeError):
            LOGGER(__name__).warning(
                "UPSTREAM_REPO format is invalid; skipping git update."
            )
            return False
    else:
        UPSTREAM_REPO = config.UPSTREAM_REPO

    try:
        repo = Repo()
        LOGGER(__name__).info("Git Client Found [VPS DEPLOYER]")
        return True
    except GitCommandError:
        LOGGER(__name__).info("Invalid Git Command")
        return False
    except InvalidGitRepositoryError:
        pass
    except Exception as exc:
        # Missing git binary, bad path, permission errors, etc. must not
        # crash the whole bot during startup.
        LOGGER(__name__).warning(f"Git check failed; skipping update: {exc}")
        return False

    try:
        repo = Repo.init()
        if "origin" in repo.remotes:
            origin = repo.remote("origin")
        else:
            origin = repo.create_remote("origin", UPSTREAM_REPO)
        origin.fetch()
        repo.create_head(
            config.UPSTREAM_BRANCH,
            origin.refs[config.UPSTREAM_BRANCH],
        )
        repo.heads[config.UPSTREAM_BRANCH].set_tracking_branch(
            origin.refs[config.UPSTREAM_BRANCH]
        )
        repo.heads[config.UPSTREAM_BRANCH].checkout(True)
        try:
            repo.create_remote("origin", config.UPSTREAM_REPO)
        except BaseException:
            pass
        nrs = repo.remote("origin")
        nrs.fetch(config.UPSTREAM_BRANCH)
        try:
            nrs.pull(config.UPSTREAM_BRANCH)
        except GitCommandError:
            repo.git.reset("--hard", "FETCH_HEAD")
        install_req("pip3 install --no-cache-dir -r requirements.txt")
        LOGGER(__name__).info("Fetching updates from upstream repository...")
        return True
    except Exception as exc:
        LOGGER(__name__).warning(f"Git update failed; continuing startup: {exc}")
        return False
