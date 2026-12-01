# -----------------------------------------------
# 🔸 VanshikaMusic Project
# 🔹 Developed & Maintained by: Rohan (https://github.com/Mysteriousbots)
# 📅 Copyright © 2026 – All Rights Reserved
# -----------------------------------------------

import asyncio
import os
import random
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from typing import Union

from pyrogram import Client
from pyrogram.types import InlineKeyboardMarkup
from pytgcalls import PyTgCalls, StreamType
from pytgcalls.exceptions import (
    AlreadyJoinedError,
    NoActiveGroupCall,
    TelegramServerError,
)
from pytgcalls.types import Update
from pytgcalls.types.input_stream import AudioPiped, AudioVideoPiped
from pytgcalls.types.input_stream.quality import HighQualityAudio, MediumQualityVideo
from pytgcalls.types.stream import StreamAudioEnded
from youtubesearchpython.__future__ import VideosSearch

import config
from VanshikaMusic import LOGGER, YouTube, app
from VanshikaMusic.core.mongo import mongodb
from VanshikaMusic.misc import db
from VanshikaMusic.utils.database import (
    add_active_chat,
    add_active_video_chat,
    get_lang,
    get_loop,
    group_assistant,
    is_active_chat,
    is_autoend,
    music_on,
    remove_active_chat,
    remove_active_video_chat,
    set_loop,
)
from VanshikaMusic.utils.exceptions import AssistantErr
from VanshikaMusic.utils.formatters import (
    check_duration,
    seconds_to_min,
    speed_converter,
    time_to_seconds,
)
from VanshikaMusic.utils.inline.play import set_autoplay_cache, stream_markup
from VanshikaMusic.utils.stream.autoclear import auto_clean
from VanshikaMusic.utils.thumbnails import gen_thumb
from strings import get_string

autoend = {}
counter = {}

autoplay_history = {}
autoplay_title_history = {}
autoplay_history_loaded = set()
autoplay_used_pool = {}
autoplay_vibe = {}
autoplay_generated_vids = {}
autoplay_busy = set()

autoplay_history_db = mongodb.autoplay_history


def is_autoplay_busy(chat_id: int) -> bool:
    return int(chat_id) in autoplay_busy


_STOP_WORDS = {
    "official", "video", "audio", "lyrics", "lyrical", "full", "song",
    "songs", "hd", "4k", "status", "slowed", "reverb", "lofi", "remix",
    "cover", "ft", "feat", "music", "new", "latest", "hindi", "punjabi",
    "bhojpuri", "bollywood", "track", "ringtone", "whatsapp", "version",
    "tseries", "series", "sony", "zee", "saregama", "tips", "yrf", "by",
    "from", "wave", "worldwide", "records", "superhit", "hit", "hits",
}

_BAD_KEYWORDS = (
    "jukebox", "nonstop", "non stop", "1 hour", "2 hour", "compilation",
    "podcast", "interview", "trailer", "teaser", "reaction", "behind the scenes",
    "making of", "shorts", "ringtone", "whatsapp status", "mashup",
    "karaoke", "instrumental", "8d audio", "chipmunk", "unplugged cover",
    "live performance", "concert", "scene", "dialogue", "full movie",
    "slowed", "reverb", "dj remix", "dj song", "top 10", "top 20",
    "top 50", "all songs", "back to back", "status video", "reel",
    "piano cover", "guitar cover", "flute cover", "female cover",
    "male cover", "acoustic cover", "lofi flip", "bgm", "review",
    "roast", "vlog", "episode", "news", "prank", "comedy",
)

_OFFICIAL_CHANNELS = (
    "t-series", "sony music", "zee music", "yrf", "saregama", "tips",
    "desi music factory", "play dmf", "warner music", "universal music",
    "vyrl", "speed records", "white hill", "desi melodies", "coke studio",
    "eros now", "junglee music", "times music", "panorama music",
    "wave music", "hamar bhojpuri", "hum bhojpuri", "worldwide records",
    "team films", "aadishakti", "maa amma", "global music junction",
    "khesari music", "pawan singh", "drj records", "sur sangam",
    "venus", "geet mp3", "jass records", "humble music", "rehaan records",
    "arijit singh", "anuv jain", "karan aujla", "ap dhillon", "diljit dosanjh",
    "shubh", "sidhu moose", "king", "jubin nautiyal", "vishal mishra",
    "darshan raval", "atif aslam", "shreya ghoshal", "b praak",
)

_BHOJPURI_MARKERS = (
    "bhojpuri", "baujpuri", "pawan singh", "khesari", "nirahua", "dinesh lal",
    "ritesh pandey", "pramod premi", "arvind akela", "kallu", "samar singh",
    "neelkamal", "shilpi raj", "akshara singh", "amrapali", "antara singh",
    "gunjan singh", "ankush raja", "manoj tiwari", "ravi kishan", "tuntun yadav",
    "shivani singh", "golu gold", "awdhesh premi", "kajal raghwani", "monalisa",
    "priyanka singh", "indu sonali", "kalpana patowary", "rakesh mishra",
    "wave music", "hamar bhojpuri", "hum bhojpuri", "worldwide records bhojpuri",
    "team films bhojpuri", "aadishakti films", "maa amma films", "gmj",
    "global music junction", "khesari music world", "pawan singh official",
    "drj records bhojpuri", "sur sangam", "venus bhojpuri", "annapurna films",
    "lollipop lagelu", "pudina", "raja ji", "kamariya", "lahanga", "lehenga",
    "choliya", "bhatar", "piyawa", "saiyan", "saiya", "balamua", "devru",
    "devra", "nathuniya", "chhalakata", "raate diya", "saj ke sawar ke",
    "laal ghaghra", "aara ke", "babuan", "jila top", "marad", "palang",
    "bhojpuriya", "othalali", "sadiya", "sorry sorry", "thik hai",
    "भोजपुरी", "खेसारी", "पवन सिंह", "शिल्पी राज", "निरहुआ", "नीलकमल",
    "राजा जी", "सईया", "बलम", "लहंगा", "कमरिया", "चोलिया", "पियवा", "भतार",
)

