"""
test_pipeline.py - Comprehensive Unit & Integration Tests for GTA 6 Pipeline
"""

import os
import unittest
import yaml
from core.reels_editor import GTA6ReelsEditor, ReelsMetadata
from core.event_detector import GTA6EventDetector, HighlightEvent
from core.video_processor import VideoProcessor
from core.publisher import ReelsPublisher
from core.seo_optimizer import InstagramSEOEngine

class TestGTA6Pipeline(unittest.TestCase):
  
    def setUp(self):
        with open("config.yaml", "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
        self.editor = GTA6ReelsEditor()
        self.detector = GTA6EventDetector()
        self.v_proc = VideoProcessor(self.config)

    def test_reels_editor_all_event_types(self):
        """Test that all 7 event types satisfy the viral reels guidelines."""
        events = [
            ("chase", "We got five stars right now the cops are setting up road blocks!"),
            ("crash", "Oh no I lost control and totaled the car into the billboard!"),
            ("stunt", "Watch this ramp off the top of the skyscraper landing clean!"),
            ("heist", "Grab all the cash from the bank vault before the SWAT arrives!"),
            ("combat", "I'm surrounded by enemies taking heavy fire clutch this gunfight!"),
            ("NPC chaos", "This NPC just punched an alligator and stole a jet ski!"),
            ("streamer reaction", "Bro are you serious right now what did I just witness?!")
        ]
        streamer = "ViceCityPro"

        for event_type, transcript in events:
            with self.subTest(event=event_type):
                meta = self.editor.generate(transcript, event_type, streamer)
                
                # Rule 1: Hook is 4 to 7 words
                words = meta.hook.split()
                self.assertTrue(4 <= len(words) <= 7, f"Hook '{meta.hook}' has {len(words)} words, expected 4-7.")

                # Rule 2: Caption format & constraints
                lines = meta.caption.split("\n")
                self.assertEqual(len(lines), 3, f"Caption should have exactly 3 lines: {lines}")
                self.assertTrue(lines[1].startswith("Clip via @ViceCityPro"), f"Line 2 incorrect: {lines[1]}")
                self.assertEqual(lines[2], "Follow for daily GTA 6 chaos", f"Line 3 incorrect: {lines[2]}")
                
                # Rule 3: Caption total length strictly under 200 characters
                self.assertLess(len(meta.caption), 200, f"Caption length {len(meta.caption)} exceeds 200 chars.")

                # Rule 4: Exactly 5 hashtags
                self.assertEqual(len(meta.hashtags), 5, f"Expected 5 hashtags, got {len(meta.hashtags)}: {meta.hashtags}")

    def test_duration_locking(self):
        """Test that highlight clips are clamped between 20 and 55 seconds."""
        # Short clip clamped to 20s
        short_clip = HighlightEvent("chase", 10.0, 15.0, 0.9, "Short chase")
        self.assertEqual(short_clip.duration, 20.0)

        # Long clip clamped to 55s
        long_clip = HighlightEvent("combat", 10.0, 80.0, 0.95, "Long shootout")
        self.assertEqual(long_clip.duration, 55.0)

        # Valid mid-range clip preserved
        mid_clip = HighlightEvent("stunt", 10.0, 45.0, 0.85, "Mid stunt")
        self.assertEqual(mid_clip.duration, 35.0)

    def test_ass_subtitles_and_safe_margins(self):
        """Test ASS subtitle generator output and safe zone positioning."""
        words_data = [
            {"word": "GTA", "start": 0.5, "end": 0.8},
            {"word": "SIX", "start": 0.8, "end": 1.2},
            {"word": "POLICE", "start": 1.2, "end": 1.6},
            {"word": "CHASE", "start": 1.6, "end": 2.1}
        ]
        out_ass = "storage/clips/test_subtitles.ass"
        os.makedirs("storage/clips", exist_ok=True)
        self.v_proc.generate_ass_subtitles(words_data, "Leonida police do not play", out_ass)
        
        self.assertTrue(os.path.exists(out_ass))
        with open(out_ass, "r", encoding="utf-8") as f:
            content = f.read()

        # Check safe zone margin (420px margin from bottom to avoid IG overlays)
        self.assertIn("MarginV, Encoding", content)
        self.assertIn(",420,1", content)
        # Check Hook Banner present
        self.assertIn("HookBanner", content)
        self.assertIn("[ LEONIDA POLICE DO NOT PLAY ]", content)
        # Check Follow CTA and watermark overlays for follower growth
        self.assertIn("Watermark", content)
        self.assertIn("FollowCTA", content)

        # Verify 60s duration allowed and full-frame decrease scaling (never crops left/right edges)
        cmd_60 = self.v_proc.build_ffmpeg_command("in.mp4", 0.0, 60.0, out_ass, "out.mp4")
        t_idx = cmd_60.index("-t")
        self.assertEqual(float(cmd_60[t_idx + 1]), 60.0)
        fc_idx = cmd_60.index("-filter_complex")
        self.assertIn("force_original_aspect_ratio=decrease", cmd_60[fc_idx + 1])

    def test_publisher_review_first_queue(self):
        """Test the 5-clip review-first queue threshold and transition to hands-off posting."""
        test_cfg = dict(self.config)
        test_cfg["publishing"] = dict(self.config.get("publishing", {}), review_first_count=5)
        publisher = ReelsPublisher(test_cfg)
        # Preserve existing queue_state.json so tests never overwrite production state
        state_backup = None
        if os.path.exists(publisher.state_file):
            with open(publisher.state_file, "r", encoding="utf-8") as bf:
                state_backup = bf.read()
        try:
            publisher.state = {"total_reviewed": 0, "hands_off_mode": False, "queue": []}
            publisher._save_state()

            # Enqueue 5 clips
            clip_ids = []
            for i in range(5):
                res = publisher.enqueue_clip(
                    clip_path=f"storage/clips/test_{i}.mp4",
                    metadata={"hook": "Test Hook", "caption": "Test Caption", "caption_length": 12, "hashtags": []},
                    streamer_handle=f"Streamer{i}",
                    event_type="chase"
                )
                clip_ids.append(res["id"])
                self.assertEqual(res["status"], "PENDING_REVIEW")

            # Approve first 4 clips - still in review phase
            for i in range(4):
                publisher.approve_clip(clip_ids[i])
                self.assertFalse(publisher.state["hands_off_mode"])

            # Approve 5th clip - threshold reached, should switch to hands-off mode
            publisher.approve_clip(clip_ids[4])
            self.assertTrue(publisher.state["hands_off_mode"])

            # 6th clip enqueued should now be automatically ready for scheduled release
            clip_6 = publisher.enqueue_clip(
                clip_path="storage/clips/test_6.mp4",
                metadata={"hook": "Auto Hook", "caption": "Auto Caption", "caption_length": 12, "hashtags": []},
                streamer_handle="Streamer6",
                event_type="combat"
            )
            self.assertEqual(clip_6["status"], "READY_FOR_SCHEDULE")
        finally:
            if state_backup is not None:
                with open(publisher.state_file, "w", encoding="utf-8") as bf:
                    bf.write(state_backup)

    def test_mixed_niches_seo_package(self):
        """Test SEO packages for Dharmik/Bhajan, Viral Trending, and Gaming niches."""
        for niche in [
            "dharmik_bhajan",
            "viral_trending",
            "psychology_facts",
            "gta_gaming",
            "livestream_gaming",
            "hindi_comedy"
        ]:
            with self.subTest(niche=niche):
                pkg = InstagramSEOEngine.generate_viral_seo_package(niche, "TestCreator")
                self.assertTrue(len(pkg["hook"]) >= 10)
                self.assertLess(pkg["caption_length"], 200)
                self.assertEqual(len(pkg["hashtags"]), 5)
                self.assertIn("@TestCreator", pkg["caption"])
                self.assertIn("@desi.pulse09", pkg["caption"])

    def test_growth_engine_top_niche_detection(self):
        """Test organic engagement niche scoring across copyright-safe niches."""
        from core.growth_engine import GrowthEngine
        posts = [
            {"caption": "Fun clip #GTA6", "like_count": 5, "comments_count": 1},
            {"caption": "Build assets #BusinessGuide #DesiPulse09", "like_count": 50, "comments_count": 10},
        ]
        self.assertEqual(GrowthEngine._detect_top_niche(posts), "ai_business_guide")

    def test_meaningful_image_post_generator(self):
        """Test 1080x1350 meaningful wisdom JPEG rendering and caption building."""
        from PIL import Image
        from core.image_post_generator import MeaningfulImagePostGenerator, LIFE_WISDOM_LIBRARY
        gen = MeaningfulImagePostGenerator(brand_handle="desi.pulse09")
        out_img = "storage/posts/test_wisdom_card.jpg"
        gen.render_post_image(LIFE_WISDOM_LIBRARY[0], out_img, theme_idx=0)
        self.assertTrue(os.path.exists(out_img))
        with Image.open(out_img) as im:
            self.assertEqual(im.size, (1080, 1350))
        cap = gen.build_caption(LIFE_WISDOM_LIBRARY[0])
        self.assertIn("@desi.pulse09", cap)
        if os.path.exists(out_img):
            os.remove(out_img)

    def test_story_reel_studio_prompt_pack(self):
        """Test StoryReelStudio script library rotation & prompt generation."""
        from core.story_reel_studio import StoryReelStudio, STORY_SCRIPTS
        self.assertGreaterEqual(len(STORY_SCRIPTS["cartoon_story"]), 4)
        self.assertGreaterEqual(len(STORY_SCRIPTS["business_guide"]), 4)
        studio = StoryReelStudio(self.config, brand_handle="desi.pulse09")
        used_backup = None
        if os.path.exists(studio.used_file):
            with open(studio.used_file, "r", encoding="utf-8") as bf:
                used_backup = bf.read()
        try:
            s1 = studio.pick_script("business_guide")
            s2 = studio.pick_script("business_guide")
            self.assertNotEqual(s1["id"], s2["id"])
            pack_path = studio.export_prompt_pack(s1, "business_guide")
            self.assertTrue(os.path.exists(pack_path))
            with open(pack_path, "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("DEEPSEEK", txt)
            self.assertIn("WEAVY AI", txt)
            self.assertIn("SPEECHMA", txt)
            if os.path.exists(pack_path):
                os.remove(pack_path)
        finally:
            if used_backup is not None:
                with open(studio.used_file, "w", encoding="utf-8") as bf:
                    bf.write(used_backup)

    def test_cli_help_parses_cleanly(self):
        """Ensure cli.py argparse definitions have no invalid format strings."""
        import subprocess, sys
        res = subprocess.run([sys.executable, "cli.py", "--help"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)

if __name__ == "__main__":
    unittest.main()
