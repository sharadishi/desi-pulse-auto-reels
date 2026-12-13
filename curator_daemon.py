"""
curator_daemon.py - 100% Copyright-Safe & Monetization-First Reels + Image Curator
Daily Rotating Slots (Zero TV-Show Claims, High Retention & Branding):
  Slot 1 (10:00 AM IST): Original AI Business & Income Guide (ai_business_guide) + Wisdom Image
  Slot 2 (01:00 PM IST): GTA 6 Gameplay & Viral Stunts (gta_gaming)
  Slot 3 (04:00 PM IST): Original AI 3D Cartoon Story (ai_cartoon_story)
  Slot 4 (07:00 PM IST): Creative Commons Psychology & Mind Facts (psychology_facts)
  Slot 5 (09:30 PM IST): YouTube Live Stream Gaming / Winning Niche Boost (livestream_gaming)
"""

import os
import sys
import yaml
import json
import argparse
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from core.seo_optimizer import InstagramSEOEngine
from core.video_processor import VideoProcessor
from core.publisher import ReelsPublisher
from core.viral_trend_detector import ViralTrendDetector
from core.growth_engine import GrowthEngine
from core.image_post_generator import MeaningfulImagePostGenerator, LIFE_WISDOM_LIBRARY
from core.story_reel_studio import StoryReelStudio

DAILY_SLOTS = [
    {"slot_id": 1, "time": "07:00", "niche": "dharmik_bhajan", "title": "Morning Dharmik & Bhajan Reel"},
    {"slot_id": 2, "time": "13:30", "niche": "viral_trending", "title": "Viral Trending India Reel"},
    {"slot_id": 3, "time": "19:30", "niche": "dharmik_bhajan", "title": "Evening Bhajan & Darshan Reel"},
    {"slot_id": 4, "time": "13:30", "niche": "ai_cartoon_story", "title": "Original AI Moral Story Reel"},
    {"slot_id": 5, "time": "19:30", "niche": "ai_business_guide", "title": "Original AI Business Guide Reel"}
]

def _infer_seo_key(niche: str, title: str) -> str:
    if niche != "gta_gaming":
        return niche
    lower = title.lower()
    if any(k in lower for k in ["cop", "police", "chase", "5 star", "5-star", "swat"]):
        return "chase"
    if any(k in lower for k in ["stunt", "jump", "ramp", "flip"]):
        return "stunt"
    if any(k in lower for k in ["crash", "wreck", "physics", "damage"]):
        return "crash"
    if any(k in lower for k in ["heist", "vault", "robbery", "getaway"]):
        return "heist"
    if any(k in lower for k in ["npc", "gator", "florida", "funny", "chaos"]):
        return "NPC chaos"
    return "gta_gaming"

def _ascii_words(text: str) -> list:
    # Keep ASS subtitle words ASCII/Latin-friendly so Impact font renders cleanly
    clean = "".join(ch if 32 <= ord(ch) < 127 else " " for ch in text)
    words = [w for w in clean.split() if w]
    return words[:12] if words else ["WAIT", "FOR", "THE", "END"]

