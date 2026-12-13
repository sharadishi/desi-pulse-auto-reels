"""
core/seo_optimizer.py
Instagram Reels SEO & Viral Monetization Engine.
Uses rotating pools of Hooks, Captions & Hashtag combinations so consecutive
Reels never trigger repetitive spam throttling on Instagram.
"""

import random
from typing import Dict, Any, List


class InstagramSEOEngine:
    SEO_HASHTAG_POOLS = {
        "dharmik_bhajan": [
            ["#Mahadev", "#HarHarMahadev", "#Bhajan", "#DharmikReels", "#SanatanDharma"],
            ["#JaiShriKrishna", "#RadheRadhe", "#KrishnaBhajan", "#BhaktiReels", "#Vrindavan"],
            ["#JaiBajrangbali", "#HanumanJi", "#MorningBhajan", "#DevotionalReels", "#Sanatan"],
            ["#Bholenath", "#Kedarnath", "#ShivBhajan", "#Aarti", "#BhaktiStatus"]
        ],
        "viral_trending": [
            ["#ViralReels", "#TrendingIndia", "#ExplorePage", "#AmazingFacts", "#ReelsIndia"],
            ["#TrendingNow", "#ViralVideo", "#DidYouKnow", "#IndiaReels", "#DailyFacts"],
            ["#FactReels", "#MindBlown", "#ViralContent", "#ShortsIndia", "#Explore"]
        ],
        "psychology_facts": [
            ["#PsychologyFacts", "#HindiFacts", "#AmazingFacts", "#FactsInHindi", "#DailyFacts"],
            ["#HumanPsychology", "#MindsetHindi", "#PsychologyTips", "#FactsDaily", "#ExploreIndia"]
        ],
        "chase": [["#GTA6", "#GTAVI", "#GTA6Gameplay", "#ViceCity", "#GTA6Clips"]],
        "crash": [["#GTA6", "#GamingFails", "#GTAVI", "#GTA6Moments", "#GamingReels"]],
        "stunt": [["#GTA6", "#GTAStunts", "#GTAVI", "#ViceCity", "#GTA6Gaming"]],
        "NPC chaos": [["#GTA6", "#Leonida", "#GTA6Memes", "#GamingClips", "#GTA6Clips"]],
        "heist": [["#GTA6", "#GTAHeist", "#GTAVI", "#GTA6News", "#GamingReels"]],
        "gta_gaming": [["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingReels"]],
        "livestream_gaming": [["#GamingReels", "#LiveStreamClips", "#IndianGaming", "#GTARP", "#ViralGaming"]],
        "hindi_comedy": [["#HindiComedy", "#DesiMemes", "#FunnyReels", "#ComedyIndia", "#ViralReels"]],
    }

    HOOK_POOLS = {
        "dharmik_bhajan": [
            "Subah Yeh Pavitra Darshan Zaroor Karein",
            "Dil Se Likhein Har Har Mahadev",
            "Aaj Ka Shubh Bhajan & Ashirwad",
            "Radhe Krishna Naam Se Din Shuru Karein",
            "Hanuman Ji Har Sankat Door Karenge",
            "Mann Ko Shanti Dene Wala Bhajan"
        ],
        "viral_trending": [
            "99 Percent Log Yeh Baat Nahi Jaante",
            "Aaj Internet Par Yeh Viral Ho Raha Hai",
            "Last Second Tak Zaroor Dekhna",
            "Yeh Dekh Kar Aap Bhi Hairan Rahoge",
            "Bharat Mein Sabse Zyada Trending Video"
        ],
        "psychology_facts": [
            "Human Psychology Ka Sabse Bada Raaz",
            "Dimag Padhne Ki Yeh Trick Seekho",
            "Log Aapke Baare Mein Kya Sochte Hain",
            "Real Psychology Fact Jo Life Badal De",
            "99 Percent Log Yeh Galti Karte Hain"
        ],
        "chase": ["GTA 6 Vice City 5-Star Cops", "Impossible Police Escape In GTA 6"],
        "crash": ["GTA 6 Vehicle Physics Test", "Insane Supercar Crash In Leonida"],
        "stunt": ["Insane GTA 6 Stunt Landing", "Cleanest Ramp Jump In Vice City"],
        "NPC chaos": ["GTA 6 Leonida NPC AI Is Crazy", "Florida NPCs Have Zero Chill"],
        "heist": ["GTA 6 Heist Getaway Route", "Cleanest Bank Escape Ever"],
        "gta_gaming": ["GTA 6 Viral Gameplay Moment", "Next-Gen GTA 6 Graphics Realism"],
        "livestream_gaming": ["Live Stream Par Ye Kya Ho Gaya", "Unbelievable Live Gaming Clutch"],
        "hindi_comedy": ["Hasna Mana Hai Wait For End", "Desi Comedy Best Viral Scene"],
    }

    CAPTION_LINE1_POOLS = {
        "dharmik_bhajan": [
            "Comment mein 'Har Har Mahadev' zaroor likhein!",
            "Aaj ka din shubh ho! Share with someone who needs blessings.",
            "Jai Shri Krishna! Dil ko sukoon dene wala bhajan.",
            "Jai Bajrangbali! Subah-shaam bhakti se positive energy milti hai.",
            "Radhe Radhe! Is pavitra darshan ko save aur share karein."
        ],
        "viral_trending": [
            "Kya aapko iske baare mein pehle pata tha?",
            "Last second dekh kar aapka kya reaction tha?",
            "Apne dost ko tag karo jise yeh dekhna chahiye!",
            "Yeh trending video save karo aur comment mein apni rai do!"
        ],
        "psychology_facts": [
            "Kya aapne kabhi yeh psychology fact notice kiya hai?",
            "Apne best friend ko bhejo aur unka reaction dekho!",
            "Save this reel! Roz kuch naya seekhne ke liye follow karein."
        ]
    }

    @classmethod
    def generate_viral_seo_package(
        cls,
        event_type: str,
        streamer_handle: str,
        topic_keyword: str = "dharmik_bhajan"
    ) -> Dict[str, Any]:
        """Creates varied, spam-safe, SEO-optimized Reel Hooks, Captions, and 5 Hashtags."""
        handle = streamer_handle.replace("@", "").strip() or "desi.pulse09"

        hooks = cls.HOOK_POOLS.get(event_type, ["Wait For The Ending"])
        hook_text = random.choice(hooks)

        if event_type in cls.CAPTION_LINE1_POOLS:
            line1 = random.choice(cls.CAPTION_LINE1_POOLS[event_type])
            if event_type == "dharmik_bhajan":
                cta = "Follow @desi.pulse09 for daily bhajan & darshan!"
            elif event_type == "viral_trending":
                cta = "Comment 'MORE' & follow @desi.pulse09 daily!"
            else:
                cta = "Comment 'FACTS' & follow @desi.pulse09 daily!"
            caption = f"{line1}\nVia @{handle} | @desi.pulse09\n{cta}"
        else:
            fallback_captions = {
                "chase": f"GTA 6 Vice City police chase is insane!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for map & follow!",
                "crash": f"GTA 6 crash physics look way too real!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for 4K link & follow!",
                "stunt": f"Cleanest GTA 6 stunt jump in Vice City!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for spot & follow!",
                "NPC chaos": f"GTA 6 Leonida NPC chaos has zero chill!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for more & follow!",
                "heist": f"Would you survive this GTA 6 heist escape?\nVia @{handle} | @desi.pulse09\nComment 'GTA6' for guide & follow!",
                "gta_gaming": f"GTA 6 gameplay realism is next level!\nVia @{handle} | @desi.pulse09\nComment 'GTA6' & follow daily!",
                "livestream_gaming": f"Crazy live stream gaming clutch moment!\nVia @{handle} | @desi.pulse09\nComment 'LIVE' & follow for daily clips!",
                "hindi_comedy": f"Best Hindi comedy clip — wait for the end!\nVia @{handle} | @desi.pulse09\nComment 'COMEDY' & follow daily!",
            }
            caption = fallback_captions.get(
                event_type,
                f"Wait till the end! Viral reel!\nVia @{handle} | @desi.pulse09\nFollow @desi.pulse09 for daily drops!"
            )

        if len(caption) > 195:
            caption = caption[:192] + "..."

        tag_pool = cls.SEO_HASHTAG_POOLS.get(
            event_type,
            [["#ViralReels", "#TrendingNow", "#DailyReels", "#IndiaReels", "#ExplorePage"]]
        )
        tags = random.choice(tag_pool)

        return {
            "hook": hook_text,
            "caption": caption,
            "caption_length": len(caption),
            "hashtags": tags,
            "full_post": f"{caption}\n\n{' '.join(tags)}",
            "seo_keywords": [topic_keyword, event_type, "Instagram Reels", "Viral"]
        }
