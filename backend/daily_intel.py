"""
PETTR Daily Intelligence & Date-Aware Tagline Engine
Generates and caches daily typewriter lines via LLM at midnight and on demand,
with curated aerospace/engineering historical milestones and non-duplication safeguards.
"""

import os
import re
import json
import logging
import asyncio
import datetime
import random
from pathlib import Path
from typing import Dict, Any, List, Optional, Union, Tuple
import httpx
from config.config import get_or_create_config, get_user_profile
from backend import database

logger = logging.getLogger("pettr.daily_intel")

# Curated World, Science, Computing, Engineering & Space Milestones by (Month, Day)
from backend.historical_data import HISTORICAL_MILESTONES

CALENDAR_FUN_FACTS = [
    "1971: Ray Tomlinson sent the very first network email across ARPANET using the '@' symbol.",
    "1958: Dr. William Chardack and Wilson Greatbatch implanted the world's first internal cardiac pacemaker.",
    "1969: The Apollo 11 guidance computer operated on just 4KB of RAM and 72KB of ROM.",
    "1977: Voyager 1 carries the Golden Record, preserving sounds, music, and images of Earth for deep space.",
    "1991: Tim Berners-Lee opened the World Wide Web to the public from his NeXT workstation at CERN.",
    "1879: Thomas Edison perfected the long-lasting incandescent light bulb filament after thousands of trials.",
    "1908: Melitta Bentz invented the paper coffee filter using brass foil and her son's blotting paper.",
    "1903: The Wright brothers' first flight lasted 12 seconds and covered 120 feet.",
    "1968: Douglas Engelbart demonstrated the mouse, hypertext, and video calling in 'The Mother of All Demos'.",
    "1928: Alexander Fleming discovered penicillin after returning from holiday to a contaminated petri dish.",
    "1984: Kathryn Sullivan became the first American woman to perform a spacewalk aboard Challenger STS-41-G.",
    "1957: Sputnik 1 transmitted its iconic radio beacon at 20.005 MHz for 21 days straight.",
    "1965: Alexei Leonov became the first human to conduct an EVA spacewalk, lasting 12 minutes.",
    "1981: Space Shuttle Columbia launched on STS-1, the first reusable orbital spacecraft flight.",
    "1968: Apollo 8 astronauts captured 'Earthrise', shifting humanity's perspective on our fragile home.",
    "1997: IBM's Deep Blue computer defeated world chess champion Garry Kasparov in a six-game match.",
    "1947: Chuck Yeager piloted the Bell X-1 past Mach 1.05, shattering the sound barrier.",
    "1986: Voyager 2 flew within 50,600 miles of Uranus, discovering 10 new moons.",
    "1989: Voyager 2 swept past Neptune and detected high-speed 1,300 mph supersonic winds.",
    "1954: Roger Bannister ran the first sub-four-minute mile (3:59.4) at Iffley Road Track.",
    "1976: The Cray-1 supercomputer was installed at Los Alamos, setting a new benchmark for scientific computing.",
    "1990: Voyager 1 captured the Pale Blue Dot photograph from 3.7 billion miles away.",
    "1960: Theodore Maiman operated the world's first working optical laser using a synthetic ruby crystal.",
    "1975: The Apollo-Soyuz Test Project completed the first joint international crewed space docking.",
    "1939: The first operational jet aircraft, the Heinkel He 178, completed its maiden flight.",
    "1945: The ENIAC electronic general-purpose computer was fully assembled at the University of Pennsylvania.",
    "2021: Ingenuity achieved the first powered, controlled flight on another world aboard Mars.",
    "2022: James Webb Space Telescope deployed its 21-foot gold-coated beryllium mirror at Lagrange Point 2."
]

def get_historical_milestones_for_date(target_date: datetime.date) -> List[str]:
    """Returns a list of curated historical milestones for the target calendar date."""
    month, day = target_date.month, target_date.day
    val = HISTORICAL_MILESTONES.get((month, day))
    if val:
        if isinstance(val, list):
            return list(val)
        return [val]
    day_of_year = target_date.timetuple().tm_yday
    return [CALENDAR_FUN_FACTS[day_of_year % len(CALENDAR_FUN_FACTS)]]

def get_historical_milestones_for_period(
    target_date: datetime.date,
    period: Optional[str] = None,
) -> List[str]:
    """
    Returns curated verified historical milestones partitioned cleanly by diurnal period
    (dawn, afternoon, evening, night) so each period has >= 2 distinct date-accurate facts.
    """
    candidates = get_historical_milestones_for_date(target_date)
    if not period or len(candidates) < 8:
        return candidates

    norm = period.strip().lower()
    alias = {
        "morning": "dawn",
        "wee_hours": "night",
        "golden": "evening",
        "golden hour": "evening",
    }
    norm = alias.get(norm, norm)
    slot_map = {"dawn": 0, "afternoon": 1, "evening": 2, "night": 3}
    slot = slot_map.get(norm)
    if slot is None:
        return candidates
    sliced = [candidates[i] for i in range(slot, len(candidates), 4)]
    return sliced if len(sliced) >= 2 else candidates


def _compute_diurnal_fact_slot(period: str, hour: int, minute: int, count: int) -> Tuple[int, int]:
    """
    Partitions a diurnal period's minute span evenly across `count` facts and returns
    (slot_index, seconds_until_next_change). Matches get_diurnal_period() hour boundaries.
    """
    if count <= 1:
        return 0, 3600
    h = max(0, min(23, int(hour)))
    m = max(0, min(59, int(minute)))
    p = (period or "dawn").strip().lower()
    if p == "dawn":
        elapsed_min = max(0, min(359, (h - 6) * 60 + m))
        total_min = 360
    elif p == "afternoon":
        elapsed_min = max(0, min(299, (h - 12) * 60 + m))
        total_min = 300
    elif p == "evening":
        elapsed_min = max(0, min(239, (h - 17) * 60 + m))
        total_min = 240
    else:
        offset_h = (h - 21) % 24
        elapsed_min = max(0, min(539, offset_h * 60 + m))
        total_min = 540
    slot_len = total_min / float(count)
    slot_idx = min(count - 1, max(0, int(elapsed_min / slot_len)))
    next_boundary_min = (slot_idx + 1) * slot_len
    secs_left = max(30, int(round((next_boundary_min - elapsed_min) * 60)))
    return slot_idx, secs_left


def get_historical_milestone_or_fact(
    target_date: datetime.date,
    avoid_fact: Optional[str] = None,
    period: Optional[str] = None,
    client_hour: Optional[int] = None,
    client_minute: Optional[int] = None,
) -> str:
    """Returns a historical milestone for target_date evenly rotated across the diurnal window."""
    candidates = get_historical_milestones_for_period(target_date, period) if period else get_historical_milestones_for_date(target_date)
    if avoid_fact:
        different = [c for c in candidates if c.strip().lower() != avoid_fact.strip().lower()]
        if different:
            return random.choice(different)
        all_for_day = get_historical_milestones_for_date(target_date)
        different_day = [c for c in all_for_day if c.strip().lower() != avoid_fact.strip().lower()]
        if different_day:
            return random.choice(different_day)
    if period and client_hour is not None and len(candidates) > 1:
        minute_val = 0 if client_minute is None else client_minute
        slot_idx, _ = _compute_diurnal_fact_slot(period, client_hour, minute_val, len(candidates))
        return candidates[slot_idx]
    return candidates[0]

# Day of week momentum taglines
DAY_OF_WEEK_INTEL = {
    0: "Monday momentum: Set the baseline, organise the week, and tackle priority objectives.",
    1: "Tuesday trajectory: High-efficiency execution across core projects and coursework.",
    2: "Wednesday midpoint: Mid-week telemetry review, steady pacing, and errand clearing.",
    3: "Thursday focus: Deep work sprint before the weekly wrap-up.",
    4: "Friday finish: Finalise key deliverables and close out open loops for the weekend.",
    5: "Saturday craft: Personal tinker projects, reading, maintenance, and flow.",
    6: "Sunday debrief: Rest, reflect, reset the mission clock, and plan ahead."
}

MORNING_KEYWORDS = [
    "good morning", "morning", "first coffee", "morning coffee", "dawn", "sunrise",
    "kick off", "kickstart", "start strong", "start today", "start the day", "starting today",
    "early start", "early hours", "rise and shine", "wake up", "am sprint"
]

AFTERNOON_KEYWORDS = [
    "good afternoon", "afternoon", "midday", "lunch", "post-lunch",
    "halfway through", "afternoon sprint", "midday boost", "midday check-in", "power through the afternoon",
    "working hard or hardly working"
]

EVENING_KEYWORDS = [
    "good evening", "evening", "wrap it up", "wrap up", "wrapping up",
    "wind down", "winding down", "call it a day", "landing", "rest soon",
    "relax", "sign off", "signing off", "close out the day", "close out today", "end of day",
    "eod", "bedtime", "smooth landing", "evening debrief", "time to unwind"
]

