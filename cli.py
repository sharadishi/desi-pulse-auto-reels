"""
cli.py - Master CLI for GTA 6 Clips Kitty & Instagram Reels Pipeline
Commands:
  python cli.py generate-metadata --transcript "..." --event "chase" --streamer "ViceCityKing"
  python cli.py process --input sample.mp4 --streamer "GamerX" [--event "chase"]
  python cli.py queue-list
  python cli.py queue-approve --clip-id <ID>
  python cli.py publish --clip-id <ID>
"""

import os
import sys
import argparse
import yaml
import json
from core.reels_editor import GTA6ReelsEditor
from core.event_detector import GTA6EventDetector
from core.video_processor import VideoProcessor
from core.publisher import ReelsPublisher
from core.growth_engine import GrowthEngine
from core.story_reel_studio import StoryReelStudio

def load_config(config_path: str = "config.yaml") -> dict:
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}

def main():
    parser = argparse.ArgumentParser(description="GTA 6 Instagram Reels Automation Pipeline")
    subparsers = parser.add_subparsers(dest="command", help="Available pipeline commands")

    # Command: generate-metadata
    meta_parser = subparsers.add_parser("generate-metadata", help="Generate viral Hook, Caption (<200 char), and 5 Hashtags")
    meta_parser.add_argument("--transcript", required=True, help="Clip spoken dialogue or transcript")
    meta_parser.add_argument("--event", required=True, choices=["chase", "crash", "stunt", "heist", "combat", "NPC chaos", "streamer reaction"], help="Event type")
    meta_parser.add_argument("--streamer", required=True, help="Streamer handle (without or with @)")

    # Command: process
    proc_parser = subparsers.add_parser("process", help="Process video into 9:16 Reel with captions, hook & queue it")
    proc_parser.add_argument("--input", required=True, help="Input video file path or URL")
    proc_parser.add_argument("--streamer", required=True, help="Streamer handle")
    proc_parser.add_argument("--event", default=None, help="Force event type (optional)")
    proc_parser.add_argument("--start", type=float, default=0.0, help="Clip start time in seconds")
    proc_parser.add_argument("--duration", type=float, default=30.0, help="Clip duration in seconds (20-55s)")
    proc_parser.add_argument("--transcript", default="Look at the cops swarming! We need to escape right now!", help="Transcript text")

    # Command: queue-list
    subparsers.add_parser("queue-list", help="List clips waiting in the Review-First Queue")

    # Command: queue-approve
    appr_parser = subparsers.add_parser("queue-approve", help="Approve a clip in the review queue")
    appr_parser.add_argument("--clip-id", required=True, help="ID of the clip to approve")

    # Command: queue-approve-all
    subparsers.add_parser("queue-approve-all", help="Approve all pending clips in review queue")

    # Command: publish
    pub_parser = subparsers.add_parser("publish", help="Publish approved clip to Instagram Reels")
    pub_parser.add_argument("--clip-id", required=True, help="ID of the clip to publish")
    pub_parser.add_argument("--video-url", default=None, help="Public URL for Meta Graph API")

    # Command: publish-all-approved
    subparsers.add_parser("publish-all-approved", help="Publish all approved clips to Instagram Reels")

    # Command: growth-report
    subparsers.add_parser("growth-report", help="Sync live Instagram follower stats, top niche, and reply to new comments")

    # Command: story-reel
    sr_parser = subparsers.add_parser("story-reel", help="Generate & publish AI Cartoon Story or Business Guide Reel (Weavy/Speechma or Auto)")
    sr_parser.add_argument("--topic", default="business_guide", choices=["business_guide", "cartoon_story"], help="Story mode")
    sr_parser.add_argument("--clips", nargs="*", default=None, help="Optional Weavy/Zsky/Pictory/Steve MP4 clip paths")
    sr_parser.add_argument("--voice", default=None, help="Optional Speechma MP3 voiceover path")
    sr_parser.add_argument("--ai-visuals", action="store_true", help="Auto-generate completely free 3D Cartoon/Business AI scenes via Pollinations.ai")
    sr_parser.add_argument("--export-prompts", action="store_true", help="Only export DeepSeek/Weavy/Speechma prompt pack")
    sr_parser.add_argument("--publish", action="store_true", help="Publish finished Reel live to Instagram")

    args = parser.parse_args()
    config = load_config()

    if args.command == "generate-metadata":
        editor = GTA6ReelsEditor(
            provider=config.get("ai_backend", {}).get("provider", "openrouter"),
            api_key=config.get("ai_backend", {}).get("openrouter_api_key")
        )
        meta = editor.generate(
            transcript=args.transcript,
            event_type=args.event,
            streamer_handle=args.streamer
        )
        print("\n" + "="*50)
        print("  VIRAL GTA 6 INSTAGRAM REEL METADATA")
        print("="*50)
        print(f"1. Hook (First 2s on-screen text) [{len(meta.hook.split())} words]:")
        print(f"   \"{meta.hook}\"")
        print(f"\n2. Instagram Caption ({meta.to_dict()['caption_length']} characters):")
        print(meta.caption)
        print(f"\n3. Hashtags (Exactly 5):")
        print("   " + " ".join(meta.hashtags))
        print("="*50 + "\n")

    elif args.command == "process":
        editor = GTA6ReelsEditor()
        detector = GTA6EventDetector()
        v_proc = VideoProcessor(config)
        publisher = ReelsPublisher(config)

        event_type = args.event
        if not event_type:
            detected = detector.analyze_transcript_segments([{"start": args.start, "end": args.start + args.duration, "text": args.transcript}])
            event_type = detected[0].event_type if detected else "chase"

        # 1. Generate viral metadata
        meta = editor.generate(args.transcript, event_type, args.streamer)

        # 2. Build mock word timestamps for the transcript
        words = args.transcript.split()
        time_step = args.duration / max(1, len(words))
        words_data = []
        for idx, w in enumerate(words):
            words_data.append({
                "word": w,
                "start": round(args.start + (idx * time_step), 2),
                "end": round(args.start + ((idx + 1) * time_step), 2)
            })

        os.makedirs("storage/clips", exist_ok=True)
        clip_base = f"gta6_{event_type.replace(' ', '_')}_{int(args.start)}"
        ass_path = os.path.abspath(f"storage/clips/{clip_base}.ass")
        out_mp4 = os.path.abspath(f"storage/clips/{clip_base}.mp4")

        # 3. Generate ASS subtitles (with Hook banner + Safe Zone)
        v_proc.generate_ass_subtitles(words_data, meta.hook, ass_path)
        print(f"[Pipeline] Subtitle file generated with safe zone margins: {ass_path}")

        # 4. Check if input video exists on disk
        if os.path.exists(args.input):
            print(f"[Pipeline] Rendering 9:16 vertical split video to {out_mp4}...")
            v_proc.render_clip(args.input, args.start, args.duration, ass_path, out_mp4)
        else:
            print(f"[Pipeline] Source video '{args.input}' not present on disk. Mocking output bundle for queue staging.")
            out_mp4 = f"storage/clips/{clip_base}_simulated.mp4"
            with open(out_mp4, "w") as f:
                f.write("SIMULATED_REEL_MP4")

        # 5. Enqueue in Review-First Queue
        item = publisher.enqueue_clip(
            clip_path=out_mp4,
            metadata=meta.to_dict(),
            streamer_handle=args.streamer,
            event_type=event_type
        )
        print(f"[Pipeline] Successfully enqueued clip ID: {item['id']} (Status: {item['status']})")

    elif args.command == "queue-list":
        publisher = ReelsPublisher(config)
        pending = publisher.get_pending_review_clips()
        print(f"\n--- Review-First Queue ({len(pending)} pending) ---")
        for c in pending:
            print(f"ID: {c['id']} | Event: {c['event_type']} | Streamer: @{c['streamer_handle']}")
            print(f"Hook: \"{c['metadata']['hook']}\"")
            print(f"Caption ({c['metadata']['caption_length']} chars):\n{c['metadata']['caption']}")
            print("-" * 40)

    elif args.command == "queue-approve":
        publisher = ReelsPublisher(config)
        ok = publisher.approve_clip(args.clip_id)
        if ok:
            print(f"Clip {args.clip_id} APPROVED!")
        else:
            print(f"Clip {args.clip_id} could not be approved or not found.")

    elif args.command == "queue-approve-all":
        publisher = ReelsPublisher(config)
        count = publisher.approve_all()
        print(f"Approved {count} pending clips! Total reviewed: {publisher.state['total_reviewed']}/{publisher.review_first_count}")
        if publisher.state["hands_off_mode"]:
            print(">> HANDS-OFF MODE ACTIVATED: Future clips will auto-publish directly!")

    elif args.command == "publish":
        publisher = ReelsPublisher(config)
        res = publisher.publish_reel(args.clip_id, args.video_url)
        print(json.dumps(res, indent=2))

    elif args.command == "publish-all-approved":
        publisher = ReelsPublisher(config)
        approved = publisher.get_approved_clips()
        if not approved:
            print("No approved clips waiting for publication.")
        else:
            print(f"Publishing {len(approved)} approved clips...")
            for c in approved:
                res = publisher.publish_reel(c["id"])
                print(f"[{c['id']}] -> {res.get('message', res)}")

    elif args.command == "growth-report":
        growth = GrowthEngine(config)
        stats = growth.sync_follower_stats()
        comments = growth.engage_unanswered_comments(max_replies=5)
        print(json.dumps({"growth": stats, "comment_engagement": comments}, indent=2))

    elif args.command == "story-reel":
        studio = StoryReelStudio(config, brand_handle="desi.pulse09")
        if args.export_prompts:
            sc = studio.pick_script(args.topic)
            pack = studio.export_prompt_pack(sc, args.topic)
            print(f"[StoryReelStudio] Prompt pack exported to: {pack}")
        else:
            res = studio.build_story_reel(
                topic=args.topic,
                weavy_clips=args.clips,
                voice_path=args.voice,
                use_ai_visuals=args.ai_visuals
            )
            print(f"[StoryReelStudio] Rendered MP4: {res['mp4_path']} ({res['duration']}s)")
            print(f"[StoryReelStudio] Prompts Pack: {res['prompt_pack']}")
            if args.publish and res["success"]:
                publisher = ReelsPublisher(config)
                item = publisher.enqueue_clip(res["mp4_path"], res["metadata"], "desi.pulse09", args.topic)
                pub_res = publisher.publish_reel(item["id"])
                print("[StoryReelStudio] Publish Result:", json.dumps(pub_res, indent=2))

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
