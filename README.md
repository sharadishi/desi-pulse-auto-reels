# GTA 6 Automated Instagram Reels Pipeline

Automated pipeline for clipping Grand Theft Auto 6 streams and publishing viral Instagram Reels using Clips Kitty, FFmpeg, and Meta Graph API.

## Architecture

- **`cli.py`**: Central CLI entrypoint.
- **`config.yaml`**: Configuration for AI backend (OpenRouter / Ollama), video processing, layouts, and review queue.
- **`core/reels_editor.py`**: Viral short-form editor generating 4–7 word hooks, 3-line captions (< 200 chars), and 5 targeted hashtags.
- **`core/event_detector.py`**: GTA 6 highlight detector supporting 7 event categories (`chase`, `crash`, `stunt`, `heist`, `combat`, `NPC chaos`, `streamer reaction`) with duration locked to 20–55s.
- **`core/video_processor.py`**: 9:16 vertical video layout (facecam top 35% + gameplay bottom 65%) with word-synced burned-in ASS captions avoiding Instagram UI overlays (`MarginV=420`).
- **`core/publisher.py`**: Review-first staging queue requiring verification on the first 5 clips before switching to hands-off auto-posting.

## Quickstart Commands

```bash
# Generate viral Reel metadata from transcript
python cli.py generate-metadata --transcript "We just jumped the canal!" --event "stunt" --streamer "ViceCityClips"

# Process video clip into vertical 9:16 Reel
python cli.py process --input vod.mp4 --streamer "StreamerHandle" --event "chase"

# View pending clips in review-first queue
python cli.py queue-list

# Approve a single clip
python cli.py queue-approve --clip-id <CLIP_ID>

# Approve all pending clips and trigger hands-off mode
python cli.py queue-approve-all

# Publish an approved clip
python cli.py publish --clip-id <CLIP_ID>

# Publish all approved clips in batch
python cli.py publish-all-approved
```