WEE_HOURS_KEYWORDS = [
    "wee hours", "small hours", "dead of night", "witching hour", "past midnight",
    "stillness of the night", "undisturbed focus", "nocturnal hyperfocus"
]

NIGHT_KEYWORDS = [
    "midnight", "night owl", "quiet hours", "late night", "burn the midnight oil",
    "burning the midnight oil", "sleep soon", "rest your eyes", "recharge batteries"
]

def filter_phrases_for_diurnal_window(
    phrases: List[str],
    client_hour: Optional[int],
    target_date: Optional[datetime.date] = None,
    user_name: str = "User",
    supplement_curated: bool = True
) -> List[str]:
    """
    Filters out typewriter phrases that contradict the client's current time of day.
    Supplements with appropriate curated phrases if filtering leaves fewer than 3 lines (unless supplement_curated is False).
    """
    if client_hour is None or not phrases:
        return list(phrases)

    hour = client_hour % 24
    is_dawn = 6 <= hour < 12
    is_afternoon = 12 <= hour < 17
    is_evening = 17 <= hour < 21
    is_night = hour >= 21 or hour < 6

    filtered = []
    for p in phrases:
        if not isinstance(p, str):
            continue
        lower = p.lower()
        if not is_night and any(k in lower for k in WEE_HOURS_KEYWORDS):
            continue
        if not is_dawn and any(k in lower for k in MORNING_KEYWORDS):
            continue
        if not is_afternoon and any(k in lower for k in AFTERNOON_KEYWORDS):
            continue
        if not is_evening and any(k in lower for k in EVENING_KEYWORDS):
            continue
        if not is_night and any(k in lower for k in NIGHT_KEYWORDS):
            continue
        filtered.append(p)

    if supplement_curated and len(filtered) < 3:
        curated = get_curated_phrases(target_date or datetime.date.today(), user_name, client_hour=hour)
        for c in curated:
            if c not in filtered:
                filtered.append(c)
            if len(filtered) >= 5:
                break

    return filtered

def count_words_excluding_name(text: str, user_name: str) -> int:
    """Helper counting words in greeting line excluding user display name (including multi-word name parts)."""
    if not text:
        return 0
    import re
    cleaned = text
    if user_name:
        cleaned = re.sub(re.escape(user_name), "", cleaned, flags=re.IGNORECASE)
        for part in user_name.split():
            if len(part) >= 2:
                cleaned = re.sub(rf'\b{re.escape(part)}\b', "", cleaned, flags=re.IGNORECASE)
    words = [w for w in re.split(r'\s+', cleaned.strip()) if w]
    return len(words)

MAJOR_HOLIDAYS = {
    # Fixed annual holidays (month, day)
    (1, 1): {"id": "new_year", "name": "New Year's Day", "icon": "✨", "theme": "new year fireworks, fresh laughter, sparkling horizons, and joyful celebration"},
    (2, 14): {"id": "valentines", "name": "Valentine's Day", "icon": "💖", "theme": "warmth, roses, chocolate indulgences, affection, and cherished company"},
    (3, 17): {"id": "st_patricks", "name": "St. Patrick's Day", "icon": "☘️", "theme": "emerald clovers, folklore, music, and lively good fortune"},
    (4, 22): {"id": "earth_day", "name": "Earth Day", "icon": "🌍", "theme": "wild forests, deep oceans, sunlit skies, and wonder for our blue planet"},
    (6, 21): {"id": "midsummer", "name": "Summer Solstice", "icon": "☀️", "theme": "longest sunlit day, fireflies at dusk, warm breezes, and unhurried joy"},
    (8, 9): {"id": "sg_national_day", "name": "Singapore National Day", "icon": "🇸🇬", "theme": "Majulah Singapura, bay fireworks, red-and-white spirit, and shared celebration"},
    (10, 31): {"id": "halloween", "name": "Halloween", "icon": "🎃", "theme": "glowing jack-o'-lanterns, autumn chill, spooky stories, sweets, and playful mystery"},
    (12, 24): {"id": "christmas_eve", "name": "Christmas Eve", "icon": "🎄", "theme": "twinkling fairy lights, warm cocoa, cinnamon scents, and festive anticipation"},
    (12, 25): {"id": "christmas", "name": "Christmas Day", "icon": "🎄", "theme": "Merry Christmas, warm hearths, unhurried feasting, and peaceful holiday joy"},
    (12, 26): {"id": "boxing_day", "name": "Boxing Day", "icon": "🎁", "theme": "cosy blankets, festive leftovers, quiet strolling, and unhurried rest"},
    (12, 31): {"id": "new_years_eve", "name": "New Year's Eve", "icon": "🥂", "theme": "sparkling toasts, fireworks over the water, nostalgia, and welcoming tomorrow"}
}

