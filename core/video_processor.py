"""
core/video_processor.py
Handles video composition, 9:16 vertical cropping (Gaming / Reaction layout),
word-synced burned-in ASS captions, safe zone positioning, and FFmpeg pipeline generation.
"""

import os
import re
import subprocess
import shutil
from typing import List, Dict, Any, Optional, Tuple

class VideoProcessor:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("video_processing", {})
        self.min_dur = self.config.get("min_duration_seconds", 20)
        self.max_dur = self.config.get("max_duration_seconds", 55)
        self.target_res = self.config.get("target_resolution", [1080, 1920])
        self.layout = self.config.get("layout", "transformative_reel")
        self.hook_duration = self.config.get("hook_duration_seconds", 2.0)
        self.caption_config = self.config.get("captions", {})
        self.ffmpeg_bin = self._resolve_ffmpeg()

    @staticmethod
    def _resolve_ffmpeg() -> str:
        system_ffmpeg = shutil.which("ffmpeg")
        if system_ffmpeg:
            return system_ffmpeg
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            return "ffmpeg"

    def probe_video(self, input_video: str) -> Tuple[float, bool]:
        """Returns (duration_seconds, has_audio) by parsing ffmpeg -i output."""
        try:
            res = subprocess.run(
                [self.ffmpeg_bin, "-i", input_video],
                capture_output=True, text=True, timeout=15
            )
            stderr = res.stderr or ""
            dur = 30.0
            m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", stderr)
            if m:
                dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            has_audio = "Audio:" in stderr
            return dur, has_audio
        except Exception:
            return 30.0, True

    def generate_ass_subtitles(
        self,
        words_data: List[Dict[str, Any]],
        hook_text: str,
        output_ass_path: str,
        page_handle: str = "desi.pulse09",
        clip_duration: float = 35.0
    ) -> str:
        """
        Creates an Advanced SubStation Alpha (.ass) file with:
        1. On-Screen Hook text banner during 0:00 - 0:02 (Top/Center).
        2. Subtle persistent @page_handle watermark to convert shares into followers.
        3. Word-synced bold subtitles positioned at safe zone (avoiding IG UI).
        4. Final 4-second Follow CTA banner to drive viewer-to-follower conversion.
        """
        width, height = self.target_res[0], self.target_res[1]
        margin_v = self.caption_config.get("margin_v", 420) # 420px from bottom (safe for IG Reels)
        handle_clean = page_handle.replace("@", "").upper()

        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookBanner,Impact,58,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,6,3,8,40,40,240,1