def generate_daily_reels(
    channel_handle: str = "desi.pulse09",
    download_real: bool = True,
    publish_now: bool = False,
    max_clips: int = 1,
    forced_niche: str = None
):
    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    v_proc = VideoProcessor(config)
    publisher = ReelsPublisher(config)
    growth = GrowthEngine(config)
    raw_dir = config.get("publishing", {}).get("directories", {}).get("raw_vods", "storage/raw_vods")
    clips_dir = config.get("publishing", {}).get("directories", {}).get("clips", "storage/clips")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(clips_dir, exist_ok=True)

    used_ids_file = os.path.join("storage", "used_video_ids.json")
    used_ids = []
    if os.path.exists(used_ids_file):
        try:
            with open(used_ids_file, "r", encoding="utf-8") as uf:
                used_ids = json.load(uf)
        except Exception:
            used_ids = []

    slot_state_file = os.path.join("storage", "slot_state.json")
    next_slot_idx = 0
    if os.path.exists(slot_state_file):
        try:
            with open(slot_state_file, "r", encoding="utf-8") as sf:
                next_slot_idx = json.load(sf).get("next_slot_idx", 0) % len(DAILY_SLOTS)
        except Exception:
            next_slot_idx = 0

    print("\n" + "="*60)
    print("  MIXED VIRAL & NO-COPYRIGHT REELS ENGINE")
    print(f"  Account: @{channel_handle} | Niches: GTA6, Facts, Comedy, Live")
    print("="*60)

    # Sync live follower metrics & engage new viewer comments
    g_stats = growth.sync_follower_stats()
    if g_stats.get("success"):
        print(f"[Growth Engine] @{g_stats['username']} | Followers: {g_stats['followers_count']} ({g_stats['daily_delta']:+d}) | Posts: {g_stats['media_count']} | Top Niche: {g_stats['top_niche']}")
    c_stats = growth.engage_unanswered_comments(max_replies=5)
    if c_stats.get("replies_sent", 0) > 0:
        print(f"[Growth Engine] Replied to {c_stats['replies_sent']} new viewer comments to boost reach.")

    if forced_niche:
        matching = [s for s in DAILY_SLOTS if s["niche"] == forced_niche]
        slots_to_run = matching[:max_clips] if matching else [DAILY_SLOTS[0]]
    elif max_clips >= len(DAILY_SLOTS):
        slots_to_run = DAILY_SLOTS
    else:
        chosen_slot = dict(DAILY_SLOTS[next_slot_idx])
        # Data-driven growth boost: on Slot 4 (prime time 9 PM), double-down on top performing niche if engagement data exists
        if (
            chosen_slot["slot_id"] == 5
            and g_stats.get("success")
            and (g_stats.get("recent_likes", 0) + g_stats.get("recent_comments", 0)) > 0
            and g_stats.get("top_niche")
        ):
            chosen_slot["niche"] = g_stats["top_niche"]
            chosen_slot["title"] = f"Prime-Time Winner ({g_stats['top_niche']})"
        slots_to_run = [chosen_slot] + [
            DAILY_SLOTS[(next_slot_idx + i) % len(DAILY_SLOTS)] for i in range(1, max_clips)
        ]

    staged_reels = []

    for slot in slots_to_run:
        niche = slot["niche"]
        print(f"\n[Slot {slot['slot_id']} - {slot['time']} IST] Niche: '{slot['title']}' ({niche})")

        # 100% Original Monetization-Safe AI Story & Business Guide Reels
        if niche in ("ai_business_guide", "ai_cartoon_story"):
            topic = "business_guide" if niche == "ai_business_guide" else "cartoon_story"
            studio = StoryReelStudio(config, brand_handle=channel_handle)
            if download_real:
                sr_res = studio.build_story_reel(topic=topic, use_ai_visuals=True)
                out_mp4 = sr_res["mp4_path"]
                seo_meta = sr_res["metadata"]
                rendered = sr_res["success"]
                title = sr_res["script"]["title"]
            else:
                sc = studio.pick_script(topic)
                title = sc["title"]
                out_mp4 = os.path.abspath(os.path.join(clips_dir, f"{niche}_dry.mp4"))
                seo_meta = {
                    "hook": sc["hook"],
                    "caption": f"{sc['caption_q']}\nFollow @{channel_handle} for daily stories!\nComment 'GUIDE' for more!",
                    "caption_length": 95,
                    "hashtags": sc["tags"][:5],
                    "full_post": f"{sc['caption_q']}\nFollow @{channel_handle}!\n\n{' '.join(sc['tags'][:5])}"
                }
                rendered = False

            item = publisher.enqueue_clip(out_mp4, seo_meta, channel_handle, niche)
            pub_result = None
            if publish_now and rendered:
                print(f"  -> Publishing 100% original {niche} Reel live to @{channel_handle}...")
                pub_result = publisher.publish_reel(item["id"])
                print(f"  -> Publish result: {pub_result}")
                if pub_result.get("success") and pub_result.get("media_id"):
                    first_cm = growth.post_brand_cta_comment(pub_result["media_id"], niche)
                    print(f"  -> Brand CTA first comment: {first_cm.get('success')}")

            staged_reels.append({
                "slot": slot["time"],
                "niche": niche,
                "title": title,
                "creator": channel_handle,
                "hook": seo_meta["hook"],
                "caption": seo_meta["caption"],
                "tags": " ".join(seo_meta["hashtags"]),
                "clip_id": item["id"],
                "rendered_mp4": out_mp4 if rendered else None,
                "status": item["status"],
                "publish_result": pub_result
            })
            continue

        trending_clips = ViralTrendDetector.scan_trending_by_niche(niche=niche, exclude_ids=used_ids)
        if not trending_clips:
            trending_clips = ViralTrendDetector.scan_trending_by_niche(niche=niche)

        stamp = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{slot['slot_id']}"
        clip_id = f"{niche}_{stamp}"
        ass_path = os.path.abspath(os.path.join(clips_dir, f"{clip_id}.ass"))
        out_mp4 = os.path.abspath(os.path.join(clips_dir, f"{clip_id}.mp4"))

        trend = trending_clips[0]
        title = trend.get("title", f"Viral {niche} Moment")
        seo_key = _infer_seo_key(niche, title)
        creator = (trend.get("uploader") or channel_handle).replace(" ", "")
        seo_meta = InstagramSEOEngine.generate_viral_seo_package(
            event_type=seo_key,
            streamer_handle=creator,
            topic_keyword=niche
        )

        target_dur = 60.0 if niche == "tmkoc_comedy" else 18.0
        rendered = False
        if download_real:
            # Try candidates (YouTube first, then Dailymotion cloud-safe fallback)
            for cand_idx, cand in enumerate(trending_clips[:7]):
                c_url = cand.get("url")
                if not c_url:
                    continue
                trend = cand
                title = trend.get("title", f"Viral {niche} Moment")
                seo_key = _infer_seo_key(niche, title)
                creator = (trend.get("uploader") or channel_handle).replace(" ", "")
                virality_score = ViralTrendDetector.score_virality(title, trend.get("views", 0))

                print(f"  * Candidate {cand_idx+1}: \"{title}\" (by @{creator}, src={trend.get('source', 'web')}, dur={trend.get('duration')}s, target={int(target_dur)}s)")
                seo_meta = InstagramSEOEngine.generate_viral_seo_package(
                    event_type=seo_key,
                    streamer_handle=creator,
                    topic_keyword=niche
                )
                words = _ascii_words(title)
                words_data = [
                    {"word": w, "start": round(2.2 + i * 0.45, 2), "end": round(2.65 + i * 0.45, 2)}
                    for i, w in enumerate(words)
                ]
                v_proc.generate_ass_subtitles(words_data, seo_meta["hook"], ass_path, clip_duration=target_dur)

                raw_mp4 = os.path.abspath(os.path.join(raw_dir, f"raw_{stamp}_{cand_idx}.mp4"))
                dl_path = ViralTrendDetector.download_trending_clip(
                    c_url, raw_mp4, v_proc.ffmpeg_bin,
                    duration_seconds=trend.get("duration"),
                    clip_target_seconds=target_dur
                )
                if dl_path:
                    rendered = v_proc.render_clip(
                        input_video=dl_path,
                        start_time=0.0,
                        duration=target_dur,
                        ass_path=ass_path,
                        output_path=out_mp4,
                        transformative=True
                    )
                    if rendered:
                        break
        else:
            virality_score = ViralTrendDetector.score_virality(title, trend.get("views", 0))
            print(f"  * Selected Clip: \"{title}\" (by @{creator}, dur={trend.get('duration')}s, target={int(target_dur)}s)")
            words = _ascii_words(title)
            words_data = [
                {"word": w, "start": round(2.2 + i * 0.45, 2), "end": round(2.65 + i * 0.45, 2)}
                for i, w in enumerate(words)
            ]
            v_proc.generate_ass_subtitles(words_data, seo_meta["hook"], ass_path, clip_duration=target_dur)

        if not rendered:
            with open(out_mp4, "w", encoding="utf-8") as f:
                f.write("REEL_VIDEO_BUNDLE")

        item = publisher.enqueue_clip(
            clip_path=out_mp4,
            metadata=seo_meta,
            streamer_handle=creator,
            event_type=seo_key
        )

        pub_result = None
        if publish_now and rendered:
            print(f"  -> Publishing transformative Reel live to @{channel_handle}...")
            pub_result = publisher.publish_reel(item["id"])
            print(f"  -> Publish result: {pub_result}")
            if pub_result.get("success") and pub_result.get("media_id"):
                first_cm = growth.post_brand_cta_comment(pub_result["media_id"], niche)
                print(f"  -> Brand CTA first comment: {first_cm.get('success')}")

        if trend.get("id") and (rendered or not download_real):
            if trend["id"] not in used_ids:
                used_ids.append(trend["id"])
                with open(used_ids_file, "w", encoding="utf-8") as uf:
                    json.dump(used_ids, uf, indent=2)

        staged_reels.append({
            "slot": slot["time"],
            "niche": niche,
            "title": title,
            "creator": creator,
            "hook": seo_meta["hook"],
            "caption": seo_meta["caption"],
            "tags": " ".join(seo_meta["hashtags"]),
            "clip_id": item["id"],
            "rendered_mp4": out_mp4 if rendered else None,
            "status": item["status"],
            "publish_result": pub_result
        })

        print(f"  -> Hook: \"{seo_meta['hook']}\"")
        print(f"  -> Caption:\n{seo_meta['caption']}")
        print(f"  -> Hashtags: {' '.join(seo_meta['hashtags'])}")
        print(f"  -> Real Transformative MP4: {'YES' if rendered else 'NO (fallback placeholder)'}")

    if not forced_niche:
        with open(slot_state_file, "w", encoding="utf-8") as sf:
            json.dump({"next_slot_idx": (next_slot_idx + len(slots_to_run)) % len(DAILY_SLOTS)}, sf, indent=2)

    print("\n" + "="*60)
    print(f"  MIXED CONTENT PIPELINE COMPLETE FOR @{channel_handle}!")
    print("="*60 + "\n")

    if publish_now and not any((r.get("publish_result") or {}).get("success") for r in staged_reels):
        raise RuntimeError("No Reel was published during this --publish run.")
    return staged_reels