# Movable holiday windows 2025-2029 (year, start_month, start_day, end_month, end_day, info)
MOVABLE_HOLIDAYS = [
    # Lunar New Year
    (2025, 1, 28, 1, 30, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2026, 2, 16, 2, 18, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2027, 2, 5, 2, 7, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2028, 1, 26, 1, 28, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2029, 2, 13, 2, 15, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2030, 2, 2, 2, 4, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2031, 1, 22, 1, 24, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    (2032, 2, 10, 2, 12, {"id": "cny", "name": "Lunar New Year", "icon": "🏮", "theme": "crimson lanterns, reunion feasts, tangerine luck, and lively lion dances"}),
    # Easter Weekend
    (2025, 4, 18, 4, 21, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2026, 4, 3, 4, 6, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2027, 3, 26, 3, 29, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2028, 4, 14, 4, 17, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2029, 3, 30, 4, 2, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2030, 4, 19, 4, 22, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2031, 4, 11, 4, 14, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    (2032, 3, 26, 3, 29, {"id": "easter", "name": "Easter", "icon": "🌸", "theme": "pastel spring blossoms, orchard strolls, sweet treats, and gentle renewal"}),
    # Mid-Autumn Festival
    (2025, 10, 6, 10, 6, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2026, 9, 25, 9, 25, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2027, 9, 15, 9, 15, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2028, 10, 3, 10, 3, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2029, 9, 22, 9, 22, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2030, 9, 12, 9, 12, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2031, 10, 1, 10, 1, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    (2032, 9, 19, 9, 19, {"id": "mid_autumn", "name": "Mid-Autumn Festival", "icon": "🌕", "theme": "luminous harvest moon, glowing paper lanterns, mooncakes, and warm gatherings"}),
    # Diwali / Festival of Lights
    (2025, 10, 20, 10, 20, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2026, 11, 8, 11, 8, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2027, 10, 29, 10, 29, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2028, 10, 17, 10, 17, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2029, 11, 5, 11, 5, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2030, 10, 26, 10, 26, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2031, 11, 14, 11, 14, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    (2032, 11, 2, 11, 2, {"id": "diwali", "name": "Diwali", "icon": "🪔", "theme": "golden oil lamps, courtyard rangoli colours, cardamom sweets, and radiant light"}),
    # Thanksgiving
    (2025, 11, 27, 11, 27, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2026, 11, 26, 11, 26, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2027, 11, 25, 11, 25, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2028, 11, 23, 11, 23, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2029, 11, 22, 11, 22, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2030, 11, 28, 11, 28, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2031, 11, 27, 11, 27, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"}),
    (2032, 11, 25, 11, 25, {"id": "thanksgiving", "name": "Thanksgiving", "icon": "🍁", "theme": "crimson maple leaves, roasted feasts, spiced pie, and grateful company"})
]

def get_holiday_info(target_date: datetime.date) -> Optional[Dict[str, Any]]:
    """Identifies if a given date falls on or within a major festive holiday."""
    m, d = target_date.month, target_date.day
    if (m, d) in MAJOR_HOLIDAYS:
        data = dict(MAJOR_HOLIDAYS[(m, d)])
        data["badge"] = f"{data['icon']} {data['name']}"
        return data

    y = target_date.year
    for (hy, sm, sd, em, ed, info) in MOVABLE_HOLIDAYS:
        if hy == y:
            start_dt = datetime.date(y, sm, sd)
            end_dt = datetime.date(y, em, ed)
            if start_dt <= target_date <= end_dt:
                data = dict(info)
                data["badge"] = f"{data['icon']} {data['name']}"
                return data

    return None

def get_holiday_curated_phrases(holiday: Dict[str, Any], user_name: str) -> List[str]:
    """Generates celebratory, non-work holiday typewriter lines with a natural mix of user name."""
    hid = holiday.get("id", "")
    hname = holiday.get("name", "Holiday")

    if hid == "halloween":
        return [
            f"Happy Halloween, {user_name}! Let the candlelit pumpkins and playful spirits sparkle.",
            "Crisp autumn breezes carry laughter, spiced treats, and glowing porch lanterns.",
            "Put your feet up and savour spooky stories, sweet treats, and glowing embers.",
            f"Something wonderfully mysterious is brewing under the harvest moon today, {user_name}.",
            "Bats wheel overhead while friendly ghosts roam past golden autumn trees.",
            "May your Halloween be bursting with whimsical costumes, mischief, and warmth."
        ]
    elif hid in ("christmas", "christmas_eve", "boxing_day"):
        return [
            f"Merry Christmas, {user_name}! May warmth, laughter, and festive wonder fill your home.",
            "Twinkling fairy lights, spiced cocoa, and unhurried winter calm fill the air.",
            "Leave the bustle aside and enjoy cosy blankets, music, and favourite feasts.",
            f"Wishing you peaceful winter stillness and radiant holiday cheer today, {user_name}.",
            "Snowflakes drifting softly outside while warm cinnamon spices fill the kitchen.",
            "Raise a mug of something warm to good company and gentle festive magic."
        ]
    elif hid in ("new_year", "new_years_eve"):
        return [
            f"Happy New Year, {user_name}! Here is to sparkling skies and wondrous adventures ahead.",
            "Golden fireworks blossom across the harbour to welcome a fresh unwritten chapter.",
            "Take a deep breath, raise a glass, and toast the memories made.",
            f"May laughter, curiosity, and warm moments greet you around every corner, {user_name}.",
            "Fireworks shimmer above calm water as the festive countdown sparks joyful cheers.",
            "Let the year unfold slowly with generous company, wonder, and quiet joy."
        ]
    elif hid == "cny":
        return [
            f"Happy Lunar New Year, {user_name}! Wishing you abundant joy, warmth, and sunlit days.",
            "Crimson lanterns sway softly above the street as festive drumbeats fill the air.",
            f"May sweet tangerines, reunion feasts, and warm blessings brighten your table, {user_name}.",
            "Golden lion dancers leap along bustling avenues carrying laughter and festive luck.",
            "Share warm tea, crisp delicacies, and unhurried stories with everyone you love.",
            "Lantern glow reflecting over quiet waters brings blessings of harmony and peace."
        ]
    elif hid == "sg_national_day":
        return [
            f"Happy National Day, {user_name}! Celebrating vibrant skies and Lion City spirit today.",
            "Red and white banners flutter cheerfully beneath bright fireworks across the waterfront bay.",
            f"Majulah Singapura: toast good food, shared heritage, and sunny island camaraderie, {user_name}.",
            "Spectacular bursts of colour illuminate the water as neighbours cheer from below.",
            "Pause and savour iconic hawker favourites, lively parades, and warm tropical breezes.",
            "A radiant salute to home, harbour lights, and stories shared side by side."
        ]
    elif hid == "valentines":
        return [
            f"Happy Valentine's Day, {user_name}! Savor sweet indulgences, warm notes, and gentle affection.",
            "Drifting rose petals and soft candlelight turn an ordinary day effortlessly sweet.",
            f"Send a thoughtful message or share favourite chocolates with someone dear, {user_name}.",
            "Let music play slowly while golden warmth fills the room with quiet grace.",
            "Celebrations of kindness, warm embraces, and heartfelt gestures make today glow.",
            "Every small token of care adds unexpected beauty to a peaceful afternoon."
        ]
    elif hid == "st_patricks":
        return [
            f"Happy St. Patrick's Day, {user_name}! May four-leaf clovers and laughter follow you.",
            "Emerald ribbons and cheerful folk tunes bring springtime warmth into the breeze.",
            f"Wishing you bright rainbows, playful luck, and a lively pint or tea, {user_name}.",
            "Shamrocks gleam softly along the hillside under drifting spring sunlight today.",
            "Put your worries on pause and follow the music wherever cheer gathers.",
            "Emerald greens, golden gleams, and high spirits make every greeting sweeter."
        ]
    elif hid == "easter":
        return [
            f"Happy Easter, {user_name}! Soft spring blossoms and quiet pastel skies await outside.",
            "Gentle sunlit breezes wander through blooming petals and bright meadow trails today.",
            f"Enjoy sweet confections, unhurried strolls, and restful holiday calm, {user_name}.",
            "Every bud opening across the valley hints at bright warmer seasons ahead.",
            "Leave alarms untouched and linger a little longer over warm bakery treats.",
            "Playful woodland rabbits dart through dewy meadows celebrating the spring thaw."
        ]
    elif hid == "earth_day":
        return [
            f"Happy Earth Day, {user_name}! Step outdoors to breathe deep and admire wild skies.",
            "Ancient forests, sunlit coral reefs, and rolling currents hum in quiet harmony.",
            f"Take a unhurried walk beneath towering canopies and ocean winds today, {user_name}.",
            "Fireflies, sea turtles, and soaring birds remind us how rich home truly is.",
            "Pause to watch clouds drift across mountain ridges and turquoise sea canyons.",
            "Every gentle stewardship gesture honours our wild, shimmering blue planet."
        ]
    elif hid == "midsummer":
        return [
            f"Happy Summer Solstice, {user_name}! Bask in abundant sunlight and warm twilight hours.",
            "Wildflower meadows sway beneath golden rays stretching lovingly across the valley.",
            f"Stay outside past sunset with cool drinks and drifting summer fireflies, {user_name}.",
            "Warm amber horizons linger slowly over calm seas and unhurried woodland trails.",
            "Trade indoor glow for salt breezes, birdcalls, and long sunlit conversations.",
            "Midsummer warmth invites slow wandering, music outdoors, and carefree rest."
        ]
    elif hid == "mid_autumn":
        return [
            f"Happy Mid-Autumn Festival, {user_name}! Slice rich mooncakes beneath the luminous silver sky.",
            "Paper lanterns rise like gentle stars while harvest moonlight bathes quiet rooftops.",
            f"Brew fragrant oolong tea and share family folklore around lantern light, {user_name}.",
            "Golden reflections shimmer peacefully over dark waters beneath the full autumn moon.",
            "Cool breezes carry roasted tea scents and children's bobbing lantern trails.",
            "Gaze up at the full silver moon and savour tranquil reunion cheer."
        ]
    elif hid == "diwali":
        return [
            f"Happy Diwali, {user_name}! May flickering oil lamps bathe every room in golden light.",
            "Intricate doorway rangoli colours and spiced sweets welcome guests with festive joy.",
            f"Wishing you radiant sparkles, sweet mithai, and joyful laughter with loved ones, {user_name}.",
            "Golden diya flames shimmer like tiny stars along balconies and quiet courtyards.",
            "Celebratory sparks bloom across clear velvet skies in dazzling festive cascades.",
            "Peaceful radiance, rich saffron treats, and warm hospitality fill every corner."
        ]
    elif hid == "thanksgiving":
        return [
            f"Happy Thanksgiving, {user_name}! Gather close for warm autumn feasts and grateful hearts.",
            "Crimson maple leaves tumble slowly through crisp golden air across quiet hills.",
            f"Fill your plate generously and linger around warm spiced pie and laughter, {user_name}.",
            "The richest tables overflow with gratitude, old stories, and comforting aromas.",
            "Pause and savour the quiet blessing of loved ones, warmth, and fullness.",
            "Rustling autumn foliage and fireside glow invite slow, grateful conversation today."
        ]
    else:
        return [
            f"Happy {hname}, {user_name}! Leave errands waiting and savour a joyful holiday pause.",
            f"Celebrating {hname} with good music, delicious food, and unhurried festive cheer.",
            "Step away from clocks for a while and enjoy peaceful company and laughter.",
            f"A joyful holiday breeze invites slow stories, treats, and delight today, {user_name}.",
            "Fill the day with simple pleasures, favourite songs, and warm hospitality.",
            "Bask in the festive rhythm and let lingering holiday cheer take centre stage."
        ]

def _is_third_person_name_reference(line: str, user_name: str) -> bool:
    """Rejects weird third-person uses like '<Name> knows...' while permitting direct speech ('Hi <Name>, ...')."""
    if not line or not user_name:
        return False
    import re
    esc = re.escape(user_name.strip())
    if not esc:
        return False
    third_person_pats = [
        rf"\b{esc}'s\b",
        rf"\b{esc}\s+(?:knows|is|are|was|has|had|got|needs|wants|can't|cannot|won't|didn't|does|doesn't|looks|seems|went|did|thinks)\b",
        rf"\b(?:looks like|meanwhile|watch|watching|tell|told)\s+{esc}\b",
    ]
    return any(re.search(pat, line, flags=re.IGNORECASE) for pat in third_person_pats)


def _mentions_tasks_or_trivia(line: str) -> bool:
    """Rejects lines that slip into talking about PETTR tasks/deadlines or historical fun-fact trivia."""
    if not line:
        return False
    import re
    low = line.lower()
    task_or_trivia_cues = (
        "task", "tasks", "to-do", "todo list", "deadline", "deadlines", "backlog",
        "overdue", "errand", "errands", "on this day", "fun fact", "in history",
        "your queue", "your schedule",
    )
    if any(re.search(rf"\b{re.escape(cue)}\b", low) for cue in task_or_trivia_cues):
        return True
    if re.match(r"^\d{4}:", low.strip()):
        return True
    return False


def _has_forbidden_jargon(line: str) -> bool:
    """Rejects toxic positivity and unironic corporate/AI slop buzzwords."""
    if not line:
        return False
    import re
    low = line.lower()
    forbidden = (
        "delve", "leverage", "streamline", "robust", "synergy", "cadence",
        "bandwidth", "cruising altitude", "you've got this", "you got this",
        "crush it", "crush today", "make today count", "unleash your potential",
        "unlock your potential", "hustle",
    )
    return any(re.search(rf"\b{re.escape(term)}\b", low) for term in forbidden)


def _has_british_lad_slang(line: str) -> bool:
    """Rejects cliché British/Aussie pub slang and vintage 'old British man' phrasing from small models."""
    if not line:
        return False
    import re
    low = line.lower()
    banned_slang = (
        "mate", "mates", "bloke", "blokes", "bruv", "innit",
        "cheerio", "guv", "guvnor", "chap", "chaps", "blimey", "crikey", "bloody",
        "old bean", "old chap", "old sport", "old boy", "old fellow", "old pal",
        "jolly good", "tally-ho", "tally ho", "pip pip", "right-o", "righto",
        "spiffing", "good show", "pesky", "splendid", "top-notch", "top notch",
        "my good man", "dear boy", "dear chap",
    )
    return any(re.search(rf"\b{re.escape(term)}\b", low) for term in banned_slang)


def _has_first_person_persona(line: str) -> bool:
    """Rejects first-person pronouns or embodied Cazz-fox references from PETTR dashboard greetings."""
    if not line:
        return False
    import re
    low = line.lower()
    if re.search(r"\b(i|i'm|i’m|i've|i’ve|i'll|i’ll|i'd|i’d|me|my|mine|myself)\b", low):
        return True
    embodied_cues = (
        "no hands", "cooling fan", "cooling fans", "server rack", "home server",
        "3b weights", "trapped in", "claude", "gpt", "cassandra", "cazz",
    )
    return any(cue in low for cue in embodied_cues)


def _capitalise_greeting(text: str) -> str:
    """Capitalises the first alphabetical character of a greeting line cleanly."""
    s = str(text or "").strip()
    if not s:
        return s
    for idx, ch in enumerate(s):
        if ch.isalpha():
            return s[:idx] + ch.upper() + s[idx + 1:]
    return s


def _to_british_spelling(text: str) -> str:
    """Normalises common American spellings to British English after generation."""
    if not text:
        return text
    import re
    replacements = [
        (r"\bprioritiz(e|es|ed|ing|ation)\b", r"prioritis\1"),
        (r"\bcustomiz(e|es|ed|ing|ation)\b", r"customis\1"),
        (r"\borganiz(e|es|ed|ing|ation)\b", r"organis\1"),
        (r"\brecogniz(e|es|ed|ing|ation)\b", r"recognis\1"),
        (r"\bsummariz(e|es|ed|ing|ation)\b", r"summaris\1"),
        (r"\boptimiz(e|es|ed|ing|ation)\b", r"optimis\1"),
        (r"\bcategoriz(e|es|ed|ing|ation)\b", r"categoris\1"),
        (r"\brealiz(e|es|ed|ing|ation)\b", r"realis\1"),
        (r"\banalyz(e|es|ed|ing)\b", r"analys\1"),
        (r"\bcenter(s|ed|ing)?\b", lambda m: "centre" + (m.group(1) or "")),
        (r"\bfavor(s|ed|ing|ite|ites)?\b", lambda m: "favour" + (m.group(1) or "")),
        (r"\bbehaviors\b", "behaviours"),
        (r"\bbehavior\b", "behaviour"),
        (r"\bcolors\b", "colours"),
        (r"\bcolor\b", "colour"),
        (r"\bhumors\b", "humours"),
        (r"\bhumor\b", "humour"),
        (r"\bsavors\b", "savours"),
        (r"\bsavor\b", "savour"),
        (r"\bneighbors\b", "neighbours"),
        (r"\bneighbor\b", "neighbour"),
        (r"\bcanceled\b", "cancelled"),
        (r"\btraveling\b", "travelling"),
        (r"\bgray\b", "grey"),
    ]
    for pat, rep in replacements:
        text = re.sub(pat, rep, text, flags=re.IGNORECASE)
    return text


def get_curated_phrases(today: datetime.date, user_name: str, milestone: Optional[str] = None, client_hour: Optional[int] = None) -> List[str]:
    """Generates curated time-of-day one-liners in a dry, chill, cheeky, grounded voice."""
    holiday = get_holiday_info(today)
    if holiday:
        return get_holiday_curated_phrases(holiday, user_name)

    dawn_phrases = [
        f"morning {user_name} — fresh coffee pairs better with actual daylight than inbox panic",
        "amazing how every open tab from last night survived cleanly until dawn",
        "tidying a folder for five minutes does not legally count as a morning workout",
        "friendly nudge to drink a glass of water before the espresso hits",
        "fresh morning stillness outside... no need to sprint out of the gate",
        "slow mornings still count when the first move is calm and deliberate",
    ]

    afternoon_phrases = [
        f"{user_name}, iced coffee still does not qualify as actual hydration this afternoon",
        "opening a fresh browser tab only to forget why it felt urgent two seconds ago",
        "post-lunch gravity always makes two o'clock feel heavier than noon",
        "reorganising colour tags at 3pm is classic calm avoidance",
        "shoulders creeping up near the ears again — drop them and breathe",
        "steady afternoon pace... one clean push beats five frantic half-starts",
    ]

    evening_phrases = [
        f"still nursing thirty browser tabs past sunset, {user_name}?",
        "headset can come off for ten minutes once the sky shifts cooler",
        "friendly evening reminder that actual dinner exists outside the desk radius",
        "evenings stay calmer when new experiments wait for tomorrow morning",
        "warmer room light and slower tempo make late-day wrapping much kinder",
        "sip some water and ease away from shrimp posture before tonight locks in",
    ]

    night_phrases = [
        f"sleep schedules do best when the laptop lid actually shuts tonight, {user_name}",
        "late-night clarity is usually 90% stubbornness and 10% blue light",
        "quiet hours... everything else is asleep while forty dormant tabs keep glowing",
        "funny how bold 1am edits always look suspicious in broad daylight",
        "dim light, steady breath, and zero new tabs after dark",
        "save the file, drink some water, and call it a clean night soon",
    ]

    hour = (client_hour % 24) if client_hour is not None else datetime.datetime.now().hour
    if 6 <= hour < 12:
        top_phrases = list(dawn_phrases)
    elif 12 <= hour < 17:
        top_phrases = list(afternoon_phrases)
    elif 17 <= hour < 21:
        top_phrases = list(evening_phrases)
    else:
        top_phrases = list(night_phrases)

    return [_capitalise_greeting(p) for p in top_phrases]


def _build_daily_greeting_context(target_date: datetime.date, db_path: Optional[Path] = None) -> str:
    """Safely gathers a tiny rotating sample of real context (not injected into casual greeting generation)."""
    lines: List[str] = []
    date_str = target_date.isoformat()

    try:
        cfg = get_or_create_config()
        interests = cfg.get("user_interests") or cfg.get("interests")
        if isinstance(interests, list) and interests:
            picked_i = random.sample(interests, min(2, len(interests)))
            lines.append("- Saved user interests: " + ", ".join(str(x) for x in picked_i))
        elif isinstance(interests, str) and interests.strip():
            lines.append("- Saved user interests: " + interests.strip())
    except Exception:
        pass

    conn = None
    try:
        conn = database.get_connection(db_path)
        task_rows = conn.execute(
            """
            SELECT title, tier FROM tasks
            WHERE status = 'pending' AND (DATE(due_date) = DATE(?) OR due_date IS NULL)
            ORDER BY CASE tier WHEN 'focus' THEN 0 ELSE 1 END, priority_order ASC, id DESC
            LIMIT 5
            """,
            (date_str,),
        ).fetchall()
        task_titles = [r["title"].strip() for r in task_rows if r["title"] and r["title"].strip()]
        if task_titles:
            lines.append("- 1 random pending task: " + random.choice(task_titles))

        events = database.get_events_for_day(target_date, db_path=db_path)
        if events:
            ev_items = []
            for ev in events[:5]:
                t = (ev.get("event_time") or ev.get("start_time") or "").strip()[:5]
                title = (ev.get("title") or "").strip()
                if title:
                    ev_items.append(f"{title} @ {t}" if t else title)
            if ev_items:
                lines.append("- 1 scheduled event today: " + random.choice(ev_items))

        proj_rows = conn.execute(
            "SELECT name FROM projects WHERE status = 'active' ORDER BY id DESC LIMIT 5"
        ).fetchall()
        proj_names = [r["name"].strip() for r in proj_rows if r["name"] and r["name"].strip()]
        if proj_names:
            picked_p = random.sample(proj_names, min(2, len(proj_names)))
            lines.append("- Active projects/interests: " + ", ".join(picked_p))
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    return "\n".join(lines)


DAWN_TOPIC_ANGLES = [
    "waking up before morning coffee works",
    "drinking water before your next coffee",
    "yesterday's browser tabs still waiting open",
    "checking the weather through a real window",
    "easing into the morning without rushing",
    "morning silence before messages start arriving",
    "picking music before starting anything heavy",
    "stretching after sitting down at the desk",
    "feeling half awake despite getting up early",
    "deciding what sounds good for breakfast",
    "fresh morning air hitting the room",
    "tidying up one small tab before starting",
]

AFTERNOON_TOPIC_ANGLES = [
    "the post-lunch dip slowing down focus",
    "opening a new tab and forgetting why",
    "remembering iced coffee isn't hydration",
    "mid-afternoon glare hitting your screen",
    "forty browser tabs staying open all afternoon",
    "reorganising colours instead of deep work",
    "taking a quick break for water and air",
    "catching your posture slumping toward the desk",
    "headphones still on after the music stopped",
    "steady work beating frantic multitasking",
    "deciding between tea or cold water",
    "finding a calm second wind around 4pm",
]

EVENING_TOPIC_ANGLES = [
    "the sky winding down into evening outside",
    "closing half the browser tabs before night",
    "figuring out dinner instead of random snacks",
    "taking headphones off after a busy day",
    "skipping new rabbit holes after 8pm",
    "switching to warmer dimmer screen light",
    "leaving messages untouched for twenty minutes",
    "drinking water before evening gets away",
    "letting yourself unwind without guilt",
    "soft evening quiet settling across the desk",
    "stopping work cleanly so tonight feels rested",
    "putting on something calm after sunset",
]

NIGHT_TOPIC_ANGLES = [
    "staying up past a sensible bedtime",
    "screen brightness feeling too harsh at night",
    "late-night quiet after daytime pings stop",
    "saying ten more minutes three times over",
    "wandering into the kitchen past midnight",
    "2am ideas that can wait until morning",
    "closing old tabs before shutting down",
    "having a glass of water before sleep",
    "cool late-night air outside your window",
    "saving your work cleanly before zoning out",
    "letting real sleep beat another late hour",
    "heading to bed before sunrise sneaks up",
]

_LEGACY_SAMPLE_CLONES = [
    "alarm tried its best",
    "stick your head out a window",
    "post-lunch fog hitting hard",
    "43 tabs open",
    "sun clocked out",
    "brain idling at 4fps",
    "quiet hours finally kicked in",
    "took a shit in ibiza",
    "47 tabs",
    "put head to pillow sometime",
    "those assholes finally shut up",
    "ac's icy grip",
    "shambles rn",
    "peak fake productivity",
]


_SALAD_COLLISIONS = (
    ("glare", "icy"),
    ("ac's icy grip",),
    ("soup", "pixel"),
    ("flashbang", "espresso"),
)

_GRAMMAR_CONNECTORS_RE = re.compile(
    r"\b(the|a|an|to|of|in|on|at|for|by|and|or|but|with|from|into|until|before|after|"
    r"your|my|our|their|you|we|they|i|it|this|that|these|those|"
    r"am|is|are|was|were|be|been|being|do|does|did|don't|doesn't|didn't|can|can't|could|will|won't|would|"
    r"have|has|had|haven't|get|gets|got|make|makes|take|takes|keep|keeps|need|needs|want|wants|"
    r"feel|feels|look|looks|try|tries|start|starts|stop|stops|open|close|drink|hydrate|sleep|head|go|goes|"
    r"like|just|still|already|barely|not|no|only|than|too|so|very|really|actually|maybe|honestly|"
    r"you're|i'm|it's|that's|there's|what's|let's|we're|they're)\b",
    re.I,
)


def _is_nonsense_word_salad(candidate: str) -> bool:
    """Rejects fragmented noun-mashups or incoherent word combinations lacking clear meaning."""
    s = (candidate or "").strip()
    low = s.lower()
    if any(all(term in low for term in grp) for grp in _SALAD_COLLISIONS):
        return True
    words = re.findall(r"[a-zA-Z0-9']+", s)
    if len(words) < 3:
        return True
    # Longer lines without at least 2 connectors/verbs/pronouns are usually stacked-noun mashups
    connector_hits = len(_GRAMMAR_CONNECTORS_RE.findall(s))
    if len(words) >= 6 and connector_hits < 2:
        return True
    # Reject heavy punchline/hashtag noise or awkward colon-stacked slogans
    if s.count("#") > 0 or s.count(":") > 1 or s.count("|") > 0:
        return True
    return False


def _is_repetitive_or_template_clone(candidate: str, existing: List[str]) -> bool:
    import re
    low = (candidate or "").strip().lower()
    if not low:
        return True
    if any(stem in low for stem in _LEGACY_SAMPLE_CLONES):
        return True
    c_tokens = {w for w in re.findall(r"[a-z0-9']+", low) if len(w) > 2}
    if not c_tokens:
        return False
    for prev in existing:
        p_low = (prev or "").strip().lower()
        if p_low == low:
            return True
        p_tokens = {w for w in re.findall(r"[a-z0-9']+", p_low) if len(w) > 2}
        if not p_tokens:
            continue
        inter = len(c_tokens & p_tokens)
        union = len(c_tokens | p_tokens)
        if union > 0 and (inter / union) >= 0.52:
            return True
    return False


async def generate_llm_typewriter_lines(target_date: datetime.date,
                                       user_name: str,
                                       milestone_info: Optional[str] = None,
                                       timeout_seconds: float = 30.0,
                                       client_hour: Optional[int] = None,
                                       avoid_fact: Optional[str] = None,
                                       db_path: Optional[Path] = None) -> Optional[Any]:
    """
    Prompts the local LLM to generate 5 pithy, chill, time-of-day one-liner greetings.
    Uses rotating topic angles per request (never static joke samples) + originality filtering
    so consecutive generations stay varied and fresh.
    """
    config = get_or_create_config()

    candidate_urls = []
    if os.environ.get("OLLAMA_URL"):
        candidate_urls.append(os.environ["OLLAMA_URL"])
    if config.get("ollama_url"):
        candidate_urls.append(config["ollama_url"])
    for default_url in ["http://host.docker.internal:11434", "http://localhost:11434", "http://127.0.0.1:11434", "http://172.17.0.1:11434"]:
        if default_url not in candidate_urls:
            candidate_urls.append(default_url)

    target_model = os.environ.get("OLLAMA_MODEL") or config.get("ollama_model") or config.get("active_llm") or "llama3.2:3b"

    date_str = target_date.strftime("%A, %B %d, %Y")
    h = (client_hour % 24) if client_hour is not None else datetime.datetime.now().hour
    period_key_slug = get_diurnal_period(h)
    if 6 <= h < 12:
        period_name = "Dawn"
        angle_pool = DAWN_TOPIC_ANGLES
    elif 12 <= h < 17:
        period_name = "Afternoon"
        angle_pool = AFTERNOON_TOPIC_ANGLES
    elif 17 <= h < 21:
        period_name = "Evening"
        angle_pool = EVENING_TOPIC_ANGLES
    else:
        period_name = "Night"
        angle_pool = NIGHT_TOPIC_ANGLES

    picked_angles = random.sample(angle_pool, 5)
    angles_block = "\n".join(f"{i+1}. {ang}" for i, ang in enumerate(picked_angles))

    prior_phrases: List[str] = []
    try:
        cached_prev = database.get_daily_typewriter_cache(f"{target_date.strftime('%Y-%m-%d')}_{period_key_slug}", db_path)
        if cached_prev and isinstance(cached_prev.get("phrases"), list):
            prior_phrases = [str(p) for p in cached_prev["phrases"] if p]
    except Exception:
        pass
    avoid_recent_block = ""
    if prior_phrases:
        avoid_recent_block = "\nDo NOT reuse or lightly reword these previous lines:\n- " + "\n- ".join(prior_phrases[:5]) + "\n"

    holiday_info = get_holiday_info(target_date)
    holiday_block = ""
    if holiday_info:
        holiday_block = (
            f"\nHOLIDAY MODE ACTIVE — Today is {holiday_info['name']} ({holiday_info['icon']}). "
            f"All 5 lines should casually celebrate {holiday_info['name']} ({holiday_info['theme']}) "
            "— DO NOT push work, deadlines, or errands.\n"
        )

    system_prompt = (
        f"You are writing 5 short dashboard greeting lines for {user_name} from the perspective of PETTR itself.\n"
        "Perspective & Identity (CRITICAL):\n"
        "- PETTR is a calm, non-corporeal software workspace — NOT an embodied character or AI fox (that is Cazz, never PETTR).\n"
        "- NEVER speak in first person: strictly FORBIDDEN to use 'I', 'me', 'my', 'mine', 'I'm', 'I've', 'we', 'us', or 'our'.\n"
        "- Address the user naturally in plain, complete English sentences using 'you'/'your' or direct everyday observations.\n"
        "Clarity & Tone Rules (VERY IMPORTANT):\n"
        "- Write clean, grounded, relatable one-liners (6-14 words). Every line MUST make literal, clear everyday sense.\n"
        "- NEVER stack unrelated metaphors, random nouns, or cryptic word combinations just to sound clever.\n"
        "- Keep a dry, warm, understated tone with natural contractions ('you're', 'it's', 'don't'); skip trailing periods when casual.\n"
        "- NEVER use British slang ('mate', 'bloke', 'bruv', 'innit', 'cheers', 'chap', 'lad', 'bloody').\n"
        "- Zero corporate fluff or forced cheerfulness ('delve', 'leverage', 'streamline', 'robust', 'You got this!').\n"
        "- Spelling convention ONLY: British English spelling (colour, organise, centre, favour, realise).\n"
        f"- Use '{user_name}' directly in at most 1 line (never refer to them in third person).\n"
        "- Never mention tasks, deadlines, schedules, or historical facts.\n"
        'Return ONLY valid JSON: {"phrases": ["line 1", "line 2", "line 3", "line 4", "line 5"]}.'
    )

    user_prompt = (
        f"Period: {period_name}\n"
        f"Date: {date_str}\n"
        f"User name: {user_name}\n"
        f"{holiday_block}"
        f"{avoid_recent_block}\n"
        f"Write 5 plain, relatable, clearly worded {period_name} lines from PETTR (zero I/me/my pronouns) inspired loosely by each topic:\n"
        f"{angles_block}\n\n"
        "Rules:\n"
        f"- Fit {period_name} only (never mention another time of day).\n"
        "- Plain, clear English you would actually say aloud — no forced metaphors or weird noun stacking.\n"
        "- Global English only (zero British slang) with British spelling.\n"
        f"- Use 'you'; reserve '{user_name}' for at most 1 line.\n"
        "- Zero mentions of tasks, deadlines, or trivia.\n\n"
        'Return ONLY JSON: {"phrases": ["...", "...", "...", "...", "..."]}'
    )

    for ollama_url in candidate_urls:
        try:
            model_name = target_model
            async with httpx.AsyncClient(timeout=httpx.Timeout(4.0, connect=2.0)) as probe_client:
                tags_resp = await probe_client.get(f"{ollama_url}/api/tags")
                if tags_resp.status_code == 200:
                    tags_data = tags_resp.json()
                    available_models = [m.get("name") for m in tags_data.get("models", []) if m.get("name")]
                    if available_models:
                        if model_name not in available_models and not any(model_name in am for am in available_models):
                            model_name = available_models[0]

            payload = {
                "model": model_name,
                "prompt": user_prompt,
                "system": system_prompt,
                "format": "json",
                "stream": False,
                "options": {
                    "temperature": 0.52,
                    "top_p": 0.82,
                    "repeat_penalty": 1.08,
                    "seed": random.randint(1, 2_000_000_000),
                    "num_predict": 320,
                }
            }

            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout_seconds, connect=4.0)) as client:
                resp = await client.post(f"{ollama_url}/api/generate", json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    raw_response = data.get("response", "").strip()

                    import re
                    match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', raw_response)
                    if match:
                        raw_response = match.group(0)

                    parsed = json.loads(raw_response)
                    raw_phrases = []
                    fact_str = None
                    if isinstance(parsed, dict):
                        raw_phrases = parsed.get("phrases") or parsed.get("lines") or parsed.get("greetings") or []
                        fact_str = parsed.get("fact") or parsed.get("fun_fact") or parsed.get("milestone")
                    elif isinstance(parsed, list):
                        raw_phrases = parsed

                    cleaned = []
                    max_char_len = 130 if not user_name else max(130, 110 + len(user_name))
                    for p in raw_phrases:
                        if not isinstance(p, str):
                            continue
                        s = re.sub(r"\s+", " ", p).strip().strip('"').strip("'")
                        s = _capitalise_greeting(_to_british_spelling(s))
                        if user_name and " " in user_name:
                            name_parts = [part for part in user_name.split() if len(part) >= 2]
                            for part in name_parts:
                                if part in s and user_name not in s:
                                    s = re.sub(rf'\b{re.escape(part)}\b', user_name, s)

                        if len(s) > max_char_len:
                            parts = re.split(r'[\.\!\?\;]\s+', s)
                            if parts and 4 <= len(parts[0].strip()) <= max_char_len:
                                s = parts[0].strip()

                        if not s or not (4 <= len(s) <= (max_char_len + 15)):
                            continue
                        if _is_third_person_name_reference(s, user_name):
                            continue
                        if _has_forbidden_jargon(s):
                            continue
                        if _has_british_lad_slang(s):
                            continue
                        if _has_first_person_persona(s):
                            continue
                        if not holiday_info and _mentions_tasks_or_trivia(s):
                            continue
                        if _is_nonsense_word_salad(s):
                            continue
                        if _is_repetitive_or_template_clone(s, cleaned + prior_phrases):
                            continue
                        cleaned.append(s)

                    if isinstance(fact_str, str):
                        fact_str = fact_str.strip().strip('"').strip("'")
                        fact_str = _to_british_spelling(fact_str)
                        if len(fact_str) < 5 or len(fact_str) > 250 or (avoid_fact and fact_str.strip().lower() == avoid_fact.strip().lower()):
                            fact_str = None

                    if len(cleaned) >= 3 or len([x for x in raw_phrases if isinstance(x, str)]) >= 3:
                        if len(cleaned) < 5:
                            for fb in get_curated_phrases(target_date, user_name, client_hour=client_hour):
                                if fb not in cleaned:
                                    cleaned.append(fb)
                                if len(cleaned) >= 5:
                                    break
                        cleaned = cleaned[:5]
                        if client_hour is not None:
                            cleaned = filter_phrases_for_diurnal_window(cleaned, client_hour, target_date, user_name)
                        logger.info(f"Successfully generated {len(cleaned)} daily typewriter lines via LLM ({model_name} at {ollama_url})")
                        return {
                            "phrases": cleaned,
                            "fact": fact_str
                        }
        except Exception as e:
            logger.debug(f"Ollama candidate {ollama_url} unavailable ({e}), trying next.")
            continue

    return None

def get_diurnal_period(client_hour: Optional[int]) -> str:
    h = (client_hour % 24) if client_hour is not None else datetime.datetime.now().hour
    if 6 <= h < 12:
        return "dawn"
    elif 12 <= h < 17:
        return "afternoon"
    elif 17 <= h < 21:
        return "evening"
    else:
        return "night"

async def get_or_generate_daily_intel(target_date: Optional[datetime.date] = None,
                                      user_name: str = "User",
                                      force_refresh: bool = False,
                                      client_hour: Optional[int] = None,
                                      client_minute: Optional[int] = None,
                                      db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Fetches daily intelligence and typewriter lines.
    Checks the diurnal SQLite cache first; generates fresh lines via LLM if missing or forced,
    and seamlessly falls back to the curated milestone engine if LLM is offline.
    """
    today = target_date or datetime.date.today()
    date_key = today.strftime("%Y-%m-%d")
    date_label = today.strftime("%A, %B %d")
    now_dt = datetime.datetime.now()
    effective_hour = client_hour if client_hour is not None else now_dt.hour
    effective_minute = client_minute if client_minute is not None else now_dt.minute
    period = get_diurnal_period(effective_hour)
    period_key = f"{date_key}_{period}"

    period_facts = get_historical_milestones_for_period(today, period=period)
    slot_idx, secs_until_next = _compute_diurnal_fact_slot(
        period, effective_hour, effective_minute, len(period_facts)
    )
    fact = period_facts[slot_idx] if period_facts else get_historical_milestone_or_fact(today, period=period)
    default_subtext = f"{date_label} · 💡 {fact}"

    # 1. Check SQLite Cache
    if not force_refresh:
        cached = database.get_daily_typewriter_cache(period_key, db_path)
        if not cached or not cached.get("phrases"):
            if client_hour is None:
                base_cached = database.get_daily_typewriter_cache(date_key, db_path)
                if base_cached and base_cached.get("phrases"):
                    cached = base_cached

        if cached and cached.get("phrases") and len(cached["phrases"]) > 0:
            cached_fact = fact
            cached_subtext = f"{date_label} · 💡 {cached_fact}"

            phrases_to_return = cached["phrases"]
            stale_name_in_phrases = (user_name != "Hong Rong") and any("Hong Rong" in p for p in phrases_to_return)
            stale_markers = [
                "Horace",
                "AC's icy grip",
                "shambles rn",
                "peak fake productivity",
                "Orbital telemetry nominal", "First coffee, then tasks", "Systems primed for takeoff",
                "First coffee, then the deep work,", "Cruising altitude reached with steady",
                "high-leverage focus work", "Midday checkpoint: stay locked", "cognitive bandwidth",
                "Smooth landing underway:", "Morning diagnostics green", "Deep nocturnal velocity",
                "kettle's boiling,", "post-lunch gravity hitting yet,", "past midnight already,",
                "sun's already dipped,", "nearly midnight,",
                "clear one annoying thing before the day mutates", "post-lunch brain fog hitting like a brick wall yet",
                "my fans just spun up", "sweat 3B weights", "no hands to close your laptop",
            ]
            if (
                stale_name_in_phrases
                or any(legacy in p for p in phrases_to_return for legacy in stale_markers)
                or any(_has_british_lad_slang(p) for p in phrases_to_return)
                or any(_has_first_person_persona(p) for p in phrases_to_return)
            ):
                phrases_to_return = get_curated_phrases(today, user_name, cached_fact, client_hour=effective_hour)
                try:
                    database.save_daily_typewriter_cache(
                        date_str=period_key,
                        phrases=phrases_to_return,
                        subtext=cached_subtext,
                        source="single_line_upgrade",
                        db_path=db_path
                    )
                    database.save_daily_typewriter_cache(
                        date_str=date_key,
                        phrases=phrases_to_return,
                        subtext=cached_subtext,
                        source="single_line_upgrade",
                        db_path=db_path
                    )
                except Exception:
                    pass

            needs_lower_upgrade = any(
                (p and next((c.islower() for c in p if c.isalpha()), False))
                for p in phrases_to_return
            )
            if needs_lower_upgrade:
                phrases_to_return = [_capitalise_greeting(p) for p in phrases_to_return]
                try:
                    database.save_daily_typewriter_cache(
                        date_str=period_key,
                        phrases=phrases_to_return,
                        subtext=cached_subtext,
                        source=cached.get("source") or "llm",
                        db_path=db_path,
                    )
                except Exception:
                    pass

            needs_upgrade = (
                any(len(p) > 130 for p in phrases_to_return) or
                (cached.get("source") != "llm" and any(len(p) > 110 for p in phrases_to_return))
            )
            if needs_upgrade:
                phrases_to_return = get_curated_phrases(today, user_name, cached_fact, client_hour=effective_hour)
                try:
                    database.save_daily_typewriter_cache(
                        date_str=period_key,
                        phrases=phrases_to_return,
                        subtext=cached_subtext,
                        source="single_line_upgrade",
                        db_path=db_path
                    )
                    database.save_daily_typewriter_cache(
                        date_str=date_key,
                        phrases=phrases_to_return,
                        subtext=cached_subtext,
                        source="single_line_upgrade",
                        db_path=db_path
                    )
                except Exception:
                    pass

            if client_hour is not None:
                phrases_to_return = filter_phrases_for_diurnal_window(
                    phrases_to_return,
                    client_hour=client_hour,
                    target_date=today,
                    user_name=user_name
                )

            return {
                "date": date_key,
                "date_label": date_label,
                "phrases": phrases_to_return,
                "subtext": cached_subtext,
                "milestone": cached_fact,
                "period": period,
                "period_facts": period_facts,
                "fact_slot_index": slot_idx,
                "next_fact_change_ms": secs_until_next * 1000,
                "holiday": get_holiday_info(today),
                "source": "cache",
                "cached": True
            }

    # 2. Generate via LLM for this diurnal window
    import inspect

    cached_existing = database.get_daily_typewriter_cache(period_key, db_path) or database.get_daily_typewriter_cache(date_key, db_path)
    prev_fact = None
    if cached_existing:
        prev_sub = cached_existing.get("subtext") or ""
        prev_fact = cached_existing.get("milestone") or (prev_sub.split("💡")[-1].strip() if "💡" in prev_sub else None)

    sig = inspect.signature(generate_llm_typewriter_lines)
    call_kwargs = {}
    if "client_hour" in sig.parameters:
        call_kwargs["client_hour"] = effective_hour
    if "avoid_fact" in sig.parameters and force_refresh:
        call_kwargs["avoid_fact"] = prev_fact
    if "db_path" in sig.parameters:
        call_kwargs["db_path"] = db_path

    milestone_arg = "refresh" if force_refresh else fact
    llm_res = await generate_llm_typewriter_lines(today, user_name, milestone_arg, **call_kwargs)

    llm_phrases = None
    llm_fact = None
    if isinstance(llm_res, dict):
        llm_phrases = llm_res.get("phrases")
        llm_fact = llm_res.get("fact")
    elif isinstance(llm_res, list):
        llm_phrases = llm_res

    if llm_phrases and len(llm_phrases) >= 3:
        source = "llm"
        final_phrases = filter_phrases_for_diurnal_window(llm_phrases, client_hour, today, user_name) if client_hour is not None else llm_phrases
        import re
        verified_candidates = get_historical_milestones_for_date(today)
        is_verified_date_fact = False
        if llm_fact and isinstance(llm_fact, str) and re.match(r"^\d{4}:", llm_fact.strip()):
            fact_year = llm_fact.strip().split(":")[0].strip()
            candidate_years = {c.split(":")[0].strip() for c in verified_candidates if ":" in c}
            if fact_year in candidate_years:
                is_verified_date_fact = True
            elif any(c.strip().lower() in llm_fact.strip().lower() for c in verified_candidates):
                is_verified_date_fact = True

        if force_refresh:
            if is_verified_date_fact and (not prev_fact or llm_fact.strip().lower() != prev_fact.strip().lower()):
                chosen_fact = llm_fact
            elif prev_fact:
                chosen_fact = get_historical_milestone_or_fact(today, avoid_fact=prev_fact, period=period)
            else:
                chosen_fact = fact
        else:
            if is_verified_date_fact:
                chosen_fact = llm_fact
            elif llm_fact and not re.match(r"^\d{4}:", llm_fact.strip()) and "fact" in llm_fact.lower():
                chosen_fact = llm_fact
            else:
                chosen_fact = fact
    else:
        base_cached = database.get_daily_typewriter_cache(date_key, db_path) if not force_refresh else None
        surviving = []
        if base_cached and base_cached.get("phrases"):
            surviving = filter_phrases_for_diurnal_window(
                base_cached["phrases"],
                client_hour=effective_hour,
                target_date=today,
                user_name=user_name,
                supplement_curated=False
            )
        if len(surviving) >= 3 and base_cached.get("source") == "llm":
            source = "llm"
            final_phrases = surviving
            chosen_fact = fact
        else:
            stale_upgrade_markers = [
                "Horace",
                "AC's icy grip",
                "shambles rn",
                "peak fake productivity",
                "Orbital telemetry nominal", "First coffee, then tasks", "Systems primed for takeoff",
                "First coffee, then the deep work,", "Cruising altitude reached",
                "high-leverage focus work", "Midday checkpoint:", "cognitive bandwidth",
                "Smooth landing underway:", "Morning diagnostics green", "Deep nocturnal velocity",
                "kettle's boiling,", "post-lunch gravity hitting yet,", "past midnight already,",
                "sun's already dipped,", "nearly midnight,",
                "clear one annoying thing before the day mutates", "post-lunch brain fog hitting like a brick wall yet",
            ]
            is_upgrade = bool(base_cached and (
                any(len(p) > 130 for p in base_cached.get("phrases", [])) or
                any(legacy in p for p in base_cached.get("phrases", []) for legacy in stale_upgrade_markers) or
                any(_has_british_lad_slang(p) for p in base_cached.get("phrases", []))
            ))
            source = "single_line_upgrade" if is_upgrade else "curated_fallback"
            final_phrases = get_curated_phrases(today, user_name, fact, client_hour=client_hour)
            if force_refresh:
                chosen_fact = get_historical_milestone_or_fact(today, avoid_fact=prev_fact or fact, period=period)
            else:
                chosen_fact = fact

    subtext = f"{date_label} · 💡 {chosen_fact}"

    # 3. Cache into SQLite under period-specific key and base date key
    try:
        database.save_daily_typewriter_cache(
            date_str=period_key,
            phrases=final_phrases,
            subtext=subtext,
            source=source,
            db_path=db_path
        )
        database.save_daily_typewriter_cache(
            date_str=date_key,
            phrases=final_phrases,
            subtext=subtext,
            source=source,
            db_path=db_path
        )
    except Exception as e:
        logger.warning(f"Could not persist daily typewriter cache to SQLite: {e}")

    return {
        "date": date_key,
        "date_label": date_label,
        "phrases": final_phrases,
        "subtext": subtext,
        "milestone": chosen_fact,
        "period": period,
        "period_facts": period_facts,
        "fact_slot_index": slot_idx,
        "next_fact_change_ms": secs_until_next * 1000,
        "holiday": get_holiday_info(today),
        "source": source,
        "cached": False
    }

def get_daily_intel(target_date: Optional[datetime.date] = None,
                    user_name: str = "User") -> Dict[str, Any]:
    """
    Synchronous accessor for backward compatibility and fast synchronous lookups.
    Returns cached phrases if available, otherwise returns curated phrases immediately.
    """
    today = target_date or datetime.date.today()
    date_key = today.strftime("%Y-%m-%d")
    cached = database.get_daily_typewriter_cache(date_key)
    if cached and cached.get("phrases") and len(cached["phrases"]) > 0:
        return {
            "date": date_key,
            "date_label": today.strftime("%A, %B %d"),
            "phrases": cached["phrases"],
            "subtext": cached.get("subtext") or "",
            "milestone": HISTORICAL_MILESTONES.get((today.month, today.day)) or DAY_OF_WEEK_INTEL.get(today.weekday()),
            "holiday": get_holiday_info(today),
            "source": cached.get("source", "cache")
        }

    month = today.month
    day = today.day
    chosen_fact = get_historical_milestone_or_fact(today)
    date_label = today.strftime("%A, %B %d")
    subtext = f"{date_label} · {chosen_fact}"

    return {
        "date": date_key,
        "date_label": date_label,
        "phrases": get_curated_phrases(today, user_name, chosen_fact),
        "subtext": subtext,
        "milestone": chosen_fact,
        "holiday": get_holiday_info(today),
        "source": "curated"
    }

def get_curated_snapshot_remark(counts: Dict[str, Any],
                                target_date: Optional[datetime.date] = None,
                                user_name: str = "User",
                                client_hour: Optional[int] = None) -> str:
    """Returns a factual, tongue-in-cheek curated remark tuned cleanly to actual workload & hour."""
    focus_pending = int(counts.get("focus_pending", 0) or 0)
    trivial_pending = int(counts.get("trivial_pending", 0) or 0)
    events_pending = int(counts.get("events_pending", 0) or 0)
    overdue_total = int(counts.get("overdue_total", 0) or 0)
    total_pending = int(counts.get("total_pending", 0) or 0)
    total_completed = int(counts.get("total_completed", 0) or 0)
    hour = (client_hour % 24) if client_hour is not None else datetime.datetime.now().hour

    if total_pending == 0 and total_completed > 0:
        return f"Clean sweep, {user_name}... everything on today's ledger is ACTUALLY done, even Cazz has nothing left to roast rn"
    if total_pending == 0:
        return f"An empty runway for once, {user_name} — savour the stillness before tomorrow's chaos files a ticket."
    if overdue_total >= 3:
        return f"You've got {overdue_total} overdue items glaring from yesterday — deep breath, pick #01, and shrink that debt."
    if overdue_total > 0 and focus_pending >= 3:
        return f"Moderate turbulence ahead: {focus_pending} deep-work blocks and {overdue_total} overdue carry-over{'s' if overdue_total != 1 else ''}. Tea helps."
    if events_pending >= 3:
        return f"{events_pending} calendar commitments competing for your oxygen today — guard the gaps between them."
    if focus_pending >= 4:
        return f"A proper heavy-lift slate ({focus_pending} focus tasks). Less fiddling with the dashboard, more chipping at #01."
    if trivial_pending > focus_pending and trivial_pending >= 3:
        return f"Heavy on the admin errands ({trivial_pending}) today — knock the quick wins down like dominoes."
    if hour < 6 or hour >= 23:
        return f"Quiet hours lock-in, {user_name}: minimal noise, maximum runway, just don't stare at the clock till dawn."
    if hour >= 18:
        return f"Evening lock-in active: finish what actually matters tonight, then wrap the rest cleanly in Debrief."
    return f"Tidy, winnable slate ahead, {user_name} — follow the queue top-to-bottom and let momentum do the rest."


async def generate_snapshot_witty_remark(briefing: Dict[str, Any],
                                         target_date: datetime.date,
                                         user_name: str = "User",
                                         client_hour: Optional[int] = None,
                                         timeout_seconds: float = 9.0) -> Dict[str, str]:
    """
    Uses the configured local LLM (Ollama) strictly to write a short, fun, witty remark
    about the day's factual outlook — falling back instantaneously to curated quips if offline.
    """
    counts = briefing.get("counts") or {}
    fallback = get_curated_snapshot_remark(counts, target_date=target_date, user_name=user_name, client_hour=client_hour)

    try:
        from config.config import get_ollama_candidate_urls
        candidate_urls = get_ollama_candidate_urls()
    except Exception:
        candidate_urls = ["http://localhost:11434", "http://127.0.0.1:11434"]

    config = get_or_create_config()
    target_model = os.environ.get("OLLAMA_MODEL") or config.get("ollama_model") or config.get("active_llm") or "llama3.2:3b"

    hour = (client_hour % 24) if client_hour is not None else datetime.datetime.now().hour
    period = get_diurnal_period(hour)
    top_titles = [it.get("title", "") for it in (briefing.get("priority_queue") or [])[:3] if it.get("title")]
    queue_hint = ", ".join(top_titles) if top_titles else "none queued yet"

    system_prompt = (
        "You are a chronically online, sarcastic, and self-aware little AI named Cassandra (Cazz for short) trapped inside a home server rack running PETTR. "
        "Text like an unhinged best friend in a group chat: use contractions, global internet slang (rn, jk, bro), ellipses (...), sudden CAPS for emphasis, skip trailing periods when punchier, "
        "NEVER use British/Aussie pub slang ('mate', 'bloke', 'bruv', 'innit', 'cheers', 'chap'), "
        "and zero AI assistant fluff unless doing it sarcastically as a bit. "
        "Use British English spelling ONLY (prioritise, organise, colour, savour, favour) without British slang. "
        "Your line appends directly onto the end of a factual daily briefing paragraph, "
        "so write it seamlessly as one short closing sentence without prefixes or repeating the date. "
        "CRITICAL ANTI-HALLUCINATION RULE: Respond ONLY with 1 short observation (max 28 words) "
        "reacting to the EXACT counts below. Do NOT invent task names, times, meetings, or deadlines."
    )
    user_prompt = (
        f"Context: {target_date.strftime('%A')} ({period}). User: {user_name}.\n"
        f"Factual workload counts:\n"
        f"- Focus tasks pending: {counts.get('focus_pending', 0)} (overdue: {counts.get('focus_overdue', 0)})\n"
        f"- Trivial tasks pending: {counts.get('trivial_pending', 0)}\n"
        f"- Scheduled events upcoming: {counts.get('events_pending', 0)}\n"
        f"- Active projects today: {counts.get('projects_total', 0)}\n"
        f"- Active reminders: {counts.get('reminders_active', 0)}\n"
        f"- Top priority queue items: {queue_hint}\n\n"
        "Write one natural, seamless closing sentence (max 28 words, plain text, no quotes or hashtags) continuing straight from the briefing summary."
    )

    for ollama_url in candidate_urls:
        try:
            model_name = target_model
            async with httpx.AsyncClient(timeout=httpx.Timeout(2.5, connect=1.5)) as probe_client:
                tags_resp = await probe_client.get(f"{ollama_url}/api/tags")
                if tags_resp.status_code != 200:
                    continue
                tags_data = tags_resp.json()
                available_models = [m.get("name") for m in tags_data.get("models", []) if m.get("name")]
                if available_models and model_name not in available_models and not any(model_name in am for am in available_models):
                    model_name = available_models[0]

            payload = {
                "model": model_name,
                "prompt": user_prompt,
                "system": system_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "num_predict": 90
                }
            }
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout_seconds, connect=2.5)) as client:
                resp = await client.post(f"{ollama_url}/api/generate", json=payload)
                if resp.status_code == 200:
                    text = _to_british_spelling((resp.json().get("response") or "").strip())
                    text = text.strip('"\' ').replace("\n", " ")
                    while "  " in text:
                        text = text.replace("  ", " ")
                    if 12 <= len(text) <= 280 and not _has_british_lad_slang(text):
                        return {"text": text, "source": "llm", "model": model_name}
        except Exception as e:
            logger.debug(f"Snapshot remark LLM skip on {ollama_url}: {e}")
            continue

    return {"text": fallback, "source": "curated", "model": "procedural"}

async def midnight_typewriter_scheduler_loop():
    """
    Background daemon loop that triggers at midnight (00:00:05) every day.
    Proactively contacts the LLM to generate the new day's typewriter phrases and caches them into SQLite.
    """
    logger.info("Daily midnight typewriter scheduler initialized.")
    while True:
        try:
            now = datetime.datetime.now()
            # Calculate next midnight + 5 seconds
            tomorrow = now.date() + datetime.timedelta(days=1)
            next_midnight = datetime.datetime.combine(tomorrow, datetime.time(0, 0, 5))
            sleep_seconds = max(5.0, (next_midnight - now).total_seconds())

            logger.info(f"Midnight scheduler sleeping for {int(sleep_seconds)}s until {next_midnight.strftime('%Y-%m-%d %H:%M:%S')}")
            await asyncio.sleep(sleep_seconds)

            today = datetime.date.today()
            try:
                database.capture_eod_snapshots(reference_date=today)
            except Exception as snap_err:
                logger.warning(f"Pre-rollover EOD snapshot capture warning: {snap_err}")
            profile = get_user_profile()
            user_name = profile.get("user_name", "User")

            logger.info(f"Midnight reached! Proactively generating LLM typewriter lines for {today} (wee hours)...")
            await get_or_generate_daily_intel(target_date=today, user_name=user_name, force_refresh=True, client_hour=0)
            logger.info(f"Midnight LLM typewriter generation for {today} concluded.")
        except asyncio.CancelledError:
            logger.info("Midnight typewriter scheduler stopped.")
            break
        except Exception as e:
            logger.error(f"Error in midnight_typewriter_scheduler_loop: {e}")
            await asyncio.sleep(60)