_PUNJABI_MARKERS = (
    "punjabi", "panjabi", "karan aujla", "sidhu moose", "moosewala", "moose wala",
    "diljit dosanjh", "ap dhillon", "shubh", "gurinder gill", "guru randhawa",
    "harrdy sandhu", "hardy sandhu", "jass manak", "ammy virk", "parmish verma",
    "mankirt aulakh", "b praak", "bohemia", "prem dhillon", "arjan dhillon",
    "jordan sandhu", "nimrat khaira", "sunanda sharma", "babbu maan",
    "garry sandhu", "gippy grewal", "jazzy b", "tarsem jassar", "satinder sartaaj",
    "cheema y", "navaan sandhu", "harkirat sangha", "talwiinder", "harnoor",
    "sharry mann", "kulwinder billa", "ranjit bawa", "amrit maan", "gurnam bhullar",
    "speed records", "white hill music", "apna punjab", "jass records", "geet mp3",
    "humble music", "rehaan records", "brown munde", "tauba tauba", "softly",
    "excuses", "still rollin", "winning speech", "52 bars", "295", "jatt",
    "jatti", "gabru", "mutiyaar", "pendu", "patiala", "laung laachi", "daku",
    "8 parche", "3 peg", "qismat", "high rated gabru",
)

POPULAR_HINDI_SONGS = [
    "Apna Bana Le Arijit Singh",
    "Kesariya Brahmastra Arijit Singh",
    "Satranga Animal Arijit Singh",
    "Pehle Bhi Main Animal Vishal Mishra",
    "Heeriye Jasleen Royal Arijit Singh",
    "Chaleya Jawan Arijit Singh",
    "O Maahi Dunki Arijit Singh",
    "Sajni Laapataa Ladies Arijit Singh",
    "Tum Hi Ho Aashiqui 2 Arijit Singh",
    "Raataan Lambiyan Shershaah Jubin Nautiyal",
    "Ve Kamleya Rocky Aur Rani Arijit Singh",
    "Phir Aur Kya Chahiye Arijit Singh",
    "Tere Vaaste Zara Hatke Zara Bachke",
    "Aaj Ki Raat Stree 2",
    "Aayi Nai Stree 2",
    "Khoobsurat Stree 2 Vishal Mishra",
    "Akhiyaan Gulaab Mitraz",
    "Jo Tum Mere Ho Anuv Jain",
    "Husn Anuv Jain",
    "Ishq Faheem Abdullah",
    "Tu Hai Kahan AUR",
    "Raanjhan Do Patti Sachet Parampara",
    "Sahiba Jasleen Royal Stebin Ben",
    "Paro Aditya Rikhari",
    "Finding Her Kushagra",
    "Tujhe Kitna Chahne Lage Kabir Singh",
    "Bekhayali Kabir Singh Sachet Tandon",
    "Kaise Hua Kabir Singh Vishal Mishra",
    "Tera Ban Jaunga Kabir Singh",
    "Agar Tum Saath Ho Tamasha Arijit Singh",
    "Channa Mereya Ae Dil Hai Mushkil",
    "Ae Dil Hai Mushkil Title Track Arijit Singh",
    "Bulleya Ae Dil Hai Mushkil",
    "Shayad Love Aaj Kal Arijit Singh",
    "Khairiyat Chhichhore Arijit Singh",
    "Kalank Title Track Arijit Singh",
    "Hawayein Jab Harry Met Sejal Arijit Singh",
    "Zaalima Raees Arijit Singh",
    "Gerua Dilwale Arijit Singh",
    "Dil Diyan Gallan Atif Aslam",
    "Tera Hone Laga Hoon Atif Aslam",
    "Jeene Laga Hoon Atif Aslam",
    "Pehli Nazar Mein Atif Aslam",
    "Tere Sang Yaara Atif Aslam",
    "Raanjhanaa Title Track AR Rahman",
    "Tum Se Hi Jab We Met Mohit Chauhan",
    "Pee Loon Mohit Chauhan",
    "Kun Faya Kun Rockstar",
    "Sooraj Dooba Hain Arijit Singh",
    "Subhanallah Yeh Jawaani Hai Deewani",
    "Kabira Yeh Jawaani Hai Deewani",
    "Ilahi Yeh Jawaani Hai Deewani",
    "Badtameez Dil Yeh Jawaani Hai Deewani",
    "Galliyan Ek Villain Ankit Tiwari",
    "Sunn Raha Hai Na Tu Aashiqui 2",
    "Samjhawan Arijit Singh Shreya Ghoshal",
    "Mast Magan 2 States Arijit Singh",
    "Phir Bhi Tumko Chaahunga Arijit Singh",
    "Sanam Re Title Track Arijit Singh",
    "Hamari Adhuri Kahani Arijit Singh",
    "Pal Pal Dil Ke Paas Arijit Singh",
    "Maan Meri Jaan King",
    "Tu Aake Dekhle King",
    "Tera Yaar Hoon Main Arijit Singh",
    "Zara Sa Jannat KK",
    "Tu Hi Meri Shab Hai KK",
    "Khuda Jaane KK Shilpa Rao",
    "Labon Ko Bhool Bhulaiyaa KK",
    "Tujh Mein Rab Dikhta Hai",
    "Kal Ho Naa Ho Sonu Nigam",
    "Abhi Mujh Mein Kahin Sonu Nigam",
    "Tera Fitoor Arijit Singh",
    "Ranjha Shershaah B Praak",
    "Mann Bharryaa 2.0 B Praak",
    "Lut Gaye Jubin Nautiyal",
    "Tum Hi Aana Jubin Nautiyal",
    "Humnava Mere Jubin Nautiyal",
    "Tera Zikr Darshan Raval",
    "Chogada Darshan Raval",
    "Kala Chashma Baar Baar Dekho",
    "Nashe Si Chadh Gayi Arijit Singh",
]