def publish_meaningful_image_post(
    channel_handle: str = "desi.pulse09",
    publish_now: bool = False,
    repo_raw_base: str = "https://raw.githubusercontent.com/sharadishi/desi-pulse-auto-reels/main"
):
    """Generates a unique meaningful life-wisdom 1080x1350 image post and optionally publishes it."""
    import subprocess
    import time
    import requests

    with open("config.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    publisher = ReelsPublisher(config)
    growth = GrowthEngine(config)
    img_gen = MeaningfulImagePostGenerator(brand_handle=channel_handle)

    wisdom = img_gen.pick_next_wisdom()
    theme_idx = next((i for i, x in enumerate(LIFE_WISDOM_LIBRARY) if x["id"] == wisdom["id"]), 0)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    rel_path = f"storage/posts/wisdom_{wisdom['id']}_{stamp}.jpg"
    abs_path = os.path.abspath(rel_path)

    img_gen.render_post_image(wisdom, abs_path, theme_idx=theme_idx)
    caption = img_gen.build_caption(wisdom)
    print(f"\n[Image Post] Generated: {rel_path}")
    print(f"  * Category: {wisdom['category']} | Headline: {wisdom['headline']}")

    if not publish_now:
        print("  * Dry run complete (pass --publish to push live to Instagram).")
        return {"success": True, "mode": "dry_run", "image_path": abs_path, "caption": caption}

    # Push image to public GitHub raw CDN so Meta Graph API can ingest image_url
    subprocess.run(["git", "add", "-f", rel_path, img_gen.used_file], check=False)
    subprocess.run(["git", "commit", "-m", f"chore: add wisdom image post {wisdom['id']} [skip ci]"], check=False)
    subprocess.run(["git", "pull", "--rebase", "origin", "main"], check=False)
    subprocess.run(["git", "push", "origin", "main"], check=True)

    public_url = f"{repo_raw_base}/{rel_path}"
    for _ in range(8):
        try:
            if requests.head(public_url, timeout=10).status_code == 200:
                break
        except Exception:
            pass
        time.sleep(2)

    pub_res = publisher.publish_image_post(public_url, caption)
    print(f"  -> Image Publish result: {pub_res}")
    if not pub_res.get("success"):
        raise RuntimeError(f"Image post publish failed: {pub_res}")

    if pub_res.get("media_id"):
        try:
            requests.post(
                f"https://graph.facebook.com/v19.0/{pub_res['media_id']}/comments",
                data={
                    "message": f"Save this as a daily reminder & share with someone who needs it! Follow @{channel_handle}",
                    "access_token": publisher.access_token
                },
                timeout=15
            )
        except Exception:
            pass
    growth.sync_follower_stats()
    return pub_res


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mixed Viral & GTA 6 Reels + Image Post Curator")
    parser.add_argument("--handle", default="desi.pulse09", help="Target Instagram handle")
    parser.add_argument("--no-download", action="store_true", help="Skip downloading real videos (dry staging)")
    parser.add_argument("--publish", action="store_true", help="Immediately publish rendered clips/images to Instagram")
    parser.add_argument("--post-image", action="store_true", help="Generate and publish a meaningful life-wisdom Image post")
    parser.add_argument("--count", type=int, default=1, help="Number of rotating niche Reels to process (1-5)")
    parser.add_argument("--niche", default=None, choices=["dharmik_bhajan", "viral_trending", "ai_business_guide", "ai_cartoon_story", "psychology_facts", "gta_gaming", "livestream_gaming", "hindi_comedy"], help="Run a specific niche")
    args = parser.parse_args()

    if args.post_image:
        publish_meaningful_image_post(channel_handle=args.handle, publish_now=args.publish)
    else:
        generate_daily_reels(
            channel_handle=args.handle,
            download_real=not args.no_download,
            publish_now=args.publish,
            max_clips=max(1, min(5, args.count)),
            forced_niche=args.niche
        )
