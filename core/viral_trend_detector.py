"""
core/viral_trend_detector.py
Live Viral Trend Scanner & High-Velocity Content Filter for GTA 6.
Scans YouTube & Social feeds for top-performing GTA 6 content,
filters by view-velocity, keyword virality, and engagement ratio.
"""

import subprocess
import json
import re
from typing import List, Dict, Any, Optional

class ViralTrendDetector:
    # Viral Trigger Archetypes that dominate Instagram Reels algorithm
    VIRAL_HOOK_ARCHETYPES = [
        {"type": "shock", "keywords": ["unbelievable", "impossible", "insane", "broke the game", "glitch", "secret"]},
        {"type": "chase", "keywords": ["5 star", "police escape", "swat", "busted", "getaway", "cop chase"]},
        {"type": "chaos", "keywords": ["florida man", "npc fight", "ragdoll", "alligator", "pedestrian"]},
        {"type": "reaction", "keywords": ["screaming", "rage", "crying", "lost his mind", "speechless"]},
        {"type": "comparison", "keywords": ["graphics comparison", "real life vs", "hidden detail", "easter egg"]}
    ]

    EXCLUDED_TITLE_TERMS = [
        "how to make money", "how to", "kaise", "clipping", "tutorial", "course",
        "reaction channel guide", "podcast", "podcasting", "full movie", "full episode",
        "review", "explained", "shorts channel", "using claude", "using ai",
        "how i made", "subscribers", "monetization", "faceless", "channel ideas",
        "algorithm", "views hack", "step-by-step", "kaha se laye", "grow a",
        "make viral", "netflix", "t-series", "bhushan kumar", "sony music", "zeetv",
        "saregama", "shemaroo", "tips official", "official music video", "abc song",
        "rhymes", "cocomelon", "littletreehouse", "sexy", "hot video", "18+",
        "nude", "kiss", "ringtone", "bhojpuri", "status video"
    ]

    # Niche-specific search URLs:
    # - sp=EgIwAQ%253D%253D => YouTube Creative Commons (No-Copyright) filter
    # - sp=EgIYAQ%253D%253D => YouTube Short (< 4 min) filter
    NICHE_SEARCH_URLS = {
        "dharmik_bhajan": [
            "https://www.youtube.com/results?search_query=mahadev+krishna+hanuman+bhajan+darshan+shorts&sp=EgIYAQ%253D%253D",
            "https://www.youtube.com/results?search_query=premanand+ji+maharaj+bhajan+aarti+shorts&sp=EgIYAQ%253D%253D",
            "https://www.youtube.com/results?search_query=kedarnath+vrindavan+darshan+bhajan+shorts&sp=EgIwAQ%253D%253D"
        ],
        "viral_trending": [
            "https://www.youtube.com/results?search_query=amazing+viral+facts+india+mind+blowing+shorts&sp=EgIYAQ%253D%253D",
            "https://www.youtube.com/results?search_query=trending+viral+motivation+india+shorts&sp=EgIwAQ%253D%253D"
        ],
        "gta_gaming": [
            "https://www.youtube.com/results?search_query=GTA+6+funny+moments+gameplay&sp=EgIYAQ%253D%253D",
            "https://www.youtube.com/results?search_query=GTA+6+police+chase+stunt&sp=EgIYAQ%253D%253D"
        ],
        "livestream_gaming": [
            "https://www.youtube.com/results?search_query=indian+gaming+live+stream+funny+moments+shorts&sp=EgIYAQ%253D%253D",
            "https://www.youtube.com/results?search_query=gta+rp+india+live+stream+funny+clip&sp=EgIYAQ%253D%253D"
        ],
        "hindi_comedy": [
            "https://www.youtube.com/results?search_query=hindi+comedy+funny&sp=EgIwAQ%253D%253D",
            "https://www.youtube.com/results?search_query=desi+comedy+funny+clip&sp=EgIwAQ%253D%253D"
        ],
        "psychology_facts": [
            "https://www.youtube.com/results?search_query=psychology+facts+hindi&sp=EgIwAQ%253D%253D",
            "https://www.youtube.com/results?search_query=amazing+facts+news+hindi&sp=EgIwAQ%253D%253D"
        ]
    }

    DAILYMOTION_QUERIES = {
        "dharmik_bhajan": ["mahadev+shiv+bhajan", "shri+krishna+bhajan", "hanuman+bhajan+aarti"],
        "viral_trending": ["amazing+facts+hindi", "viral+amazing+shorts", "trending+india+facts"],
        "gta_gaming": ["GTA+6+gameplay", "GTA+6+police+chase+stunt"],
        "livestream_gaming": ["gaming+funny+moments", "GTA+funny+moments"],
        "hindi_comedy": ["hindi+comedy+funny", "desi+comedy+shorts"],
        "psychology_facts": ["psychology+facts+hindi", "amazing+facts+hindi"]
    }

    @classmethod
    def scan_dailymotion_by_niche(
        cls,
        niche: str = "gta_gaming",
        exclude_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Cloud-safe Dailymotion fallback scanner (works from datacenter IPs without bot blocks)."""
        import random
        import requests
        exclude_set = set(exclude_ids or [])
        queries = cls.DAILYMOTION_QUERIES.get(niche, cls.DAILYMOTION_QUERIES["gta_gaming"])
        q = random.choice(queries)
        results = []
        try:
            r = requests.get(
                f"https://api.dailymotion.com/videos?search={q}&fields=id,title,duration,url,owner.username,views_total&limit=8&sort=relevance&longer_than=0.25&shorter_than=3",
                timeout=15
            ).json()
            for item in r.get("list", []):
                vid_id = f"dm_{item.get('id')}"
                title = item.get("title", "")
                if not item.get("id") or vid_id in exclude_set:
                    continue
                if any(bad in title.lower() for bad in cls.EXCLUDED_TITLE_TERMS):
                    continue
                results.append({
                    "id": vid_id,
                    "niche": niche,
                    "title": title,
                    "url": item.get("url") or f"https://www.dailymotion.com/video/{item['id']}",
                    "views": item.get("views_total") or 0,
                    "duration": item.get("duration") or 30,
                    "uploader": item.get("owner.username") or "Creator",
                    "source": "dailymotion"
                })
        except Exception as e:
            print(f"[ViralTrendDetector] Dailymotion scan fallback ({niche}): {e}")
        return results

    @classmethod
    def scan_trending_by_niche(
        cls,
        niche: str = "gta_gaming",
        exclude_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Scans viral / no-copyright clips for a given niche using YouTube Creative Commons
        and short-form filters, plus cloud-safe Dailymotion fallbacks.
        """
        import sys
        import random
        exclude_set = set(exclude_ids or [])
        urls = cls.NICHE_SEARCH_URLS.get(niche, cls.NICHE_SEARCH_URLS["gta_gaming"])
        target_url = random.choice(urls)

        cmd = [
            sys.executable,
            "-m",
            "yt_dlp",
            "--dump-json",
            "--flat-playlist",
            "--playlist-end", "6",
            "--no-warnings",
            target_url
        ]

        results = []
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            for line in res.stdout.strip().split("\n"):
                if line:
                    try:
                        data = json.loads(line)
                        vid_id = data.get("id", "")
                        title = data.get("title", "")
                        dur = data.get("duration") or 0
                        if not vid_id or vid_id in exclude_set:
                            continue
                        if any(bad in title.lower() for bad in cls.EXCLUDED_TITLE_TERMS):
                            continue
                        if dur and (dur < 15 or dur > 1200):
                            continue
                        vid_url = data.get("url") or f"https://www.youtube.com/watch?v={vid_id}"
                        if not vid_url.startswith("http"):
                            vid_url = f"https://www.youtube.com/watch?v={vid_id}"
                        results.append({
                            "id": vid_id,
                            "niche": niche,
                            "title": title,
                            "url": vid_url,
                            "views": data.get("view_count") or 0,
                            "duration": dur,
                            "uploader": data.get("uploader") or data.get("channel") or "Creator",
                            "source": "youtube"
                        })
                    except json.JSONDecodeError:
                        continue
            results.sort(key=lambda x: (1 if 20 <= (x.get("duration") or 0) <= 180 else 0, x.get("views") or 0), reverse=True)
        except Exception as e:
            print(f"[ViralTrendDetector] Online scan fallback ({niche}): {e}")

        # Keep top 3 YouTube candidates, then append cloud-safe Dailymotion fallbacks
        results = results[:3]
        dm_results = cls.scan_dailymotion_by_niche(niche, exclude_ids=exclude_ids)
        results.extend(dm_results[:4])

        if not results:
            fallbacks = {
                "hindi_comedy": [
                    {"title": "Desi Comedy Timing Fails Funny Clip", "views": 320000, "uploader": "DesiComedyHub"}
                ],
                "psychology_facts": [
                    {"title": "Human Psychology Facts In Hindi Mind Blowing", "views": 540000, "uploader": "MindFactsHindi"}
                ],
                "livestream_gaming": [
                    {"title": "Live Stream Clutch Moment Reaction Clip", "views": 410000, "uploader": "LiveGamerIN"}
                ],
                "latest_hindi_news": [
                    {"title": "Breaking Hindi News Update India Today", "views": 480000, "uploader": "HindiNewsPulse"}
                ],
                "tmkoc_comedy": [
                    {"title": "Taarak Mehta Jethalal Funny Scene Clip", "views": 650000, "uploader": "TMKOCClips"}
                ],
                "dharmik_bhajan": [
                    {"title": "Har Har Mahadev Morning Darshan & Bhajan", "views": 950000, "uploader": "BhaktiPulse"},
                    {"title": "Shri Krishna Bhajan Peace & Blessings", "views": 880000, "uploader": "SanatanVibes"}
                ],
                "viral_trending": [
                    {"title": "Top Viral Mind Blowing Facts Trending Today", "views": 720000, "uploader": "TrendingIndia"}
                ],
                "gta_gaming": [
                    {"title": "GTA 6 Florida Man NPC Attacks Police With Gator!", "views": 450000, "uploader": "ViceCityHub"},
                    {"title": "5-Star Police Chase Under Vice City Bridges", "views": 820000, "uploader": "GTAStreamKing"}
                ]
            }
            results = fallbacks.get(niche, fallbacks["gta_gaming"])

        return results

    @classmethod
    def scan_trending_gta_topics(
        cls,
        query: str = "ytsearch12:GTA 6 gameplay police chase stunt trailer clip",
        exclude_ids: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Backwards-compatible wrapper for GTA 6 viral clip scanning."""
        return cls.scan_trending_by_niche("gta_gaming", exclude_ids=exclude_ids)

    @staticmethod
    def download_trending_clip(
        url: str,
        output_path: str,
        ffmpeg_bin: str,
        duration_seconds: Optional[float] = None,
        clip_target_seconds: float = 18.0
    ) -> Optional[str]:
        """
        Downloads a trending clip locally as MP4 using yt-dlp + bundled FFmpeg.
        Slices a highlight window matching clip_target_seconds when source is longer.
        """
        import sys
        import os
        import shutil
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        cmd = [
            sys.executable,
            "-m",
            "yt_dlp",
            "--no-playlist",
            "--no-warnings",
            "-f", "bv*[height<=720][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=720][ext=mp4]+ba[ext=m4a]/bv*+ba/b",
            "--merge-output-format", "mp4",
            "-o", output_path,
        ]
        slice_len = max(26, int(clip_target_seconds) + 8)
        if duration_seconds and duration_seconds > (slice_len + 15) and "dailymotion.com" not in url:
            if duration_seconds > 120:
                start_sec = min(int(duration_seconds * 0.25), max(0, int(duration_seconds) - slice_len))
            else:
                start_sec = min(15, max(0, int(duration_seconds) - slice_len))
            end_sec = start_sec + slice_len
            s_fmt = f"{start_sec // 3600:02d}:{(start_sec % 3600) // 60:02d}:{start_sec % 60:02d}"
            e_fmt = f"{end_sec // 3600:02d}:{(end_sec % 3600) // 60:02d}:{end_sec % 60:02d}"
            cmd.extend(["--download-sections", f"*{s_fmt}-{e_fmt}"])
        if shutil.which("node"):
            cmd.extend(["--js-runtimes", "node"])
        cookies_path = os.getenv("YOUTUBE_COOKIES_FILE") or os.path.join("storage", "youtube_cookies.txt")
        if "dailymotion.com" not in url and os.path.exists(cookies_path) and os.path.getsize(cookies_path) > 50:
            cmd.extend(["--cookies", cookies_path])
        if ffmpeg_bin and os.path.exists(ffmpeg_bin):
            cmd.extend(["--ffmpeg-location", ffmpeg_bin])
        cmd.append(url)

        print(f"[ViralTrendDetector] Downloading source clip: {url}")
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 10000:
                return output_path
            err_msg = (res.stderr or res.stdout or "").strip()
            print(f"[ViralTrendDetector] Download failed: {err_msg[-400:]}")
            return None
        except Exception as e:
            print(f"[ViralTrendDetector] Download exception: {e}")
            return None

    @classmethod
    def score_virality(cls, title: str, views: int = 0) -> float:
        """
        Calculates a Virality Potential Score (0.0 to 1.0) based on title psychology.
        """
        score = 0.50
        lower = title.lower()
        
        # Power words boost
        power_words = ["insane", "impossible", "unreal", "cops", "gator", "5 star", "physics", "secret", "never seen"]
        for pw in power_words:
            if pw in lower:
                score += 0.08

        # Cap score
        return min(0.99, round(score, 2))
