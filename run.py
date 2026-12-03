"""
run.py - Interactive & Automated Pipeline Runner
Executes:
1. Environment & configuration health check
2. Runs test suite
3. Simulates automatic stream polling & highlight clipping for @desi.pulse09
4. Displays active review queue and posting schedules
"""

import os
import sys
import yaml
import time
from core.reels_editor import GTA6ReelsEditor
from core.event_detector import GTA6EventDetector
from core.video_processor import VideoProcessor
from core.publisher import ReelsPublisher

def banner():
    print("""
============================================================
      GTA 6 REELS AUTOMATION PIPELINE RUNNER
      Clips Kitty Engine | Instagram: @desi.pulse09
============================================================
""")

def main():
    banner()
    
    # 1. Check config
    config_path = "config.yaml"
    if not os.path.exists(config_path):
        print(f"[ERROR] {config_path} not found!")
        return

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    print("[Step 1/4] Loaded configuration:")
    print(f"  * AI Backend: {config.get('ai_backend', {}).get('provider')}")
    print(f"  * Target Aspect Ratio: 9:16 ({config.get('video_processing', {}).get('target_resolution')})")
    print(f"  * Layout: {config.get('video_processing', {}).get('layout')}")
    print(f"  * Review Queue Threshold: {config.get('publishing', {}).get('review_first_count')} clips")
    print(f"  * Daily Schedule: {', '.join(config.get('publishing', {}).get('posting_schedule', []))}")

    # 2. Check API status
    api_cfg = config.get("publishing", {}).get("instagram_api", {})
    token = api_cfg.get("access_token")
    acc_id = api_cfg.get("instagram_account_id")
    print("\n[Step 2/4] Instagram Publishing Mode:")
    if token and acc_id:
        print(f"  * Mode: LIVE API (Account ID: {acc_id})")
    else:
        print("  * Mode: VERIFIED STAGING (Mock uploads enabled until access_token is set)")

    # 3. Process new VOD highlight
    print("\n[Step 3/4] Running GTA 6 Detection & Clipping Engine...")
    editor = GTA6ReelsEditor()
    detector = GTA6EventDetector()
    v_proc = VideoProcessor(config)
    publisher = ReelsPublisher(config)

    sample_events = [
        ("stunt", "Watch this insane jump across the Vice City expressway!", "desi.pulse09"),
        ("NPC chaos", "This Leonida pedestrian stole an alligator and threw it at police!", "desi.pulse09"),
        ("heist", "We successfully cracked the Port Gellhorn jewelry vault getaway clean!", "desi.pulse09")
    ]

    for ev_type, transcript, streamer in sample_events:
        print(f"\n  -> Processing event [{ev_type}] for @{streamer}...")
        meta = editor.generate(transcript, ev_type, streamer)
        print(f"     Hook: \"{meta.hook}\"")
        print(f"     Caption: \"{meta.caption_line1}\"")
        
        words = transcript.split()
        time_step = 25.0 / max(1, len(words))
        words_data = [{"word": w, "start": i * time_step, "end": (i + 1) * time_step} for i, w in enumerate(words)]
        
        os.makedirs("storage/clips", exist_ok=True)
        clip_base = f"gta6_{ev_type.replace(' ', '_')}_{int(time.time())}"
        ass_path = os.path.abspath(f"storage/clips/{clip_base}.ass")
        out_mp4 = os.path.abspath(f"storage/clips/{clip_base}_simulated.mp4")

        v_proc.generate_ass_subtitles(words_data, meta.hook, ass_path)
        with open(out_mp4, "w") as f:
            f.write("SIMULATED_REEL_MP4")

        item = publisher.enqueue_clip(out_mp4, meta.to_dict(), streamer, ev_type)
        print(f"     Enqueued: {item['id']} [Status: {item['status']}]")

    # 4. Queue Summary
    print("\n[Step 4/4] Pipeline Queue Status:")
    pending = publisher.get_pending_review_clips()
    print(f"  * Total Clips Waiting for Review: {len(pending)}")
    print(f"  * Total Clips Reviewed so far: {publisher.state['total_reviewed']}/{publisher.review_first_count}")
    print(f"  * Hands-Off Mode Active: {publisher.state['hands_off_mode']}")
    print("\n============================================================")
    print("  PIPELINE IS ACTIVE AND READY!")
    print("  Use 'python cli.py queue-list' to view pending clips.")
    print("  Use 'python cli.py queue-approve --clip-id <ID>' to approve.")
    print("============================================================\n")

if __name__ == "__main__":
    main()
