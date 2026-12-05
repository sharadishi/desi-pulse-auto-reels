"""
core/publisher.py
Instagram Reels Auto-Publisher and Review-First Queue Manager.
Features:
1. Review-first queue: holds first N (e.g. 5) clips in a review queue so creator can verify framing & captions.
2. Hands-off transition: automatically switches to scheduled posting once review quota is approved.
3. Instagram Graph API (Reels container upload + publishing) with Sandbox/Mock fallback for local staging.
"""

import os
import json
import time
import requests
from datetime import datetime
from typing import Dict, Any, List, Optional

class ReelsPublisher:
    def __init__(self, config: Dict[str, Any]):
        self.pub_config = config.get("publishing", {})
        self.review_first_count = self.pub_config.get("review_first_count", 5)
        self.schedule = self.pub_config.get("posting_schedule", ["12:00", "17:00", "21:00"])
        self.directories = self.pub_config.get("directories", {})
        
        self.review_queue_dir = self.directories.get("review_queue", "storage/review_queue")
        self.published_dir = self.directories.get("published", "storage/published")
        os.makedirs(self.review_queue_dir, exist_ok=True)
        os.makedirs(self.published_dir, exist_ok=True)

        self.state_file = os.path.join(self.review_queue_dir, "queue_state.json")
        self.state = self._load_state()

        ig_cfg = self.pub_config.get("instagram_api", {})
        self.access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN") or ig_cfg.get("access_token", "")
        self.account_id = os.getenv("INSTAGRAM_ACCOUNT_ID") or ig_cfg.get("instagram_account_id", "") or ig_cfg.get("account_id", "")

    def _load_state(self) -> Dict[str, Any]:
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "total_reviewed": 0,
            "hands_off_mode": False,
            "queue": []
        }

    def _save_state(self):
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    def enqueue_clip(
        self,
        clip_path: str,
        metadata: Dict[str, Any],
        streamer_handle: str,
        event_type: str
    ) -> Dict[str, Any]:
        """
        Submits a rendered clip to the pipeline.
        If hands_off_mode is active, schedules directly; otherwise holds for manual review.
        """
        clip_id = f"clip_{int(time.time())}_{len(self.state['queue']) + 1}"
        item = {
            "id": clip_id,
            "clip_path": clip_path,
            "metadata": metadata,
            "streamer_handle": streamer_handle,
            "event_type": event_type,
            "created_at": datetime.now().isoformat(),
            "status": "READY_FOR_SCHEDULE" if self.state["hands_off_mode"] else "PENDING_REVIEW"
        }
        self.state["queue"].append(item)
        self._save_state()

        if item["status"] == "PENDING_REVIEW":
            print(f"[Publisher] Clip {clip_id} held in REVIEW QUEUE ({self.state['total_reviewed']}/{self.review_first_count} reviewed).")
        else:
            print(f"[Publisher] Hands-off mode active. Clip {clip_id} queued directly for scheduled release.")
        return item

    def get_pending_review_clips(self) -> List[Dict[str, Any]]:
        return [c for c in self.state["queue"] if c["status"] == "PENDING_REVIEW"]

    def get_approved_clips(self) -> List[Dict[str, Any]]:
        return [c for c in self.state["queue"] if c["status"] == "APPROVED"]

    def approve_all(self) -> int:
        """Approves all currently pending clips."""
        count = 0
        for c in self.state["queue"]:
            if c["status"] == "PENDING_REVIEW":
                c["status"] = "APPROVED"
                self.state["total_reviewed"] += 1
                count += 1
        if self.state["total_reviewed"] >= self.review_first_count:
            self.state["hands_off_mode"] = True
            print(f"[Publisher] REVIEW PHASE COMPLETE ({self.state['total_reviewed']} clips approved). Hands-off mode enabled!")
        self._save_state()
        return count

    def approve_clip(self, clip_id: str) -> bool:
        """
        Approves a clip in the review queue. Increments total_reviewed count.
        Activates hands_off_mode once review_first_count is reached.
        """
        for c in self.state["queue"]:
            if c["id"] == clip_id:
                c["status"] = "APPROVED"
                self.state["total_reviewed"] += 1
                if self.state["total_reviewed"] >= self.review_first_count:
                    self.state["hands_off_mode"] = True
                    print(f"[Publisher] REVIEW PHASE COMPLETE ({self.state['total_reviewed']} clips approved). Switching to HANDS-OFF AUTO-POSTING!")
                self._save_state()
                return True
        return False

    def publish_reel(self, clip_id: str, public_video_url: Optional[str] = None) -> Dict[str, Any]:
        """
        Publishes the clip to Instagram Reels via Meta Graph API.
        Supports:
        1. Public HTTPS video_url (pull upload)
        2. Local MP4 file via Meta Resumable Upload (rupload.facebook.com)
        Falls back to Staging Mode only if token/ID is missing or video is a mock placeholder.
        """
        clip_entry = None
        for c in self.state["queue"]:
            if c["id"] == clip_id:
                clip_entry = c
                break

        if not clip_entry:
            return {"success": False, "error": f"Clip {clip_id} not found"}

        caption = clip_entry["metadata"].get("full_post", clip_entry["metadata"].get("caption", ""))
        local_path = clip_entry.get("clip_path", "")
        has_real_local_mp4 = os.path.exists(local_path) and os.path.getsize(local_path) > 10000

        # Check credentials and media availability
        if not self.access_token or not self.account_id or (not public_video_url and not has_real_local_mp4):
            # Sandbox / Staging Mode
            print(f"[Publisher] [STAGING MODE] Simulating Instagram Reels publishing for {clip_id}:")
            print(f"  > Video Path: {local_path}")
            print(f"  > Caption ({len(caption)} chars):\n{caption}\n")
            clip_entry["status"] = "PUBLISHED_SIMULATED"
            clip_entry["published_at"] = datetime.now().isoformat()
            self._save_state()
            return {
                "success": True,
                "mode": "staging",
                "message": "Reel staged successfully. Provide a real MP4 file or public video URL with valid Meta token for live API publishing."
            }

        # Live Instagram Graph API Flow
        try:
            container_url = f"https://graph.facebook.com/v19.0/{self.account_id}/media"

            if public_video_url:
                container_payload = {
                    "media_type": "REELS",
                    "video_url": public_video_url,
                    "caption": caption,
                    "share_to_feed": "true",
                    "access_token": self.access_token
                }
                c_res = requests.post(container_url, data=container_payload, timeout=30)
                c_data = c_res.json()
                creation_id = c_data.get("id")
                if not creation_id:
                    return {"success": False, "error": f"Container creation failed: {c_data}"}
            else:
                # Step 1 & 2: Initialize Resumable Upload Session & stream local MP4 (with 1 retry on transient Meta errors)
                file_size = os.path.getsize(local_path)
                creation_id = None
                up_data = {}
                for attempt in range(2):
                    init_payload = {
                        "media_type": "REELS",
                        "upload_type": "resumable",
                        "caption": caption,
                        "share_to_feed": "true",
                        "access_token": self.access_token
                    }
                    c_res = requests.post(container_url, data=init_payload, timeout=30)
                    c_data = c_res.json()
                    creation_id = c_data.get("id")
                    upload_uri = c_data.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v19.0/{creation_id}"
                    if not creation_id:
                        return {"success": False, "error": f"Resumable container init failed: {c_data}"}

                    print(f"[Publisher] Uploading {file_size / (1024*1024):.2f} MB to Meta rupload ({creation_id}) [try {attempt+1}]...")
                    upload_headers = {
                        "Authorization": f"OAuth {self.access_token}",
                        "offset": "0",
                        "file_size": str(file_size),
                        "Content-Type": "video/mp4"
                    }
                    with open(local_path, "rb") as vf:
                        up_res = requests.post(upload_uri, headers=upload_headers, data=vf, timeout=300)
                    up_data = up_res.json()
                    if up_data.get("success", False):
                        break
                    time.sleep(3)

                if not up_data.get("success", False):
                    return {"success": False, "error": f"Binary upload failed: {up_data}"}

            # Step 3: Poll status until FINISHED
            status_url = f"https://graph.facebook.com/v19.0/{creation_id}"
            status_code = "IN_PROGRESS"
            last_status = {}
            for _ in range(36):  # up to ~3 minutes for HD Reels transcoding
                time.sleep(5)
                last_status = requests.get(
                    status_url,
                    params={"fields": "status_code,status", "access_token": self.access_token},
                    timeout=15
                ).json()
                status_code = last_status.get("status_code", "")
                if status_code == "FINISHED":
                    break
                elif status_code == "ERROR":
                    return {"success": False, "error": f"Media processing failed: {last_status}"}

            if status_code != "FINISHED":
                return {"success": False, "error": f"Media processing timed out: {last_status}"}

            # Step 4: Publish Container
            pub_url = f"https://graph.facebook.com/v19.0/{self.account_id}/media_publish"
            pub_payload = {
                "creation_id": creation_id,
                "access_token": self.access_token
            }
            p_res = requests.post(pub_url, data=pub_payload, timeout=30)
            p_data = p_res.json()
            if "id" not in p_data:
                return {"success": False, "error": f"Media publish failed: {p_data}"}

            clip_entry["status"] = "PUBLISHED"
            clip_entry["instagram_media_id"] = p_data.get("id")
            clip_entry["published_at"] = datetime.now().isoformat()
            self._save_state()
            return {"success": True, "mode": "live", "media_id": p_data.get("id"), "creation_id": creation_id}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def publish_image_post(self, public_image_url: str, caption: str) -> Dict[str, Any]:
        """
        Publishes a single JPEG/PNG Image post to Instagram Feed via Meta Graph API.
        Requires a public HTTPS image_url fetchable by Meta servers.
        """
        if not self.access_token or not self.account_id or not public_image_url:
            return {"success": False, "error": "Missing access_token, account_id, or public_image_url"}

        try:
            container_url = f"https://graph.facebook.com/v19.0/{self.account_id}/media"
            c_res = requests.post(
                container_url,
                data={
                    "image_url": public_image_url,
                    "caption": caption,
                    "access_token": self.access_token
                },
                timeout=30
            ).json()

            creation_id = c_data_id = c_res.get("id")
            if not creation_id:
                return {"success": False, "error": f"Image container failed: {c_res}"}

            # Brief poll for image container readiness
            status_code = "FINISHED"
            for _ in range(10):
                s_res = requests.get(
                    f"https://graph.facebook.com/v19.0/{creation_id}",
                    params={"fields": "status_code", "access_token": self.access_token},
                    timeout=15
                ).json()
                status_code = s_res.get("status_code", "FINISHED")
                if status_code == "FINISHED":
                    break
                if status_code == "ERROR":
                    return {"success": False, "error": f"Image processing error: {s_res}"}
                time.sleep(2)

            p_res = requests.post(
                f"https://graph.facebook.com/v19.0/{self.account_id}/media_publish",
                data={"creation_id": creation_id, "access_token": self.access_token},
                timeout=30
            ).json()

            if "id" not in p_res:
                return {"success": False, "error": f"Image publish failed: {p_res}"}

            return {"success": True, "mode": "live", "media_id": p_res["id"], "creation_id": creation_id}
        except Exception as e:
            return {"success": False, "error": str(e)}