POPULAR_PUNJABI_SONGS = [
    "Tauba Tauba Karan Aujla",
    "Softly Karan Aujla",
    "Winning Speech Karan Aujla",
    "Wavy Karan Aujla",
    "Admirin You Karan Aujla",
    "52 Bars Karan Aujla",
    "On Top Karan Aujla",
    "Chitta Kurta Karan Aujla",
    "Excuses AP Dhillon",
    "Brown Munde AP Dhillon",
    "With You AP Dhillon",
    "Insane AP Dhillon",
    "Dil Nu AP Dhillon",
    "Summer High AP Dhillon",
    "295 Sidhu Moose Wala",
    "So High Sidhu Moose Wala",
    "Same Beef Sidhu Moose Wala",
    "The Last Ride Sidhu Moose Wala",
    "Levels Sidhu Moose Wala",
    "Legend Sidhu Moose Wala",
    "Lover Diljit Dosanjh",
    "Born To Shine Diljit Dosanjh",
    "GOAT Diljit Dosanjh",
    "Lemonade Diljit Dosanjh",
    "Naina Diljit Dosanjh",
    "Hass Hass Diljit Dosanjh",
    "Kinni Kinni Diljit Dosanjh",
    "Still Rollin Shubh",
    "Cheques Shubh",
    "No Love Shubh",
    "Elevated Shubh",
    "One Love Shubh",
    "King Shit Shubh",
    "Baller Shubh",
    "Supreme Shubh",
    "Lehanga Jass Manak",
    "Prada Jass Manak",
    "Bijlee Bijlee Harrdy Sandhu",
    "Kya Baat Ay Harrdy Sandhu",
    "Backbone Harrdy Sandhu",
    "High Rated Gabru Guru Randhawa",
    "Lahore Guru Randhawa",
    "Patola Guru Randhawa",
    "Qismat Ammy Virk",
    "Daku Inderpal Moga",
    "8 Parche Baani Sandhu",
    "3 Peg Sharry Mann",
    "Laung Laachi Mannat Noor",
    "Khyaal Talwiinder",
    "Wishes Hasan Raheem Talwiinder",
]

POPULAR_BHOJPURI_SONGS = [
    "Lollipop Lagelu Pawan Singh",
    "Chhalakata Hamro Jawaniya Pawan Singh",
    "Raja Ji Ke Dilwa Pawan Singh",
    "Laal Ghaghra Pawan Singh",
    "Pudina Ae Haseena Pawan Singh",
    "Hari Hari Odhani Pawan Singh",
    "Aara Ke Othalali Pawan Singh",
    "Sadiya Pawan Singh",
    "Raate Diya Butake Pawan Singh",
    "Mohabbat Ab Bechata Pawan Singh",
    "Jila Top Lagelu Pawan Singh",
    "Babuan Pawan Singh",
    "Chumma Pawan Singh",
    "Dhani Ho Sab Dhan Pawan Singh",
    "Jawani Kya Achar Dalogi Pawan Singh",
    "Nathuniya Khesari Lal Yadav",
    "Saj Ke Sawar Ke Khesari Lal Yadav",
    "Thik Hai Khesari Lal Yadav",
    "Tabla Khesari Lal Yadav",
    "Do Ghoont Khesari Lal Yadav",
    "Lalki Odhaniya Khesari Lal Yadav",
    "Aam Ke Swad Khesari Lal Yadav",
    "Coolar Kurti Me Laga La Khesari Lal Yadav",
    "Balam Ji Love You Khesari Lal Yadav",
    "Piya Ji Ke Muski Khesari Lal Yadav",
    "Sarso Ke Sagiya Khesari Lal Yadav",
    "Palang Sagwan Ke Khesari Lal Yadav",
    "Katore Katore Khesari Lal Yadav",
    "Laga Ke Fair Lovely Khesari Lal Yadav",
    "Marad Abhi Bacha Ba Khesari Lal Yadav",
    "Heroine Neelkamal Singh",
    "Kamariya Dole Neelkamal Singh",
    "Garmi Neelkamal Singh",
    "Marab Goli Neelkamal Singh",
    "Piyawa Se Pahile Ritesh Pandey",
    "Hello Koun Ritesh Pandey",
    "Gori Tori Chunari Ba Lal Lal Re Ritesh Pandey",
    "Lehanga Lucknowa Antara Singh Priyanka",
    "Khesariya Ke Gana Khesari Lal Yadav",
    "Raja Ji Pawan Singh",
    "Hamar Wala Dance Pawan Singh",
    "Kamariya Patre Patre Pawan Singh",
    "Bhatar Aiehe Holi Ke Baad Khesari Lal Yadav",
    "Dhadakata Chhatiya Pawan Singh",
    "Bhojpuriya Raja Pawan Singh",
    "Aaj Bhar Dheel Da Pawan Singh",
    "Lalki Tikuliya Khesari Lal Yadav",
    "Sariya Karja Khesari Lal Yadav",
    "Sorry Sorry Pawan Singh",
    "Hamar Jaan Pawan Singh",
]

_VIBE_POOLS = {
    "hindi": POPULAR_HINDI_SONGS,
    "punjabi": POPULAR_PUNJABI_SONGS,
    "bhojpuri": POPULAR_BHOJPURI_SONGS,
}

_VIBE_FALLBACK_QUERIES = {
    "hindi": [
        "T-Series most popular hindi songs official",
        "Sony Music India romantic bollywood songs",
        "Zee Music Company hit hindi songs official",
        "YRF most popular bollywood songs",
        "Arijit Singh best romantic songs official",
    ],
    "punjabi": [
        "Speed Records most popular punjabi songs official",
        "Karan Aujla top hit punjabi songs official",
        "Diljit Dosanjh most popular punjabi songs official",
        "AP Dhillon Shubh hit punjabi songs official",
    ],
    "bhojpuri": [
        "Pawan Singh superhit bhojpuri songs official",
        "Khesari Lal Yadav superhit bhojpuri songs official",
        "Neelkamal Singh superhit bhojpuri songs official",
        "Wave Music superhit bhojpuri songs",
        "Saregama Hum Bhojpuri hit songs",
    ],
}


def _match_vibe_text(text: str):
    raw = str(text or "")
    low = raw.lower()
    if any(m in low for m in _BHOJPURI_MARKERS):
        return "bhojpuri"
    if re.search(r"[\u0A00-\u0A7F]", raw) or any(m in low for m in _PUNJABI_MARKERS):
        return "punjabi"
    return None


