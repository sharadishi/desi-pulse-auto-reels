"""
core/seo_optimizer.py
Instagram Reels SEO & Viral Monetization Engine.
Optimizes:
1. Search Bar Ranking (Keywords in First 125 characters)
2. Audio & Visual OCR Indexing (Key terms in on-screen hook and audio transcript)
3. Comment Velocity (Polarizing comment hooks to trigger algorithmic distribution)
4. Monetization & ManyChat Integration
"""

from typing import Dict, Any, List

class InstagramSEOEngine:
    # High-search volume keywords on Instagram Search & Explore
    TARGET_SEO_KEYWORDS = [
        "GTA 6 gameplay", "GTA VI Vice City", "GTA 6 graphics 4K",
        "Leonida police chase", "GTA 6 map size", "GTA 6 realism",
        "GTA 6 NPC physics", "Rockstar Games GTA 6"
    ]

    SEO_HASHTAG_CLUSTERS = {
        "chase": ["#GTA6", "#GTAVI", "#GTA6Gameplay", "#ViceCity", "#GTA6Clips"],
        "crash": ["#GTA6", "#GamingFails", "#GTAVI", "#GTA6Moments", "#GamingReels"],
        "stunt": ["#GTA6", "#GTAStunts", "#GTAVI", "#ViceCity", "#GTA6Gaming"],
        "NPC chaos": ["#GTA6", "#Leonida", "#GTA6Memes", "#GamingClips", "#GTA6Clips"],
        "heist": ["#GTA6", "#GTAHeist", "#GTAVI", "#GTA6News", "#GamingReels"],
        "gta_gaming": ["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingReels"],
        "livestream_gaming": ["#GamingReels", "#LiveStreamClips", "#IndianGaming", "#GTARP", "#ViralGaming"],
        "hindi_comedy": ["#HindiComedy", "#DesiMemes", "#FunnyReels", "#ComedyIndia", "#ViralReels"],
        "psychology_facts": ["#PsychologyFacts", "#HindiFacts", "#AmazingFacts", "#FactsInHindi", "#DailyFacts"],
        "latest_hindi_news": ["#HindiNews", "#BreakingNews", "#LatestNews", "#IndiaNews", "#DailyNews"],
        "tmkoc_comedy": ["#TMKOC", "#Jethalal", "#TaarakMehta", "#TMKOCComedy", "#HindiComedy"]
    }

    @classmethod
    def generate_viral_seo_package(
        cls,
        event_type: str,
        streamer_handle: str,
        topic_keyword: str = "GTA 6 gameplay"
    ) -> Dict[str, Any]:
        """
        Creates an SEO-engineered package designed for Instagram Explore & Search ranking
        across GTA 6, Live Stream Gaming, Hindi Comedy, and Psychology/Facts/News niches.
        """
        handle = streamer_handle.replace("@", "").strip() or "desi.pulse09"

        # 1. On-Screen OCR Hook (Latin/Hinglish text renders cleanly without missing-glyph boxes)
        hooks = {
            "chase": "GTA 6 Vice City 5-Star Cops",
            "crash": "GTA 6 Vehicle Physics Test",
            "stunt": "Insane GTA 6 Stunt Landing",
            "NPC chaos": "GTA 6 Leonida NPC AI Is Crazy",
            "heist": "GTA 6 Heist Getaway Route",
            "gta_gaming": "GTA 6 Viral Gameplay Moment",
            "livestream_gaming": "Live Stream Par Ye Kya Ho Gaya",
            "hindi_comedy": "Hasna Mana Hai Wait For End",
            "psychology_facts": "99% Log Ye Fact Nahi Jaante",
            "latest_hindi_news": "Breaking Hindi News Today",
            "tmkoc_comedy": "Jethalal Comedy Best Scene"
        }
        hook_text = hooks.get(event_type, "Wait For The Ending")

        # 2. Instagram Search-Optimized Captions (< 195 chars)
        # Combines: Search Keywords (Line 1) + Creator Credit & Brand Handle (Line 2) + Monetization DM Trigger (Line 3)
        captions = {
            "chase": f"GTA 6 Vice City police chase is insane!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for map & follow!",
            "crash": f"GTA 6 crash physics look way too real!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for 4K link & follow!",
            "stunt": f"Cleanest GTA 6 stunt jump in Vice City!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for spot & follow!",
            "NPC chaos": f"GTA 6 Leonida NPC chaos has zero chill!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for more & follow!",
            "heist": f"Would you survive this GTA 6 heist escape?\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for guide & follow!",
            "gta_gaming": f"GTA 6 gameplay realism is next level!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' & follow daily!",
            "livestream_gaming": f"Crazy live stream gaming clutch moment!\nVia @{handle} | @desi.pulse09\nComment 'LIVE' & follow for daily clips!",
            "hindi_comedy": f"Best Hindi comedy clip — wait for the end!\nVia @{handle} | @desi.pulse09\nComment 'COMEDY' & follow daily!",
            "psychology_facts": f"Shocking human psychology fact in Hindi!\nVia @{handle} | @desi.pulse09\nComment 'FACTS' for PDF & follow!",
            "latest_hindi_news": f"Aaj ki badi breaking news Hindi mein!\nVia @{handle} | @desi.pulse09\nComment 'NEWS' & follow for daily updates!",
            "tmkoc_comedy": f"Jethalal & Gokuldham ki sabse funny clip!\nVia @{handle} | @desi.pulse09\nComment 'TMKOC' & follow daily!"
        }
        caption = captions.get(event_type, f"Wait till the end! Viral reel!\nVia @{handle} | @desi.pulse09\nFollow @desi.pulse09 for daily drops!")
        if len(caption) > 195:
            caption = caption[:192] + "..."

        # 3. 5 High-Traffic Targeted Hashtags
        tags = cls.SEO_HASHTAG_CLUSTERS.get(event_type, ["#ViralReels", "#TrendingNow", "#DailyReels", "#IndiaReels", "#ExplorePage"])

        return {
            "hook": hook_text,
            "caption": caption,
            "caption_length": len(caption),
            "hashtags": tags,
            "full_post": f"{caption}\n\n{' '.join(tags)}",
            "seo_keywords": [topic_keyword, event_type, "Instagram Reels", "Viral"]
        }
