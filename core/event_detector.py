"""
core/event_detector.py
GTA 6 Highlights Detector Plugin interface (mimicking ColinGPT9/Grand-Theft-Auto-6-Clips-Kitty-Plugin).
Detects in-game events and calculates optimal 20-55 second clip boundaries.
Categories: chase, crash, stunt, heist, combat, NPC chaos, streamer reaction.
"""

import re
from typing import List, Dict, Any, Optional

class HighlightEvent:
    def __init__(self, event_type: str, start_time: float, end_time: float, score: float, description: str):
        self.event_type = event_type
        # Lock duration between 20 and 55 seconds
        duration = end_time - start_time
        if duration < 20.0:
            pad = (20.0 - duration) / 2.0
            start_time = max(0.0, start_time - pad)
            end_time = start_time + 20.0
        elif duration > 55.0:
            end_time = start_time + 55.0

        self.start_time = round(start_time, 2)
        self.end_time = round(end_time, 2)
        self.duration = round(self.end_time - self.start_time, 2)
        self.score = round(score, 2)
        self.description = description

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_type": self.event_type,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "score": self.score,
            "description": self.description
        }


class GTA6EventDetector:
    KEYWORDS = {
        "chase": [
            "cop", "cops", "police", "star", "stars", "siren", "sirens",
            "evade", "pulled over", "roadblock", "heli", "helicopter", "swat"
        ],
        "crash": [
            "crash", "crashed", "wrecked", "totaled", "smashed", "collision",
            "windshield", "flipped over", "physics"
        ],
        "stunt": [
            "jump", "ramp", "landed", "roof", "flip", "barrel roll",
            "stunt", "calculated", "insane jump", "boost"
        ],
        "heist": [
            "heist", "vault", "bag", "loot", "alarm", "take the cash",
            "diamonds", "getaway", "drill", "robbery"
        ],
        "combat": [
            "shootout", "gunfight", "sniper", "rpg", "rocket", "headshot",
            "wasted", "clutch", "grenade", "armor"
        ],
        "NPC chaos": [
            "npc", "pedestrian", "citizen", "alligator", "florida",
            "gator", "ragdoll", "glitch", "what is he doing", "unhinged"
        ],
        "streamer reaction": [
            "no way", "oh my god", "omg", "are you serious", "what just happened",
            "bro what", "screaming", "laughing", "dead", "i cannot believe"
        ]
    }

    def __init__(self, min_confidence: float = 0.70):
        self.min_confidence = min_confidence

    def analyze_transcript_segments(self, segments: List[Dict[str, Any]]) -> List[HighlightEvent]:
        """
        Analyze transcribed chunks with timestamp and text to find high-scoring highlight segments.
        Each segment in segments: {"start": float, "end": float, "text": str}
        """
        events = []
        for seg in segments:
            text = seg.get("text", "").lower()
            start = seg.get("start", 0.0)
            end = seg.get("end", start + 30.0)

            # Score each event category based on keyword density
            category_scores = {}
            for category, words in self.KEYWORDS.items():
                hits = sum(1 for w in words if re.search(rf"\b{re.escape(w)}\b", text))
                if hits > 0:
                    category_scores[category] = hits

            if category_scores:
                best_cat = max(category_scores, key=category_scores.get)
                score = min(1.0, 0.65 + (category_scores[best_cat] * 0.12))
                
                if score >= self.min_confidence:
                    events.append(HighlightEvent(
                        event_type=best_cat,
                        start_time=max(0.0, start - 3.0), # give 3s context before
                        end_time=end + 5.0,
                        score=score,
                        description=f"Detected {best_cat} event: '{seg.get('text', '')[:40]}...'"
                    ))

        # Default fallback highlight if no specific keywords triggered
        if not events and segments:
            first_seg = segments[0]
            events.append(HighlightEvent(
                event_type="streamer reaction",
                start_time=first_seg.get("start", 0.0),
                end_time=first_seg.get("start", 0.0) + 30.0,
                score=0.75,
                description="Default gameplay highlight clip"
            ))

        return events