Style: Watermark,Arial,28,&H80FFFFFF,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,1,0,1,2,0,9,40,40,120,1
Style: FollowCTA,Impact,46,&H0000FFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,1,0,1,5,2,2,40,40,{margin_v + 120},1
Style: ReelSubtitle,Impact,48,&H00FFFFFF,&H0000FFFF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,5,0,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        events = []

        # 1. First 3.5 seconds Hook event
        hook_end_s = max(3.0, min(4.0, self.hook_duration + 1.5))
        hook_end = self._format_timestamp(hook_end_s)
        events.append(f"Dialogue: 1,0:00:00.00,{hook_end},HookBanner,,0,0,0,,{{\\an8\\fad(100,250)}}[ {hook_text.upper()} ]")

        # 2. Persistent subtle @handle watermark + mid-video retention prompt + final 4s Follow CTA
        dur = max(8.0, clip_duration)
        full_end_ass = self._format_timestamp(dur)
        cta_start_ass = self._format_timestamp(max(4.0, dur - 4.0))
        events.append(f"Dialogue: 2,0:00:00.00,{full_end_ass},Watermark,,0,0,0,,@{handle_clean}")
        if dur >= 12.0:
            mid_start = self._format_timestamp(round(dur * 0.42, 2))
            mid_end = self._format_timestamp(round(dur * 0.65, 2))
            events.append(f"Dialogue: 2,{mid_start},{mid_end},FollowCTA,,0,0,0,,{{\\fad(150,150)}}WAIT FOR THE ENDING...")
        events.append(f"Dialogue: 2,{cta_start_ass},{full_end_ass},FollowCTA,,0,0,0,,{{\\fad(200,200)}}FOLLOW @{handle_clean} FOR DAILY DROPS!")

        # 2. Word-synced subtitles
        # Group words into chunks of 3-4 words for high readability
        chunk_size = self.caption_config.get("max_words_per_line", 4)
        for i in range(0, len(words_data), chunk_size):
            chunk = words_data[i:i + chunk_size]
            if not chunk:
                continue
            start_s = chunk[0].get("start", 0.0)
            end_s = chunk[-1].get("end", start_s + 1.5)

            start_ass = self._format_timestamp(start_s)
            end_ass = self._format_timestamp(end_s)

            # Build karaoke style or highlighted text
            line_parts = []
            for w in chunk:
                w_text = w.get("word", "").strip().upper()
                line_parts.append(f"{{\\c&H00FFFF&}}{w_text}{{\\c&HFFFFFF&}}")
            line_text = " ".join(line_parts)

            events.append(f"Dialogue: 0,{start_ass},{end_ass},ReelSubtitle,,0,0,0,,{line_text}")

        ass_content = header + "\n".join(events) + "\n"
        with open(output_ass_path, "w", encoding="utf-8") as f:
            f.write(ass_content)

        return output_ass_path

    def build_ffmpeg_command(
        self,
        input_video: str,
        start_time: float,
        duration: float,
        ass_path: Optional[str],
        output_path: str,
        transformative: bool = True,
        has_audio: bool = True
    ) -> List[str]:
        """
        Builds the FFmpeg command for Instagram-ready vertical 9:16 layout.
        Applies transformative edits (blurred ambient backdrop, color grade,
        1.04x micro-tempo shift, burned-in hook & safe-zone captions, audio loudnorm)
        so clips are transformative and distinct from raw re-uploads.
        """
        duration = max(10.0, min(self.max_dur, duration))

        escaped_ass = ""
        if ass_path:
            escaped_ass = ass_path.replace("\\", "/").replace(":", "\\:")

        if self.layout == "transformative_reel" or transformative:
            tempo_prefix = "setpts=PTS/1.04," if transformative else ""
            color_filter = ",eq=contrast=1.08:saturation=1.15:brightness=0.01,unsharp=5:5:0.7:5:5:0.0" if transformative else ""
            # Use force_original_aspect_ratio=decrease so 16:9 widescreen lyrics/faces are NEVER cropped off on left/right!
            filter_complex = (
                f"[0:v]{tempo_prefix}fps=30,split=2[vbg][vfg];"
                "[vbg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:6,setsar=1[bg];"
                f"[vfg]scale=1080:1920:force_original_aspect_ratio=decrease,pad=ceil(iw/2)*2:ceil(ih/2)*2{color_filter},setsar=1[fg];"
                "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[stacked]"
            )
            if escaped_ass:
                filter_complex += f";[stacked]ass='{escaped_ass}',setsar=1[outv]"
                v_map = "[outv]"
            else:
                v_map = "[stacked]"
        elif self.layout == "gaming_split":
            filter_complex = (
                "[0:v]crop=iw*0.35:ih*0.35:0:0,scale=1080:672[cam];"
                "[0:v]crop=ih*(9/16):ih:(iw-ih*(9/16))/2:0,scale=1080:1248[game];"
                "[cam][game]vstack=inputs=2[stacked]"
            )
            if escaped_ass:
                filter_complex += f";[stacked]ass='{escaped_ass}'[outv]"
                v_map = "[outv]"
            else:
                v_map = "[stacked]"
        else:
            filter_complex = "[0:v]crop=ih*(9/16):ih:(iw-ih*(9/16))/2:0,scale=1080:1920[cropped]"
            if escaped_ass:
                filter_complex += f";[cropped]ass='{escaped_ass}'[outv]"
                v_map = "[outv]"
            else:
                v_map = "[cropped]"

        cmd = [
            self.ffmpeg_bin,
            "-y",
            "-ss", str(start_time),
            "-i", input_video,
            "-t", str(duration),
            "-filter_complex", filter_complex,
            "-map", v_map,
        ]
        if has_audio:
            cmd.extend(["-map", "0:a?"])
            if transformative:
                cmd.extend(["-af", "atempo=1.04,aresample=async=1:first_pts=0"])
            cmd.extend(["-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"])

        cmd.extend([
            "-c:v", "libx264",
            "-profile:v", "high",
            "-level", "4.0",
            "-preset", "veryfast",
            "-crf", "23",
            "-r", "30",
            "-g", "60",
            "-keyint_min", "60",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-movflags", "+faststart",
            output_path
        ])
        return cmd

    def render_clip(
        self,
        input_video: str,
        start_time: float,
        duration: float,
        ass_path: Optional[str],
        output_path: str,
        transformative: bool = True
    ) -> bool:
        actual_dur, has_audio = self.probe_video(input_video)
        effective_dur = min(duration, max(10.0, actual_dur - start_time))
        cmd = self.build_ffmpeg_command(
            input_video, start_time, effective_dur, ass_path, output_path,
            transformative=transformative, has_audio=has_audio
        )
        print(f"[VideoProcessor] Executing FFmpeg transformative render ({effective_dur:.1f}s)...")
        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return os.path.exists(output_path) and os.path.getsize(output_path) > 10000
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            err_detail = getattr(e, "stderr", "") or str(e)
            print(f"[VideoProcessor] Render error: {err_detail[-400:]}")
            return False

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centi = int(round((seconds - int(seconds)) * 100))
        return f"{hours}:{minutes:02d}:{secs:02d}.{centi:02d}"