async def _detect_vibe_smart(title: str, vidid: str = "") -> str:
    direct = _match_vibe_text(title)
    if direct:
        return direct

    if vidid and len(str(vidid)) == 11:
        try:
            search = VideosSearch(f"https://www.youtube.com/watch?v={vidid}", limit=1)
            res = (await search.next()).get("result") or []
            if res:
                item = res[0]
                full_title = item.get("title") or ""
                channel = (item.get("channel") or {}).get("name") or ""
                desc = " ".join(
                    s.get("text", "") for s in (item.get("descriptionSnippet") or [])
                )
                detected = _match_vibe_text(f"{full_title} {channel} {desc}")
                if detected:
                    return detected
        except Exception as e:
            LOGGER(__name__).warning(f"Smart vibe lookup error: {e}")

    return "hindi"


def _clean_text(text: str) -> str:
    text = re.sub(r"[\(\[\{].*?[\)\]\}]", " ", str(text).lower())
    words = re.findall(r"\w+", text)
    filtered = [w for w in words if w not in _STOP_WORDS and len(w) > 1]
    return " ".join(filtered) if filtered else " ".join(words)


def _primary_segment(title: str) -> str:
    parts = re.split(r"\s*[\|\-\–\—\:/•]+\s*", str(title))
    for part in parts:
        cleaned = _clean_text(part)
        if len(cleaned) >= 3:
            return cleaned
    return _clean_text(title)


def _is_same_song(title_a: str, title_b: str) -> bool:
    full_a = _clean_text(title_a)
    full_b = _clean_text(title_b)
    if not full_a or not full_b:
        return False

    seg_a = _primary_segment(title_a)
    seg_b = _primary_segment(title_b)

    if seg_a and seg_b:
        if seg_a == seg_b:
            return True
        if len(seg_a) >= 4 and (seg_a in full_b or seg_a in seg_b):
            return True
        if len(seg_b) >= 4 and (seg_b in full_a or seg_b in seg_a):
            return True
        if SequenceMatcher(None, seg_a, seg_b).ratio() >= 0.65:
            return True

    if SequenceMatcher(None, full_a, full_b).ratio() >= 0.62:
        return True

    set_a = set(full_a.split())
    set_b = set(full_b.split())
    common = set_a & set_b
    if len(common) >= 2 and (len(common) / min(len(set_a), len(set_b))) >= 0.55:
        return True

    return False


async def _load_history_db(chat_id: int):
    if chat_id in autoplay_history_loaded:
        return
    autoplay_history_loaded.add(chat_id)
    try:
        doc = await autoplay_history_db.find_one({"chat_id": chat_id})
        if doc:
            vid_hist = autoplay_history.setdefault(chat_id, [])
            for v in doc.get("vidids", []):
                if v and v not in vid_hist:
                    vid_hist.append(v)
            autoplay_history[chat_id] = vid_hist[-150:]

            title_hist = autoplay_title_history.setdefault(chat_id, [])
            for t in doc.get("titles", []):
                if t and t not in title_hist:
                    title_hist.append(t)
            autoplay_title_history[chat_id] = title_hist[-150:]
    except Exception as e:
        LOGGER(__name__).warning(f"Autoplay history load error: {e}")


async def _save_history_db(chat_id: int):
    try:
        await autoplay_history_db.update_one(
            {"chat_id": chat_id},
            {
                "$set": {
                    "vidids": autoplay_history.get(chat_id, [])[-150:],
                    "titles": autoplay_title_history.get(chat_id, [])[-150:],
                }
            },
            upsert=True,
        )
    except Exception as e:
        LOGGER(__name__).warning(f"Autoplay history save error: {e}")


def _record_history(chat_id: int, vidid: str, title: str):
    changed = False
    vid_hist = autoplay_history.setdefault(chat_id, [])
    if vidid and vidid not in vid_hist:
        vid_hist.append(vidid)
        changed = True
    if len(vid_hist) > 150:
        autoplay_history[chat_id] = vid_hist[-150:]

    title_hist = autoplay_title_history.setdefault(chat_id, [])
    if title and title not in title_hist:
        title_hist.append(title)
        changed = True
    if len(title_hist) > 150:
        autoplay_title_history[chat_id] = title_hist[-150:]

    if changed:
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(_save_history_db(chat_id))
        except RuntimeError:
            pass


async def _is_autoplay_enabled(chat_id: int, original_chat_id: int = None) -> bool:
    try:
        data = await mongodb.autoplay.find_one({"chat_id": chat_id})
        if data and data.get("enabled", False):
            set_autoplay_cache(chat_id, True)
            return True
        if original_chat_id and original_chat_id != chat_id:
            data2 = await mongodb.autoplay.find_one({"chat_id": original_chat_id})
            if data2 and data2.get("enabled", False):
                set_autoplay_cache(chat_id, True)
                set_autoplay_cache(original_chat_id, True)
                return True
        set_autoplay_cache(chat_id, False)
        return False
    except Exception as e:
        LOGGER(__name__).warning(f"Autoplay DB check error: {e}")
        return False


async def _safe_gen_thumb(videoid: str) -> str:
    try:
        img = await gen_thumb(videoid)
        if img and (
            (isinstance(img, str) and img.startswith("http"))
            or (isinstance(img, str) and os.path.exists(img))
        ):
            return img
    except Exception as e:
        LOGGER(__name__).warning(f"gen_thumb failed for {videoid}: {e}")
    return f"https://i.ytimg.com/vi/{videoid}/hqdefault.jpg"


def _pick_best_candidate(results, vid_hist, title_hist, queued_vids):
    official_hits = []
    clean_hits = []

    for item in results:
        vid = item.get("id")
        dur = item.get("duration")
        title = item.get("title")
        if not vid or not dur or not title:
            continue
        if vid in vid_hist or vid in queued_vids:
            continue

        low_title = title.lower()
        if any(bad in low_title for bad in _BAD_KEYWORDS):
            continue
        if any(_is_same_song(title, old) for old in title_hist):
            continue

        try:
            sec = int(time_to_seconds(dur))
        except Exception:
            continue
        if sec < 110 or sec > 450:
            continue

        channel = str((item.get("channel") or {}).get("name") or "").lower()
        is_official = any(lbl in channel for lbl in _OFFICIAL_CHANNELS)
        if is_official:
            official_hits.append((vid, title, dur, sec))
        else:
            clean_hits.append((vid, title, dur, sec))

    if official_hits:
        return official_hits[0]
    if clean_hits:
        return clean_hits[0]
    return None


