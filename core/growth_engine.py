"""
core/growth_engine.py
Organic Instagram Follower Growth & Analytics Engine via Official Meta Graph API.
1. Tracks daily followers_count, media_count, and per-Reel engagement into storage/growth_stats.json.
2. Identifies top-performing niches so the daily curator prioritizes high-converting formats.
3. Safely replies to unanswered viewer comments on recent Reels (rate-limited, no spam)
   to boost algorithmic reach and convert commenters into followers.
"""

import os
import json
import random
import requests
from datetime import datetime
from typing import Dict, Any, List, Optional

class GrowthEngine:
    ENGAGEMENT_REPLIES = [
        "Thanks for watching! Follow @desi.pulse09 for daily drops",
        "Appreciate the support! New viral reels daily at 12, 3, 6 & 9 PM",
        "Follow @desi.pulse09 so you don't miss Part 2!",
        "Real ones stay till the end! Daily gaming, facts & comedy on @desi.pulse09"
    ]

    def __init__(self, config: Dict[str, Any]):
        ig_cfg = config.get("publishing", {}).get("instagram_api", {})
        self.access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN") or ig_cfg.get("access_token", "")
        self.account_id = os.getenv("INSTAGRAM_ACCOUNT_ID") or ig_cfg.get("instagram_account_id", "") or ig_cfg.get("account_id", "")
        self.stats_file = os.path.join("storage", "growth_stats.json")
        self.replied_file = os.path.join("storage", "replied_comments.json")
        os.makedirs("storage", exist_ok=True)

    def _load_json(self, path: str, default: Any) -> Any:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return default

    def _save_json(self, path: str, data: Any):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def sync_follower_stats(self) -> Dict[str, Any]:
        """Fetches live followers_count, media_count, and recent Reel engagement."""
        if not self.access_token or not self.account_id:
            return {"success": False, "error": "Instagram API credentials missing"}

        try:
            prof = requests.get(
                f"https://graph.facebook.com/v19.0/{self.account_id}",
                params={
                    "fields": "id,username,followers_count,follows_count,media_count",
                    "access_token": self.access_token
                },
                timeout=15
            ).json()

            if "error" in prof:
                return {"success": False, "error": prof["error"]}

            media = requests.get(
                f"https://graph.facebook.com/v19.0/{self.account_id}/media",
                params={
                    "fields": "id,caption,like_count,comments_count,permalink,timestamp",
                    "limit": 15,
                    "access_token": self.access_token
                },
                timeout=15
            ).json()

            posts = media.get("data", [])
            total_likes = sum(p.get("like_count", 0) for p in posts)
            total_comments = sum(p.get("comments_count", 0) for p in posts)

            stats = self._load_json(self.stats_file, {"history": []})
            prev_followers = stats["history"][-1]["followers_count"] if stats["history"] else prof.get("followers_count", 0)
            curr_followers = prof.get("followers_count", 0)

            snapshot = {
                "timestamp": datetime.now().isoformat(),
                "username": prof.get("username", "desi.pulse09"),
                "followers_count": curr_followers,
                "daily_delta": curr_followers - prev_followers,
                "media_count": prof.get("media_count", 0),
                "recent_likes": total_likes,
                "recent_comments": total_comments,
                "top_niche": self._detect_top_niche(posts)
            }
            stats["history"].append(snapshot)
            stats["history"] = stats["history"][-90:]  # keep 90 snapshots
            stats["latest"] = snapshot
            stats["recent_posts"] = [
                {
                    "id": p.get("id"),
                    "permalink": p.get("permalink"),
                    "likes": p.get("like_count", 0),
                    "comments": p.get("comments_count", 0)
                }
                for p in posts[:5]
            ]
            self._save_json(self.stats_file, stats)
            return {"success": True, **snapshot}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def _detect_top_niche(posts: List[Dict[str, Any]]) -> str:
        # Track top copyright-safe & dharmik/viral niches
        scores = {
            "dharmik_bhajan": 0,
            "viral_trending": 0,
            "ai_business_guide": 0,
            "ai_cartoon_story": 0,
            "psychology_facts": 0,
            "gta_gaming": 0,
        }
        for p in posts:
            cap = (p.get("caption") or "").lower()
            eng = 1 + p.get("like_count", 0) + (p.get("comments_count", 0) * 3)
            if "#mahadev" in cap or "#bhajan" in cap or "#dharmikreels" in cap or "#jaishrikrishna" in cap:
                scores["dharmik_bhajan"] += eng
            elif "#viralreels" in cap or "#trendingindia" in cap:
                scores["viral_trending"] += eng
            elif "#businessguide" in cap or "#startupindia" in cap or "#sideincome" in cap or "#personalbranding" in cap:
                scores["ai_business_guide"] += eng
            elif "#animationstory" in cap or "#animatedstory" in cap:
                scores["ai_cartoon_story"] += eng
            elif "#psychologyfacts" in cap or "psychology" in cap:
                scores["psychology_facts"] += eng
            elif "#gta6" in cap:
                scores["gta_gaming"] += eng
        return max(scores, key=scores.get)

    def engage_unanswered_comments(self, max_replies: int = 5) -> Dict[str, Any]:
        """
        Replies safely (max_replies per run) to new viewer comments on recent Reels
        using official instagram_manage_comments permission.
        """
        if not self.access_token or not self.account_id:
            return {"success": False, "replies_sent": 0}

        replied_ids = set(self._load_json(self.replied_file, []))
        replies_sent = 0

        try:
            media = requests.get(
                f"https://graph.facebook.com/v19.0/{self.account_id}/media",
                params={"fields": "id,comments_count", "limit": 5, "access_token": self.access_token},
                timeout=15
            ).json()

            for post in media.get("data", []):
                if replies_sent >= max_replies:
                    break
                if post.get("comments_count", 0) == 0:
                    continue

                comments = requests.get(
                    f"https://graph.facebook.com/v19.0/{post['id']}/comments",
                    params={"fields": "id,text,username,replies{id}", "limit": 10, "access_token": self.access_token},
                    timeout=15
                ).json()

                for cm in comments.get("data", []):
                    if replies_sent >= max_replies:
                        break
                    cid = cm.get("id")
                    author = (cm.get("username") or "").lower()
                    already_has_reply = bool(cm.get("replies", {}).get("data"))
                    if not cid or cid in replied_ids or already_has_reply or author == "desi.pulse09":
                        continue

                    reply_msg = random.choice(self.ENGAGEMENT_REPLIES)
                    r_res = requests.post(
                        f"https://graph.facebook.com/v19.0/{cid}/replies",
                        data={"message": reply_msg, "access_token": self.access_token},
                        timeout=15
                    ).json()
                    if "id" in r_res:
                        replied_ids.add(cid)
                        replies_sent += 1

            self._save_json(self.replied_file, list(replied_ids)[-500:])
            return {"success": True, "replies_sent": replies_sent}
        except Exception as e:
            return {"success": False, "replies_sent": replies_sent, "error": str(e)}

    def post_brand_cta_comment(self, media_id: str, niche: str) -> Dict[str, Any]:
        """
        Posts an automatic first engagement/monetization CTA comment on a newly
        published Reel to kick off comment velocity and drive DM/follow conversions.
        """
        if not self.access_token or not media_id:
            return {"success": False, "error": "Missing token or media_id"}

        cta_map = {
            "dharmik_bhajan": "Comment mein 'HAR HAR MAHADEV' ya 'JAI SHRI KRISHNA' likhein! Follow @desi.pulse09 for daily bhajans & darshan!",
            "viral_trending": "Aapki is par kya rai hai? Comment 'MORE' & follow @desi.pulse09 daily!",
            "ai_business_guide": "Comment 'GUIDE' & follow @desi.pulse09 for daily business & income ideas!",
            "ai_cartoon_story": "Save this story & follow @desi.pulse09 for daily moral animations!",
            "gta_gaming": "Comment 'GTA6' for the full map & follow @desi.pulse09 for daily GTA 6 clips!",
            "livestream_gaming": "Rate this clutch 1-10! Follow @desi.pulse09 & comment 'LIVE' for more!",
            "hindi_comedy": "Kis scene pe sabse zyada hasi aayi? Follow @desi.pulse09 for daily comedy!",
            "psychology_facts": "Comment 'FACTS' to get our free Psychology Guide in DM + follow @desi.pulse09!"
        }
        message = cta_map.get(niche, "Follow @desi.pulse09 for daily viral reels! What did you think?")
        try:
            res = requests.post(
                f"https://graph.facebook.com/v19.0/{media_id}/comments",
                data={"message": message, "access_token": self.access_token},
                timeout=15
            ).json()
            return {"success": "id" in res, "comment_id": res.get("id"), "response": res}
        except Exception as e:
            return {"success": False, "error": str(e)}
