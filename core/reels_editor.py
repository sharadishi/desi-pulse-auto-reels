"""
core/reels_editor.py
Viral gaming short-form editor module specializing in GTA 6 (Vice City / Leonida) Instagram Reels.
Generates:
1. Hook (First 2 seconds on-screen text): 4-7 words, instant curiosity, no spoilers.
2. Instagram Caption:
   - Line 1: Engaging question or bold reaction to drive comments.
   - Line 2: Streamer credit ("Clip via @[StreamerHandle]").
   - Line 3: Call-to-action ("Follow for daily GTA 6 chaos").
   Total caption strictly < 200 characters.
3. Hashtags: Exactly 5 targeted tags.
"""

import os
import re
import json
import random
import requests
from typing import Dict, Any, Optional, Tuple

class ReelsMetadata:
    def __init__(self, hook: str, caption_line1: str, streamer_handle: str, hashtags: list):
        self.hook = hook.strip()
        self.caption_line1 = caption_line1.strip()
        self.streamer_handle = streamer_handle.replace("@", "").strip()
        self.cta = "Follow for daily GTA 6 chaos"
        self.hashtags = hashtags[:5]

        # Ensure hook is 4 to 7 words
        words = self.hook.split()
        if len(words) < 4:
            self.hook = f"{self.hook} in GTA 6"
        elif len(words) > 7:
            self.hook = " ".join(words[:7])

        # Validate caption length < 200 chars
        self.caption = self._build_caption()
        if len(self.caption) > 195:
            # Trim line 1 if necessary to guarantee under 200 limit
            allowed = 195 - len(f"\nClip via @{self.streamer_handle}\n{self.cta}")
            self.caption_line1 = self.caption_line1[:allowed].rstrip(" ,-!?") + "..."
            self.caption = self._build_caption()

    def _build_caption(self) -> str:
        return f"{self.caption_line1}\nClip via @{self.streamer_handle}\n{self.cta}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hook": self.hook,
            "caption": self.caption,
            "caption_length": len(self.caption),
            "hashtags": self.hashtags,
            "full_post": f"{self.caption}\n\n{' '.join(self.hashtags)}"
        }

    def __repr__(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


class GTA6ReelsEditor:
    VALID_EVENT_TYPES = [
        "chase", "crash", "stunt", "heist",
        "combat", "NPC chaos", "streamer reaction"
    ]

    # Hand-crafted high-converting prompt templates for GTA 6 / Leonida
    HEURISTIC_PRESETS = {
        "chase": {
            "hooks": [
                "He thought Vice City cops gave up",
                "Watch this 5-star escape attempt",
                "Leonida police do not play around",
                "He really tried to outrun this",
                "How did this chase even end"
            ],
            "reactions": [
                "How did he survive 5 stars here?!",
                "Are GTA 6 cops way too aggressive?",
                "Best getaway driver in Vice City?",
                "I didn't expect the cops to do that!"
            ],
            "tags": ["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingReels"]
        },
        "crash": {
            "hooks": [
                "The crash physics look so realistic",
                "He did not see that coming",
                "Worst possible timing for a crash",
                "Vehicle damage in GTA 6 is wild",
                "That collision caught everyone off guard"
            ],
            "reactions": [
                "Did you see that vehicle deformation?!",
                "Rate this car crash from 1 to 10!",
                "There was zero chance of surviving that.",
                "How is the car still driving after this?"
            ],
            "tags": ["#GTA6", "#GTA6Crashes", "#GTAVI", "#GamingFails", "#ViceCity"]
        },
        "stunt": {
            "hooks": [
                "No way this landing actually worked",
                "First insane stunt in Vice City",
                "He actually pulled this stunt off",
                "Did he just calculate this jump",
                "Craziest ramp jump in Leonida history"
            ],
            "reactions": [
                "Rate this stunt from 1 to 10!",
                "Did he land this on purpose or accident?",
                "Cleanest jump in Vice City so far!",
                "Bro thinks he is in Fast & Furious!"
            ],
            "tags": ["#GTA6", "#GTAStunts", "#GTAVI", "#GamingReels", "#ViceCity"]
        },
        "heist": {
            "hooks": [
                "The heist plan went horribly wrong",
                "Nobody saw this getaway coming",
                "He fumbled the entire bag here",
                "Cleanest robbery escape in Leonida history",
                "Watch what happened during the getaway"
            ],
            "reactions": [
                "Would you have escaped this heist?!",
                "Cleanest getaway or total fluke?",
                "Who messed up the heist plan here?",
                "The bag was literally right there!"
            ],
            "tags": ["#GTA6", "#GTAHeist", "#GTAVI", "#GTA6Clips", "#GamingReels"]
        },
        "combat": {
            "hooks": [
                "He was completely surrounded right here",
                "This shootout got out of hand",
                "Watch his clutch in this gunfight",
                "He picked a fight with wrong crew",
                "Never let them corner you here"
            ],
            "reactions": [
                "How did he win that gunfight?!",
                "Cleanest clutch in Vice City history!",
                "Would you survive this shootout?",
                "The enemy AI pushed so aggressively!"
            ],
            "tags": ["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingClips"]
        },
        "NPC chaos": {
            "hooks": [
                "Leonida NPCs are completely unhinged now",
                "GTA 6 NPCs have zero chill",
                "This NPC interaction broke the game",
                "What was this NPC even doing",
                "Leonida Florida energy is too real"
            ],
            "reactions": [
                "Ain't no way the AI did that...",
                "Why are GTA 6 NPCs so chaotic?!",
                "Florida man energy is in full effect!",
                "Did the developers script this NPC?!"
            ],
            "tags": ["#GTA6", "#Leonida", "#GTA6Moments", "#GamingFails", "#GTA6Clips"]
        },
        "streamer reaction": {
            "hooks": [
                "He was not ready for this",
                "Watch him lose his mind completely",
                "His instant reaction says it all",
                "He couldn't believe what just happened",
                "The most dramatic reaction in GTA 6"
            ],
            "reactions": [
                "His reaction broke my headphones...",
                "Did he overreact or completely valid?!",
                "I would react the exact same way!",
                "He was speechless for a solid minute!"
            ],
            "tags": ["#GTA6", "#StreamerMoments", "#GTAVI", "#GamingReels", "#GTA6Clips"]
        }
    }

    def __init__(self, provider: str = "openrouter", api_key: Optional[str] = None, model: Optional[str] = None):
        self.provider = provider.lower()
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or "meta-llama/llama-3.3-70b-instruct"

    def generate(self, transcript: str, event_type: str, streamer_handle: str) -> ReelsMetadata:
        """
        Generate Reel Hook, Caption, and 5 Hashtags.
        Uses LLM if available, otherwise falls back to smart contextual heuristics.
        """
        event_norm = event_type.strip()
        matched_event = None
        for key in self.VALID_EVENT_TYPES:
            if key.lower() in event_norm.lower():
                matched_event = key
                break
        if not matched_event:
            matched_event = "streamer reaction" if "scream" in transcript.lower() or "what" in transcript.lower() else "chase"

        # Attempt LLM generation if configured
        if self.provider == "openrouter" and self.api_key:
            try:
                llm_result = self._call_openrouter(transcript, matched_event, streamer_handle)
                if llm_result:
                    return llm_result
            except Exception as e:
                print(f"[GTA6ReelsEditor] LLM call failed ({e}), falling back to heuristic engine.")

        # Heuristic Generator
        return self._generate_heuristic(transcript, matched_event, streamer_handle)

    def _generate_heuristic(self, transcript: str, event_type: str, streamer_handle: str) -> ReelsMetadata:
        preset = self.HEURISTIC_PRESETS.get(event_type, self.HEURISTIC_PRESETS["chase"])
        
        # Pick hook based on transcript hints or random
        hook = random.choice(preset["hooks"])
        reaction = random.choice(preset["reactions"])
        tags = preset["tags"]

        return ReelsMetadata(
            hook=hook,
            caption_line1=reaction,
            streamer_handle=streamer_handle,
            hashtags=tags
        )

    def _call_openrouter(self, transcript: str, event_type: str, streamer_handle: str) -> Optional[ReelsMetadata]:
        prompt = f"""You are a viral gaming short-form editor specializing in GTA 6 (Vice City / Leonida) Instagram Reels.
Given the clip transcript and event type:
- Event Type: {event_type}
- Streamer: @{streamer_handle}
- Transcript: "{transcript}"

Produce a JSON object with:
1. "hook": 4-7 words punchy on-screen text for the first 2 seconds that creates instant curiosity without spoiling ending.
2. "caption_line1": 1 engaging question or bold reaction to drive comments (must keep total caption under 200 chars).
3. "hashtags": array of exactly 5 targeted tags (e.g. ["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingReels"]).

Respond ONLY with valid JSON.
"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=12)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            # Extract json block
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                return ReelsMetadata(
                    hook=data.get("hook", "Watch what happened in GTA 6"),
                    caption_line1=data.get("caption_line1", "Did you see that coming?!"),
                    streamer_handle=streamer_handle,
                    hashtags=data.get("hashtags", ["#GTA6", "#GTAVI", "#GTA6Clips", "#ViceCity", "#GamingReels"])
                )
        return None