async def _get_autoplay_track(
    chat_id: int, last_title: str, last_vidid: str, last_by: str = ""
):
    await _load_history_db(chat_id)
    _record_history(chat_id, last_vidid, last_title)

    gen_vids = autoplay_generated_vids.setdefault(chat_id, set())
    was_autoplay = (
        "ᴀᴜᴛᴏᴘʟᴀʏ" in str(last_by)
        or "autoplay" in str(last_by).lower()
        or (last_vidid and last_vidid in gen_vids)
    )

    if not was_autoplay:
        vibe = await _detect_vibe_smart(last_title, last_vidid)
        autoplay_vibe[chat_id] = vibe
    else:
        vibe = autoplay_vibe.get(chat_id) or await _detect_vibe_smart(
            last_title, last_vidid
        )
        autoplay_vibe[chat_id] = vibe

    pool = _VIBE_POOLS.get(vibe, POPULAR_HINDI_SONGS)
    used_key = (chat_id, vibe)
    used_pool = autoplay_used_pool.setdefault(used_key, set())
    queued_vids = {
        x.get("vidid") for x in (db.get(chat_id) or []) if isinstance(x, dict)
    }

    async def _search_cycle(strict_history: bool):
        vid_hist = (
            autoplay_history.get(chat_id, [])
            if strict_history
            else autoplay_history.get(chat_id, [])[-15:]
        )
        title_hist = (
            autoplay_title_history.get(chat_id, [])
            if strict_history
            else autoplay_title_history.get(chat_id, [])[-15:]
        )

        available = [
            s
            for s in pool
            if s not in used_pool
            and not any(_is_same_song(s, old) for old in title_hist)
        ]
        if not available:
            used_pool.clear()
            available = [
                s
                for s in pool
                if not any(_is_same_song(s, old) for old in title_hist)
            ] or list(pool)

        random.shuffle(available)
        suffix = "bhojpuri song" if vibe == "bhojpuri" else "official song"
        for song_query in available[:8]:
            used_pool.add(song_query)
            try:
                search = VideosSearch(f"{song_query} {suffix}", limit=8)
                results = (await search.next()).get("result") or []
                picked = _pick_best_candidate(results, vid_hist, title_hist, queued_vids)
                if picked:
                    return picked
            except Exception as e:
                LOGGER(__name__).warning(f"Autoplay {vibe} pool search error: {e}")

        fallback_queries = _VIBE_FALLBACK_QUERIES.get(
            vibe, _VIBE_FALLBACK_QUERIES["hindi"]
        )
        for q in random.sample(fallback_queries, k=min(3, len(fallback_queries))):
            try:
                search = VideosSearch(q, limit=18)
                results = (await search.next()).get("result") or []
                picked = _pick_best_candidate(results, vid_hist, title_hist, queued_vids)
                if picked:
                    return picked
            except Exception as e:
                LOGGER(__name__).warning(f"Autoplay {vibe} fallback search error: {e}")
        return None

    # Pass 1: Strict full no-repeat history (last 150 songs)
    chosen = await _search_cycle(strict_history=True)

    # Pass 2: Unlimited cycle — agar poora pool khatam ho jaye toh sirf last 15 skip karke fresh chalao
    if not chosen:
        used_pool.clear()
        autoplay_history[chat_id] = autoplay_history.get(chat_id, [])[-15:]
        autoplay_title_history[chat_id] = autoplay_title_history.get(chat_id, [])[-15:]
        chosen = await _search_cycle(strict_history=False)

    if chosen:
        vid, title, dur, sec = chosen
        _record_history(chat_id, vid, title)
        gen_vids.add(vid)
        return (vid, title, dur, sec)

    LOGGER(__name__).warning(f"No autoplay candidates found for chat: {chat_id} ({vibe})")
    return None


async def _clear_(chat_id):
    db[chat_id] = []
    await remove_active_video_chat(chat_id)
    await remove_active_chat(chat_id)


