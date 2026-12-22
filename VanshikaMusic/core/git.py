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

import hashlib
import os
import shlex
import subprocess
import sys
from typing import Optional, Tuple
from urllib.parse import urlsplit, urlunsplit

# Must be set before importing GitPython so missing git binary, interactive
# auth prompts, or container ownership checks do not crash/hang startup.
os.environ.setdefault("GIT_PYTHON_REFRESH", "quiet")
os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
if "GIT_CONFIG_COUNT" not in os.environ:
    os.environ["GIT_CONFIG_COUNT"] = "1"
    os.environ["GIT_CONFIG_KEY_0"] = "safe.directory"
    os.environ["GIT_CONFIG_VALUE_0"] = "*"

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


def _file_hash(path: str) -> Optional[str]:
    if not os.path.isfile(path):
        return None
    hasher = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _build_repo_url(repo_link: str, git_token: str) -> str:
    repo_link = (repo_link or "").strip()
    git_token = (git_token or "").strip()
    if not repo_link:
        return ""
    if not git_token:
        return repo_link

    parsed = urlsplit(repo_link)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return repo_link

    host = parsed.netloc.split("@")[-1]
    path_parts = [part for part in parsed.path.split("/") if part]
    username = path_parts[0] if path_parts else "x-access-token"
    netloc = f"{username}:{git_token}@{host}"
    return urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))


def install_req(cmd: str) -> Tuple[str, str, int, int]:
    args = shlex.split(cmd)
    process = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    stdout, stderr = process.communicate()
    return (
        stdout.decode("utf-8", "replace").strip(),
        stderr.decode("utf-8", "replace").strip(),
        process.returncode,
        process.pid,
    )


def git() -> bool:
    if Repo is None:
        LOGGER(__name__).warning(
            "Git executable not available on this host; skipping git update."
        )
        return False

    repo_link = (getattr(config, "UPSTREAM_REPO", "") or "").strip()
    upstream_branch = (getattr(config, "UPSTREAM_BRANCH", "master") or "master").strip()
    git_token = (getattr(config, "GIT_TOKEN", "") or "").strip()

    if not repo_link:
        LOGGER(__name__).warning(
            "UPSTREAM_REPO is empty; skipping git update."
        )
        return False

    upstream_url = _build_repo_url(repo_link, git_token)

    try:
        Repo()
        LOGGER(__name__).info("Git Client Found [VPS DEPLOYER]")
        return True
    except GitCommandError:
        LOGGER(__name__).info("Invalid Git Command")
        return False
    except InvalidGitRepositoryError:
        pass
    except Exception as exc:
        LOGGER(__name__).warning(f"Git check failed; skipping update: {exc}")
        return False

    try:
        repo = Repo.init()
        if "origin" in [remote.name for remote in repo.remotes]:
            origin = repo.remote("origin")
            origin.set_url(upstream_url)
        else:
            origin = repo.create_remote("origin", upstream_url)

        req_before = _file_hash("requirements.txt")

        try:
            origin.fetch(upstream_branch, depth=1)
        except GitCommandError:
            LOGGER(__name__).warning(
                f"Branch '{upstream_branch}' not found; fetching repository default branch."
            )
            origin.fetch(depth=1)

        # Reset first so existing untracked files on direct hosts do not block checkout
        repo.git.reset("--hard", "FETCH_HEAD")
        repo.git.checkout("-B", upstream_branch, "FETCH_HEAD")

        # Keep clean public URL in .git/config without storing token on disk
        if git_token:
            origin.set_url(repo_link)

        req_after = _file_hash("requirements.txt")
        if req_after and req_before != req_after:
            pip_cmd = f"{shlex.quote(sys.executable)} -m pip install --no-cache-dir -r requirements.txt"
            _, err, code, _ = install_req(pip_cmd)
            if code != 0:
                LOGGER(__name__).warning(
                    f"Requirements install returned exit code {code}: {err}"
                )

        LOGGER(__name__).info("Fetching updates from upstream repository...")
        return True
    except Exception as exc:
        err_msg = str(exc)
        if git_token:
            err_msg = err_msg.replace(git_token, "***")
        LOGGER(__name__).warning(f"Git update failed; continuing startup: {err_msg}")
        return False