class Call(PyTgCalls):
    def __init__(self):
        self.userbot1 = Client(
            name="VanshikaAss1",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING1),
        )
        self.one = PyTgCalls(
            self.userbot1,
            cache_duration=100,
        )
        self.userbot2 = Client(
            name="VanshikaAss2",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING2),
        )
        self.two = PyTgCalls(
            self.userbot2,
            cache_duration=100,
        )
        self.userbot3 = Client(
            name="VanshikaAss3",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING3),
        )
        self.three = PyTgCalls(
            self.userbot3,
            cache_duration=100,
        )
        self.userbot4 = Client(
            name="VanshikaAss4",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING4),
        )
        self.four = PyTgCalls(
            self.userbot4,
            cache_duration=100,
        )
        self.userbot5 = Client(
            name="VanshikaAss5",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            session_string=str(config.STRING5),
        )
        self.five = PyTgCalls(
            self.userbot5,
            cache_duration=100,
        )

    async def pause_stream(self, chat_id: int):
        assistant = await group_assistant(self, chat_id)
        await assistant.pause_stream(chat_id)

    async def resume_stream(self, chat_id: int):
        assistant = await group_assistant(self, chat_id)
        await assistant.resume_stream(chat_id)

    async def stop_stream(self, chat_id: int):
        autoplay_busy.discard(int(chat_id))
        assistant = await group_assistant(self, chat_id)
        try:
            await _clear_(chat_id)
            await assistant.leave_group_call(chat_id)
        except:
            pass

    async def stop_stream_force(self, chat_id: int):
        autoplay_busy.discard(int(chat_id))
        try:
            if config.STRING1:
                await self.one.leave_group_call(chat_id)
        except:
            pass
        try:
            if config.STRING2:
                await self.two.leave_group_call(chat_id)
        except:
            pass
        try:
            if config.STRING3:
                await self.three.leave_group_call(chat_id)
        except:
            pass
        try:
            if config.STRING4:
                await self.four.leave_group_call(chat_id)
        except:
            pass
        try:
            if config.STRING5:
                await self.five.leave_group_call(chat_id)
        except:
            pass
        try:
            await _clear_(chat_id)
        except:
            pass

    async def speedup_stream(self, chat_id: int, file_path, speed, playing):
        assistant = await group_assistant(self, chat_id)
        if str(speed) != str("1.0"):
            base = os.path.basename(file_path)
            chatdir = os.path.join(os.getcwd(), "playback", str(speed))
            if not os.path.isdir(chatdir):
                os.makedirs(chatdir)
            out = os.path.join(chatdir, base)
            if not os.path.isfile(out):
                if str(speed) == str("0.5"):
                    vs = 2.0
                if str(speed) == str("0.75"):
                    vs = 1.35
                if str(speed) == str("1.5"):
                    vs = 0.68
                if str(speed) == str("2.0"):
                    vs = 0.5
                proc = await asyncio.create_subprocess_shell(
                    cmd=(
                        "ffmpeg "
                        "-i "
                        f"{file_path} "
                        "-filter:v "
                        f"setpts={vs}*PTS "
                        "-filter:a "
                        f"atempo={speed} "
                        f"{out}"
                    ),
                    stdin=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                await proc.communicate()
            else:
                pass
        else:
            out = file_path
        dur = await asyncio.get_event_loop().run_in_executor(None, check_duration, out)
        dur = int(dur)
        played, con_seconds = speed_converter(playing[0]["played"], speed)
        duration = seconds_to_min(dur)
        stream = (
            AudioVideoPiped(
                out,
                audio_parameters=HighQualityAudio(),
                video_parameters=MediumQualityVideo(),
                additional_ffmpeg_parameters=f"-ss {played} -to {duration}",
            )
            if playing[0]["streamtype"] == "video"
            else AudioPiped(
                out,
                audio_parameters=HighQualityAudio(),
                additional_ffmpeg_parameters=f"-ss {played} -to {duration}",
            )
        )
        if str(db[chat_id][0]["file"]) == str(file_path):
            await assistant.change_stream(chat_id, stream)
        else:
            raise AssistantErr("Umm")
        if str(db[chat_id][0]["file"]) == str(file_path):
            exis = (playing[0]).get("old_dur")
            if not exis:
                db[chat_id][0]["old_dur"] = db[chat_id][0]["dur"]
                db[chat_id][0]["old_second"] = db[chat_id][0]["seconds"]
            db[chat_id][0]["played"] = con_seconds
            db[chat_id][0]["dur"] = duration
            db[chat_id][0]["seconds"] = dur
            db[chat_id][0]["speed_path"] = out
            db[chat_id][0]["speed"] = speed

    async def force_stop_stream(self, chat_id: int):
        autoplay_busy.discard(int(chat_id))
        assistant = await group_assistant(self, chat_id)
        try:
            check = db.get(chat_id)
            check.pop(0)
        except:
            pass
        await remove_active_video_chat(chat_id)
        await remove_active_chat(chat_id)
        try:
            await assistant.leave_group_call(chat_id)
        except:
            pass

    async def skip_stream(
        self,
        chat_id: int,
        link: str,
        video: Union[bool, str] = None,
        image: Union[bool, str] = None,
    ):
        assistant = await group_assistant(self, chat_id)
        if video:
            stream = AudioVideoPiped(
                link,
                audio_parameters=HighQualityAudio(),
                video_parameters=MediumQualityVideo(),
            )
        else:
            stream = AudioPiped(link, audio_parameters=HighQualityAudio())
        await assistant.change_stream(
            chat_id,
            stream,
        )

    async def seek_stream(self, chat_id, file_path, to_seek, duration, mode):
        assistant = await group_assistant(self, chat_id)
        stream = (
            AudioVideoPiped(
                file_path,
                audio_parameters=HighQualityAudio(),
                video_parameters=MediumQualityVideo(),
                additional_ffmpeg_parameters=f"-ss {to_seek} -to {duration}",
            )
            if mode == "video"
            else AudioPiped(
                file_path,
                audio_parameters=HighQualityAudio(),
                additional_ffmpeg_parameters=f"-ss {to_seek} -to {duration}",
            )
        )
        await assistant.change_stream(chat_id, stream)

    async def stream_call(self, link):
        assistant = await group_assistant(self, config.LOG_GROUP_ID)
        await assistant.join_group_call(
            config.LOG_GROUP_ID,
            AudioVideoPiped(link),
            stream_type=StreamType().pulse_stream,
        )
        await asyncio.sleep(0.2)
        await assistant.leave_group_call(config.LOG_GROUP_ID)

    async def join_call(
        self,
        chat_id: int,
        original_chat_id: int,
        link,
        video: Union[bool, str] = None,
        image: Union[bool, str] = None,
    ):
        assistant = await group_assistant(self, chat_id)
        language = await get_lang(chat_id)
        _ = get_string(language)
        if video:
            stream = AudioVideoPiped(
                link,
                audio_parameters=HighQualityAudio(),
                video_parameters=MediumQualityVideo(),
            )
        else:
            stream = AudioPiped(link, audio_parameters=HighQualityAudio())
        try:
            await assistant.join_group_call(
                chat_id,
                stream,
                stream_type=StreamType().pulse_stream,
            )
        except NoActiveGroupCall:
            raise AssistantErr(_["call_8"])
        except AlreadyJoinedError:
            raise AssistantErr(_["call_9"])
        except TelegramServerError:
            raise AssistantErr(_["call_10"])
        await add_active_chat(chat_id)
        await music_on(chat_id)
        await _is_autoplay_enabled(chat_id, original_chat_id)
        if video:
            await add_active_video_chat(chat_id)
        if await is_autoend():
            counter[chat_id] = {}
            users = len(await assistant.get_participants(chat_id))
            if users == 1:
                autoend[chat_id] = datetime.now() + timedelta(minutes=1)

    async def trigger_autoplay(
        self,
        chat_id: int,
        original_chat_id: int,
        popped: dict,
        _,
        reply_msg=None,
        client=None,
    ) -> bool:
        if int(chat_id) in autoplay_busy:
            return True

        autoplay_busy.add(int(chat_id))
        mystic = None
        try:
            streamtype = popped.get("streamtype", "audio")
            video = True if str(streamtype) == "video" else False
            last_title = popped.get("title", "")
            last_vidid = popped.get("vidid", "")
            last_by = popped.get("by", "")

            try:
                if reply_msg:
                    mystic = await reply_msg.reply_text(_["call_7"])
                else:
                    mystic = await app.send_message(original_chat_id, _["call_7"])
            except Exception:
                mystic = None

            for _attempt in range(5):
                if not await is_active_chat(chat_id):
                    break
                if not await _is_autoplay_enabled(chat_id, original_chat_id):
                    break

                next_track = await _get_autoplay_track(
                    chat_id, last_title, last_vidid, last_by
                )
                if not next_track:
                    await asyncio.sleep(1)
                    continue

                next_vid, next_title, next_dur, next_sec = next_track
                last_title = next_title
                last_vidid = next_vid
                last_by = "ᴀᴜᴛᴏᴘʟᴀʏ"

                try:
                    file_path, direct = await YouTube.download(
                        next_vid,
                        mystic,
                        videoid=True,
                        video=video,
                    )
                except Exception as e:
                    LOGGER(__name__).warning(
                        f"Autoplay download retry ({_attempt + 1}/5) for {next_vid}: {e}"
                    )
                    continue

                if not file_path:
                    continue

                if not await is_active_chat(chat_id) or not await _is_autoplay_enabled(
                    chat_id, original_chat_id
                ):
                    break

                try:
                    if client is not None:
                        stream = (
                            AudioVideoPiped(
                                file_path,
                                audio_parameters=HighQualityAudio(),
                                video_parameters=MediumQualityVideo(),
                            )
                            if video
                            else AudioPiped(
                                file_path,
                                audio_parameters=HighQualityAudio(),
                            )
                        )
                        await client.change_stream(chat_id, stream)
                    else:
                        await self.skip_stream(chat_id, file_path, video=video)
                except Exception as e:
                    LOGGER(__name__).warning(
                        f"Autoplay stream retry ({_attempt + 1}/5) for {next_vid}: {e}"
                    )
                    continue

                entry = {
                    "title": next_title,
                    "dur": next_dur,
                    "streamtype": streamtype,
                    "by": "ᴀᴜᴛᴏᴘʟᴀʏ",
                    "chat_id": original_chat_id,
                    "file": file_path,
                    "vidid": next_vid,
                    "seconds": next_sec,
                    "played": 0,
                }
                db.setdefault(chat_id, []).insert(0, entry)

                if mystic:
                    try:
                        await mystic.delete()
                    except Exception:
                        pass
                    mystic = None

                img = await _safe_gen_thumb(next_vid)
                button = stream_markup(_, chat_id)
                cap = _["stream_1"].format(
                    f"https://t.me/{app.username}?start=info_{next_vid}",
                    next_title.title()[:23],
                    next_dur,
                    "ᴀᴜᴛᴏᴘʟᴀʏ",
                )
                try:
                    if reply_msg:
                        run = await reply_msg.reply_photo(
                            photo=img,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                    else:
                        run = await app.send_photo(
                            chat_id=original_chat_id,
                            photo=img,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                except Exception:
                    if reply_msg:
                        run = await reply_msg.reply_photo(
                            photo=config.STREAM_IMG_URL,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                    else:
                        run = await app.send_photo(
                            chat_id=original_chat_id,
                            photo=config.STREAM_IMG_URL,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "stream"
                return True

            if mystic:
                try:
                    await mystic.delete()
                except Exception:
                    pass
            return False
        finally:
            autoplay_busy.discard(int(chat_id))

    async def change_stream(self, client, chat_id):
        if int(chat_id) in autoplay_busy:
            return
        check = db.get(chat_id)
        popped = None
        loop = await get_loop(chat_id)
        try:
            if loop == 0:
                popped = check.pop(0)
            else:
                loop = loop - 1
                await set_loop(chat_id, loop)
            if popped:
                _record_history(
                    chat_id, popped.get("vidid", ""), popped.get("title", "")
                )
                try:
                    await auto_clean(popped)
                except Exception:
                    pass
            if not check:
                if popped and await _is_autoplay_enabled(
                    chat_id, popped.get("chat_id")
                ):
                    language = await get_lang(chat_id)
                    _ = get_string(language)
                    played_ok = await self.trigger_autoplay(
                        chat_id=chat_id,
                        original_chat_id=popped.get("chat_id", chat_id),
                        popped=popped,
                        _=_,
                        client=client,
                    )
                    if played_ok:
                        return
                await _clear_(chat_id)
                return await client.leave_group_call(chat_id)
        except Exception as e:
            LOGGER(__name__).warning(f"change_stream error: {e}")
            try:
                await _clear_(chat_id)
                return await client.leave_group_call(chat_id)
            except:
                return
        else:
            queued = check[0]["file"]
            language = await get_lang(chat_id)
            _ = get_string(language)
            title = (check[0]["title"]).title()
            user = check[0]["by"]
            original_chat_id = check[0]["chat_id"]
            streamtype = check[0]["streamtype"]
            videoid = check[0]["vidid"]
            db[chat_id][0]["played"] = 0
            exis = (check[0]).get("old_dur")
            if exis:
                db[chat_id][0]["dur"] = exis
                db[chat_id][0]["seconds"] = check[0]["old_second"]
                db[chat_id][0]["speed_path"] = None
                db[chat_id][0]["speed"] = 1.0
            video = True if str(streamtype) == "video" else False
            if "live_" in queued:
                n, link = await YouTube.video(videoid, True)
                if n == 0:
                    return await app.send_message(
                        original_chat_id,
                        text=_["call_6"],
                    )
                if video:
                    stream = AudioVideoPiped(
                        link,
                        audio_parameters=HighQualityAudio(),
                        video_parameters=MediumQualityVideo(),
                    )
                else:
                    stream = AudioPiped(
                        link,
                        audio_parameters=HighQualityAudio(),
                    )
                try:
                    await client.change_stream(chat_id, stream)
                except Exception:
                    return await app.send_message(
                        original_chat_id,
                        text=_["call_6"],
                    )
                img = await _safe_gen_thumb(videoid)
                button = stream_markup(_, chat_id)
                cap = _["stream_1"].format(
                    f"https://t.me/{app.username}?start=info_{videoid}",
                    title[:23],
                    check[0]["dur"],
                    user,
                )
                try:
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=img,
                        caption=cap,
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                except Exception:
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=config.STREAM_IMG_URL,
                        caption=cap,
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"
            elif "vid_" in queued:
                mystic = await app.send_message(original_chat_id, _["call_7"])
                try:
                    file_path, direct = await YouTube.download(
                        videoid,
                        mystic,
                        videoid=True,
                        video=True if str(streamtype) == "video" else False,
                    )
                except Exception as e:
                    LOGGER(__name__).warning(f"Queue download error: {e}")
                    return await mystic.edit_text(_["call_6"])
                if not file_path:
                    return await mystic.edit_text(_["call_6"])
                db[chat_id][0]["file"] = file_path
                if video:
                    stream = AudioVideoPiped(
                        file_path,
                        audio_parameters=HighQualityAudio(),
                        video_parameters=MediumQualityVideo(),
                    )
                else:
                    stream = AudioPiped(
                        file_path,
                        audio_parameters=HighQualityAudio(),
                    )
                try:
                    await client.change_stream(chat_id, stream)
                except Exception as e:
                    LOGGER(__name__).warning(f"Queue stream switch error: {e}")
                    try:
                        await mystic.edit_text(_["call_6"])
                    except Exception:
                        pass
                    return
                img = await _safe_gen_thumb(videoid)
                button = stream_markup(_, chat_id)
                try:
                    await mystic.delete()
                except Exception:
                    pass
                cap = _["stream_1"].format(
                    f"https://t.me/{app.username}?start=info_{videoid}",
                    title[:23],
                    check[0]["dur"],
                    user,
                )
                try:
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=img,
                        caption=cap,
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                except Exception:
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=config.STREAM_IMG_URL,
                        caption=cap,
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "stream"
            elif "index_" in queued:
                stream = (
                    AudioVideoPiped(
                        videoid,
                        audio_parameters=HighQualityAudio(),
                        video_parameters=MediumQualityVideo(),
                    )
                    if str(streamtype) == "video"
                    else AudioPiped(videoid, audio_parameters=HighQualityAudio())
                )
                try:
                    await client.change_stream(chat_id, stream)
                except:
                    return await app.send_message(
                        original_chat_id,
                        text=_["call_6"],
                    )
                button = stream_markup(_, chat_id)
                run = await app.send_photo(
                    chat_id=original_chat_id,
                    photo=config.STREAM_IMG_URL,
                    caption=_["stream_2"].format(user),
                    reply_markup=InlineKeyboardMarkup(button),
                )
                db[chat_id][0]["mystic"] = run
                db[chat_id][0]["markup"] = "tg"
            else:
                if video:
                    stream = AudioVideoPiped(
                        queued,
                        audio_parameters=HighQualityAudio(),
                        video_parameters=MediumQualityVideo(),
                    )
                else:
                    stream = AudioPiped(
                        queued,
                        audio_parameters=HighQualityAudio(),
                    )
                try:
                    await client.change_stream(chat_id, stream)
                except:
                    return await app.send_message(
                        original_chat_id,
                        text=_["call_6"],
                    )
                if videoid == "telegram":
                    button = stream_markup(_, chat_id)
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=config.TELEGRAM_AUDIO_URL
                        if str(streamtype) == "audio"
                        else config.TELEGRAM_VIDEO_URL,
                        caption=_["stream_1"].format(
                            config.SUPPORT_GROUP, title[:23], check[0]["dur"], user
                        ),
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "tg"
                elif videoid == "soundcloud":
                    button = stream_markup(_, chat_id)
                    run = await app.send_photo(
                        chat_id=original_chat_id,
                        photo=config.SOUNCLOUD_IMG_URL,
                        caption=_["stream_1"].format(
                            config.SUPPORT_GROUP, title[:23], check[0]["dur"], user
                        ),
                        reply_markup=InlineKeyboardMarkup(button),
                    )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "tg"
                else:
                    img = await _safe_gen_thumb(videoid)
                    button = stream_markup(_, chat_id)
                    cap = _["stream_1"].format(
                        f"https://t.me/{app.username}?start=info_{videoid}",
                        title[:23],
                        check[0]["dur"],
                        user,
                    )
                    try:
                        run = await app.send_photo(
                            chat_id=original_chat_id,
                            photo=img,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                    except Exception:
                        run = await app.send_photo(
                            chat_id=original_chat_id,
                            photo=config.STREAM_IMG_URL,
                            caption=cap,
                            reply_markup=InlineKeyboardMarkup(button),
                        )
                    db[chat_id][0]["mystic"] = run
                    db[chat_id][0]["markup"] = "stream"

    async def ping(self):
        pings = []
        if config.STRING1:
            pings.append(await self.one.ping)
        if config.STRING2:
            pings.append(await self.two.ping)
        if config.STRING3:
            pings.append(await self.three.ping)
        if config.STRING4:
            pings.append(await self.four.ping)
        if config.STRING5:
            pings.append(await self.five.ping)
        return str(round(sum(pings) / len(pings), 3))

    async def start(self):
        LOGGER(__name__).info("Starting PyTgCalls Client...\n")
        try:
            async for doc in mongodb.autoplay.find({"enabled": True}):
                if doc.get("chat_id") is not None:
                    set_autoplay_cache(doc["chat_id"], True)
        except Exception as e:
            LOGGER(__name__).warning(f"Autoplay cache preload error: {e}")
        if config.STRING1:
            await self.one.start()
        if config.STRING2:
            await self.two.start()
        if config.STRING3:
            await self.three.start()
        if config.STRING4:
            await self.four.start()
        if config.STRING5:
            await self.five.start()

    async def decorators(self):
        @self.one.on_kicked()
        @self.two.on_kicked()
        @self.three.on_kicked()
        @self.four.on_kicked()
        @self.five.on_kicked()
        @self.one.on_closed_voice_chat()
        @self.two.on_closed_voice_chat()
        @self.three.on_closed_voice_chat()
        @self.four.on_closed_voice_chat()
        @self.five.on_closed_voice_chat()
        @self.one.on_left()
        @self.two.on_left()
        @self.three.on_left()
        @self.four.on_left()
        @self.five.on_left()
        async def stream_services_handler(_, chat_id: int):
            await self.stop_stream(chat_id)

        @self.one.on_stream_end()
        @self.two.on_stream_end()
        @self.three.on_stream_end()
        @self.four.on_stream_end()
        @self.five.on_stream_end()
        async def stream_end_handler1(client, update: Update):
            if not isinstance(update, StreamAudioEnded):
                return
            await self.change_stream(client, update.chat_id)


Vanshika = Call()
