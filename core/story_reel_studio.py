"""
core/story_reel_studio.py
AI Story & Business Guide Reel Studio:
- Provides DeepSeek/ChatGPT research prompts + Weavy AI 9:16 scene prompts + Speechma script exports.
- Combines user-supplied Weavy AI MP4 clips + Speechma MP3 voiceover into a finished 1080x1920 Reel.
- Also supports 100% automated fallback using gTTS free voiceover + Pillow/FFmpeg animated scene slides.
"""

import os
import json
import time
import textwrap
import subprocess
import urllib.parse
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

from core.video_processor import VideoProcessor

STORY_SCRIPTS: Dict[str, List[Dict[str, Any]]] = {
    "cartoon_story": [
        {
            "id": "cs_01",
            "title": "The Empty Jar & Focus Rule",
            "hook": "Why Smart People Waste 5 Years",
            "caption_q": "Kaunsa pathar aapki life mein sabse pehle aana chahiye?",
            "tags": ["#AnimationStory", "#LifeLessons", "#MindsetHindi", "#MotivationalReels", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "Ek professor ne khali glass jar mein pehle bade pathar daale, phir chhote kankad aur aakhir mein ret bhar di.",
                    "subtitle": "Professor ne jar mein pehle bade pathar daale",
                    "weavy_prompt": "3D Pixar animation style, wise kind professor in warm sunlit classroom placing smooth glowing stones inside a clear glass jar, 9:16 vertical, cinematic depth of field, vibrant colors",
                    "headline": "THE JAR EXPERIMENT"
                },
                {
                    "text": "Agar woh pehle ret bhar dete, toh bade pathar kabhi andar nahi aa paate. Zindagi bhi bilkul aisi hi hai.",
                    "subtitle": "Pehle ret bharoge toh bade goals nahi aayenge",
                    "weavy_prompt": "3D Pixar animation style, split comparison glowing jar overflowing with sand while big golden crystal rocks sit outside, dramatic neon rim light, 9:16 vertical",
                    "headline": "PRIORITY MATTERS"
                },
                {
                    "text": "Bade pathar matlab aapki health, family aur main skill. Chhote kankad matlab mobile aur timepass. Pehle bada pathar rakho!",
                    "subtitle": "Health, skill aur family sabse pehle rakho!",
                    "weavy_prompt": "3D animated character smiling confidently organizing glowing icons of health, skills, and wealth into a clean crystal jar, emerald neon glow, 9:16 vertical",
                    "headline": "CHOOSE WISELY"
                }
            ]
        },
        {
            "id": "cs_02",
            "title": "Two Woodcutters Secret",
            "hook": "Hard Work Alone Fails Without This",
            "caption_q": "Kya aap bhi bina tool sharp kiye sirf mehnat kar rahe ho?",
            "tags": ["#AnimatedStory", "#SuccessMindset", "#HindiStory", "#SmartWork", "#ViralReels"],
            "scenes": [
                {
                    "text": "Do lakadhare roz jungle jaate the. Pehla bina ruke 10 ghante kaam karta, par doosra har ghante 10 minute break leta.",
                    "subtitle": "Doosra lakadhara har ghante 10 minute rukta tha",
                    "weavy_prompt": "3D Disney Pixar style animation, two cartoon woodcutters in a lush green magical forest, one sweating nonstop, one resting calmly on a log, 9:16 vertical",
                    "headline": "THE TWO WORKERS"
                },
                {
                    "text": "Mahine ke end mein doosre ne zyada ped kaate. Pehle ne pucha aisa kaise hua, jab tum break lete the?",
                    "subtitle": "Break lene wale ne zyada kaam kaise kiya?",
                    "weavy_prompt": "3D animation cartoon style, surprised woodcutter looking at a huge stack of neatly cut timber next to his smiling friend, golden sunlight rays, 9:16 vertical",
                    "headline": "THE SHOCKING RESULT"
                },
                {
                    "text": "Usne kaha: main har break mein apni kulhadi tez karta tha. Roz 30 minute apni skill sharp karo, success double hogi!",
                    "subtitle": "Roz 30 minute apni skill sharp karna seekho!",
                    "weavy_prompt": "3D Pixar animation close-up, glowing neon sparks flying while sharpening a gleaming axe on a whetstone, motivational aura, 9:16 vertical",
                    "headline": "SHARPEN YOUR SKILL"
                }
            ]
        },
        {
            "id": "cs_03",
            "title": "The Elephant & Tiny Rope",
            "hook": "One Fake Belief Stops Your Success",
            "caption_q": "Kaunsi ek purani soch aapko aage badhne se rok rahi hai?",
            "tags": ["#AnimationStory", "#MindsetShift", "#SuccessHindi", "#SelfGrowth", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "Ek vishal haathi sirf ek patli rassi se bandha tha. Woh chahe toh 1 second mein rassi tod sakta tha, par usne koshish bhi nahi ki.",
                    "subtitle": "Vishal haathi patli rassi kyun nahi todta?",
                    "weavy_prompt": "3D Pixar animation style, gentle giant baby elephant tied with a thin rope next to a small wooden stake, warm cinematic sunset light, 9:16 vertical",
                    "headline": "THE INVISIBLE LIMIT"
                },
                {
                    "text": "Jab woh chhota tha, tab yeh rassi usse majboot thi. Bade hone par bhi uske dimag ne maan liya ki yeh kabhi nahi tootegi.",
                    "subtitle": "Bachpan ki haar dimag mein baith gayi thi",
                    "weavy_prompt": "3D animated storytelling scene, glowing golden silhouette of a strong grown elephant breaking glowing chains of light, dramatic rim lighting, 9:16 vertical",
                    "headline": "MINDSET TRAP"
                },
                {
                    "text": "Aapki purani failures aaj ki limit nahi hain. Ek baar aur poori taqat se try karo, rassi zaroor tootegi!",
                    "subtitle": "Purani haar bhool kar aaj phir try karo!",
                    "weavy_prompt": "3D Pixar style inspiring scene, elephant running freely across a glowing emerald valley under bright sunrise, vibrant colors, 9:16 vertical",
                    "headline": "BREAK THE LIMIT"
                }
            ]
        },
        {
            "id": "cs_04",
            "title": "Coffee Bean vs Egg vs Carrot",
            "hook": "How Pressure Reveals Who You Are",
            "caption_q": "Mushkil waqt mein aap kya bante ho — Carrot, Egg ya Coffee?",
            "tags": ["#LifeLesson", "#AnimatedStory", "#MentalStrength", "#MindsetMatters", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "Ek chef ne ubalte paani mein gajar, anda aur coffee beans daale. Teeno par same mushkil aur garmi aayi.",
                    "subtitle": "Ubalte paani mein gajar, anda aur coffee daali",
                    "weavy_prompt": "3D Pixar style cozy animated kitchen, cheerful chef dropping glowing carrot, egg, and coffee beans into steaming copper pots, warm lighting, 9:16 vertical",
                    "headline": "SAME PRESSURE"
                },
                {
                    "text": "Gajar naram pad gayi, anda andar se sakht ho gaya, par coffee ne poore paani ka rang aur swad hi badal diya.",
                    "subtitle": "Coffee ne ubalte paani ko hi badal diya!",
                    "weavy_prompt": "3D stylized macro animation, rich golden aromatic coffee swirling magically inside glowing glass cup with emerald steam trails, 9:16 vertical",
                    "headline": "CHANGE THE SITUATION"
                },
                {
                    "text": "Jab life mein pressure aaye, toh tooto mat — coffee bano aur apne aas-paas ka mahaul badal do. Follow karo daily stories ke liye!",
                    "subtitle": "Mushkil haalat ko apni taqat banao!",
                    "weavy_prompt": "3D animated glowing cup of coffee on modern desk with neon green sunrise light through window, inspiring aesthetic, 9:16 vertical",
                    "headline": "BE THE COFFEE BEAN"
                }
            ]
        }
    ],
    "business_guide": [
        {
            "id": "bg_01",
            "title": "Zero Investment Digital Service Business",
            "hook": "Start Business With Zero Rupees",
            "caption_q": "In 3 skills mein se aap kaunsi shuru karna chahoge?",
            "tags": ["#BusinessGuide", "#SideIncome", "#OnlineBusinessIndia", "#EntrepreneurMindset", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "Bina paisa lagaye business shuru karna hai? Product bechna chhodo aur high-demand skill service shuru karo.",
                    "subtitle": "Product nahi, high-demand skill service becho",
                    "weavy_prompt": "Sleek 3D isometric motion graphics, modern laptop glowing emerald green in dark minimalist studio, floating digital service icons, 9:16 vertical",
                    "headline": "RULE 1: SELL A SKILL"
                },
                {
                    "text": "Short-form video editing, WhatsApp automation ya local business Instagram setup — aaj har dukaan aur creator ko iski zaroorat hai.",
                    "subtitle": "Video editing, AI automation & IG setup ki demand",
                    "weavy_prompt": "Cinematic 3D business animation, clean neon green dashboard showing growing client leads and mobile reels analytics, dark obsidian background, 9:16 vertical",
                    "headline": "RULE 2: PICK 1 NICHE"
                },
                {
                    "text": "Pehle 3 clients ko free sample do, testimonials lo, aur phir 5000 se 15000 per month charge karo. Save this guide!",
                    "subtitle": "3 free samples do, phir monthly retainer charge karo!",
                    "weavy_prompt": "3D stylized entrepreneur shaking hands with glowing neon green upward growth chart and rupee currency symbol in background, sleek dark studio, 9:16 vertical",
                    "headline": "RULE 3: FIRST 3 CLIENTS"
                }
            ]
        },
        {
            "id": "bg_02",
            "title": "3 Rules Before Starting Any Business",
            "hook": "Why 90 Percent Startups Fail Early",
            "caption_q": "Kya aapne kabhi bina test kiye paise lagaye hain?",
            "tags": ["#StartupIndia", "#BusinessTips", "#FinancialFreedom", "#HustleHindi", "#BusinessReels"],
            "scenes": [
                {
                    "text": "90 percent naye businesses pehle saal mein band ho jaate hain kyunki log bina market test kiye saara paisa laga dete hain.",
                    "subtitle": "Bina market test kiye paisa mat lagao",
                    "weavy_prompt": "3D sleek animated warning graph crashing vs steady ascending neon green growth line in minimalist dark room, cinematic lighting, 9:16 vertical",
                    "headline": "STOP BURNING CASH"
                },
                {
                    "text": "Rule 1: Pehle 10 customers dhundho. Rule 2: Cash flow positive rakho, office ya dikhawe par kharch mat karo.",
                    "subtitle": "Pehle 10 paying customers validate karo",
                    "weavy_prompt": "3D animation of small modern storefront lighting up with glowing green customer avatars walking in, clean dark aesthetic, 9:16 vertical",
                    "headline": "VALIDATE WITH 10 BUYERS"
                },
                {
                    "text": "Rule 3: Social media par daily content daalo taaki aapko ads par paisa na jalana pade. Follow karo daily business guides ke liye!",
                    "subtitle": "Organic Reels = Free marketing machine!",
                    "weavy_prompt": "3D glowing smartphone magnet pulling organic followers and revenue icons with emerald neon light trails, sleek dark background, 9:16 vertical",
                    "headline": "BUILD ORGANIC TRAFFIC"
                }
            ]
        },
        {
            "id": "bg_03",
            "title": "3 High-Income AI Skills For 2026",
            "hook": "3 Free Skills Paying Monthly Income",
            "caption_q": "Comment 'GUIDE' agar aapko in 3 skills ka free roadmap chahiye!",
            "tags": ["#SideIncome", "#AISkills", "#MakeMoneyOnlineIndia", "#BusinessIdeas", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "2026 mein sirf degree kaafi nahi hai. Yeh 3 AI skills ghar baithe aapko side income aur freelancing clients dila sakti hain.",
                    "subtitle": "Yeh 3 AI skills ghar baithe clients dilati hain",
                    "weavy_prompt": "Sleek 3D isometric dark workspace, glowing neon green laptop displaying 3 floating holographic skill badges, futuristic clean lighting, 9:16 vertical",
                    "headline": "3 HIGH-DEMAND SKILLS"
                },
                {
                    "text": "Number 1: Faceless Reels Automation. Number 2: Instagram ManyChat DM Funnel setup. Number 3: AI Product Ad Graphics.",
                    "subtitle": "Reels Automation, ManyChat Setup & AI Ads",
                    "weavy_prompt": "3D minimalist studio animation, smartphone screen showing automated viral reels workflow and rising green analytics graph, dark obsidian theme, 9:16 vertical",
                    "headline": "LEARN & OFFER SERVICE"
                },
                {
                    "text": "Har local coach, gym aur store ko aaj yeh chahiye. Ek skill seekho aur mahine ke 20000 se zyada kamao!",
                    "subtitle": "Ek skill master karo aur monthly income shuru karo!",
                    "weavy_prompt": "3D stylized glowing emerald upward arrow rising from laptop with rupee coin symbols, clean dark modern background, 9:16 vertical",
                    "headline": "START EARNING NOW"
                }
            ]
        },
        {
            "id": "bg_04",
            "title": "Personal Brand Equals Lifetime Income",
            "hook": "Why One Page Pays Forever",
            "caption_q": "Aap apna Instagram brand kis topic par banana chahte ho?",
            "tags": ["#PersonalBranding", "#CreatorEconomy", "#InstagramGrowth", "#DigitalIncome", "#DesiPulse09"],
            "scenes": [
                {
                    "text": "Ek job chhut sakti hai, ek client ja sakta hai — par aapka apna Instagram personal brand aapko zindagi bhar income deta hai.",
                    "subtitle": "Job nahi, apna personal brand asset banao",
                    "weavy_prompt": "3D futuristic dark glass studio, glowing neon green creator emblem radiating digital light network across city skyline, 9:16 vertical",
                    "headline": "BUILD YOUR ASSET"
                },
                {
                    "text": "Jab aapke paas 10000 loyal followers hote hain, toh aap affiliate links, digital guides aur brand promos se roz kama sakte ho.",
                    "subtitle": "Affiliate, Digital Guides & Brand Sponsorships",
                    "weavy_prompt": "3D sleek dark UI dashboard with 3 glowing green income streams: affiliate, digital products, and brand deals, cinematic lighting, 9:16 vertical",
                    "headline": "3 INCOME STREAMS"
                },
                {
                    "text": "Roz ek value post daalo, apna niche clear rakho aur patience ke saath 90 din tik jao. Follow @desi.pulse09!",
                    "subtitle": "90 din consistency = Lifetime digital brand!",
                    "weavy_prompt": "3D animated glowing emerald calendar ticking 90 days into a bright neon trophy on dark desk, sharp minimalist style, 9:16 vertical",
                    "headline": "THE 90-DAY RULE"
                }
            ]
        }
    ]
}


class StoryReelStudio:
    def __init__(self, config: Dict[str, Any], brand_handle: str = "desi.pulse09"):
        self.config = config
        self.brand_handle = brand_handle.replace("@", "")
        self.v_proc = VideoProcessor(config)
        self.used_file = os.path.join("storage", "used_story_ids.json")
        self.inputs_dir = os.path.join("storage", "story_inputs")
        os.makedirs(self.inputs_dir, exist_ok=True)

    def pick_script(self, topic: str = "business_guide") -> Dict[str, Any]:
        pool = STORY_SCRIPTS.get(topic, STORY_SCRIPTS["business_guide"])
        used = []
        if os.path.exists(self.used_file):
            try:
                with open(self.used_file, "r", encoding="utf-8") as f:
                    used = json.load(f)
            except Exception:
                used = []
        available = [s for s in pool if s["id"] not in used]
        topic_prefix = "bg_" if "business" in topic else "cs_"
        if not available:
            used = [u for u in used if not u.startswith(topic_prefix)]
            available = pool
        chosen = available[0]
        used.append(chosen["id"])
        os.makedirs(os.path.dirname(self.used_file), exist_ok=True)
        with open(self.used_file, "w", encoding="utf-8") as f:
            json.dump(used, f, indent=2)
        return chosen

    def export_prompt_pack(self, script: Dict[str, Any], topic: str) -> str:
        """
        Exports a ready-to-use prompt pack for:
        1. DeepSeek / ChatGPT (free research)
        2. Weavy AI (9:16 animation / business scenes)
        3. Speechma.com (copy-paste voiceover script)
        """
        out_txt = os.path.abspath(os.path.join(self.inputs_dir, f"{script['id']}_studio_pack.txt"))
        full_voice = " ".join(s["text"] for s in script["scenes"])

        deepseek_prompt = (
            f"Research and write a high-retention 30-second Instagram Reel script in natural Hinglish "
            f"for topic '{topic}'. Give: (1) 5-word curiosity Hook, (2) 3 short visual scenes with Weavy AI "
            f"9:16 animation prompts, and (3) a clean voiceover paragraph under 75 words for Speechma TTS."
        )

        lines = [
            "============================================================",
            f"  AI STORY & BUSINESS STUDIO PACK ({script['title']})",
            "============================================================\n",
            "1. DEEPSEEK / CHATGPT FREE RESEARCH PROMPT:",
            deepseek_prompt,
            "\n2. WEAVY AI (weavy.ai) 9:16 VIDEO SCENE PROMPTS:",
        ]
        for idx, sc in enumerate(script["scenes"], 1):
            lines.append(f"  Scene {idx} [{sc['headline']}]:\n  {sc['weavy_prompt']}\n")
        lines.extend([
            "3. SPEECHMA (speechma.com) FREE VOICEOVER SCRIPT (Copy & Paste):",
            f"  {full_voice}\n",
            "4. FREE WEB TOOLS COMPATIBLE WITH THIS PIPELINE:",
            "  - Zsky AI (zsky.ai): Unlimited free 5s AI videos in browser (download clips -> pass via --clips)",
            "  - Steve AI / Pictory / D-ID: Free trial clips -> pass via --clips",
            "  - 100% Free Auto Mode (Zero paid tools): python cli.py story-reel --topic " + topic + " --ai-visuals --publish\n",
            "5. AUTO-ASSEMBLY COMMAND (After downloading clips from Zsky/Steve/Pictory/Weavy + Speechma MP3):",
            f"  python cli.py story-reel --topic {topic} --clips clip1.mp4 clip2.mp4 clip3.mp4 --voice speechma.mp3 --publish",
            "============================================================"
        ])
        with open(out_txt, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return out_txt

    def synthesize_free_voiceover(self, text: str, output_mp3: str) -> str:
        """Generates free Hinglish voiceover using gTTS and speeds up slightly (1.12x) for crisp pacing."""
        raw_mp3 = output_mp3.replace(".mp3", "_raw.mp3")
        gTTS(text=text, lang="hi", tld="co.in", slow=False).save(raw_mp3)
        cmd = [
            self.v_proc.ffmpeg_bin, "-y", "-i", raw_mp3,
            "-af", "atempo=1.12", "-c:a", "libmp3lame", "-b:a", "192k", output_mp3
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        if os.path.exists(raw_mp3):
            os.remove(raw_mp3)
        return output_mp3

    def _render_kinetic_scene_image(self, scene: Dict[str, str], step_num: int, total_steps: int, out_jpg: str):
        """Creates a sleek 1080x1920 Neon Green & Obsidian story scene frame when Weavy clips aren't passed."""
        w, h = 1080, 1920
        img = Image.new("RGB", (w, h), (6, 13, 10))
        draw = ImageDraw.Draw(img)

        for y in range(h):
            t = y / h
            draw.line([(0, y), (w, y)], fill=(int(6 + 10 * t), int(13 + 28 * t), int(10 + 20 * t)))

        draw.rounded_rectangle([60, 140, w - 60, h - 220], radius=42, outline=(0, 255, 102), width=4)

        try:
            f_step = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
            f_head = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 66)
            f_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 44)
        except Exception:
            f_step = f_head = f_sub = ImageFont.load_default()

        draw.text((110, 220), f"STEP {step_num} / {total_steps}  •  @{self.brand_handle.upper()}", font=f_step, fill=(16, 185, 129))
        draw.rectangle([110, 290, 320, 298], fill=(0, 255, 102))

        hy = 440
        for line in textwrap.wrap(scene["headline"], width=18):
            draw.text((110, hy), line, font=f_head, fill=(0, 255, 102))
            hy += 86

        sy = hy + 60
        for line in textwrap.wrap(scene["subtitle"], width=30):
            draw.text((110, sy), line, font=f_sub, fill=(241, 245, 249))
            sy += 62

        img.save(out_jpg, format="JPEG", quality=92)

    def _fetch_free_ai_scene_image(
        self,
        scene: Dict[str, str],
        step_num: int,
        total_steps: int,
        out_jpg: str,
        seed: int = 42
    ) -> bool:
        """
        Generates a 100% free AI cartoon/3D scene via Pollinations.ai (respecting 45s free limit)
        and composites a crisp branded vignette + story headline frame.
        """
        prompt = urllib.parse.quote(scene["weavy_prompt"])
        url = f"https://image.pollinations.ai/prompt/{prompt}?width=768&height=1344&nologo=true&seed={seed}"
        for attempt in range(2):
            try:
                r = requests.get(url, timeout=60)
                if r.status_code == 200 and "image" in r.headers.get("content-type", "") and len(r.content) > 10000:
                    tmp_raw = out_jpg.replace(".jpg", "_ai_raw.jpg")
                    with open(tmp_raw, "wb") as f:
                        f.write(r.content)
                    # Composite clean 1080x1920 vertical frame (zoom-crop 1.08x removes corner watermark)
                    bg = Image.open(tmp_raw).convert("RGB")
                    bw, bh = bg.size
                    crop_box = (int(bw * 0.04), int(bh * 0.04), int(bw * 0.96), int(bh * 0.92))
                    bg = bg.crop(crop_box).resize((1080, 1920), Image.Resampling.LANCZOS)

                    # Apply dark top/bottom gradient scrim for readable captions & branding
                    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                    od = ImageDraw.Draw(overlay)
                    for y in range(0, 480):
                        alpha = int(200 * (1 - y / 480))
                        od.line([(0, y), (1080, y)], fill=(6, 13, 10, alpha))
                    for y in range(1180, 1920):
                        alpha = int(230 * ((y - 1180) / 740))
                        od.line([(0, y), (1080, y)], fill=(6, 13, 10, alpha))

                    composed = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
                    draw = ImageDraw.Draw(composed)
                    try:
                        f_step = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 32)
                        f_head = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 58)
                    except Exception:
                        try:
                            f_step = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
                            f_head = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
                        except Exception:
                            f_step = f_head = ImageFont.load_default()

                    draw.text((80, 150), f"SCENE {step_num}/{total_steps}  •  @{self.brand_handle.upper()}", font=f_step, fill=(0, 255, 102))
                    draw.text((80, 1240), scene["headline"], font=f_head, fill=(0, 255, 102))
                    composed.save(out_jpg, format="JPEG", quality=92)
                    if os.path.exists(tmp_raw):
                        os.remove(tmp_raw)
                    return True
                elif r.status_code == 402 and attempt == 0:
                    print("[StoryReelStudio] Free AI image rate-limit (45s). Waiting 46s for next free AI scene...")
                    time.sleep(46)
            except Exception as e:
                print(f"[StoryReelStudio] AI scene fallback ({e}), using kinetic card.")
                break
        return False

    def build_story_reel(
        self,
        topic: str = "business_guide",
        weavy_clips: Optional[List[str]] = None,
        voice_path: Optional[str] = None,
        output_mp4: Optional[str] = None,
        use_ai_visuals: bool = False
    ) -> Dict[str, Any]:
        """Assembles Weavy AI clips (or animated fallback scenes) + Speechma/gTTS voice + captions."""
        script = self.pick_script(topic)
        prompt_pack_path = self.export_prompt_pack(script, topic)

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        work_dir = os.path.abspath(os.path.join("storage", "clips"))
        os.makedirs(work_dir, exist_ok=True)
        out_mp4 = output_mp4 or os.path.abspath(os.path.join(work_dir, f"story_{topic}_{stamp}.mp4"))
        ass_path = os.path.abspath(os.path.join(work_dir, f"story_{topic}_{stamp}.ass"))

        # 1. Audio: use provided Speechma MP3 or synthesize free voiceover via gTTS
        full_voice_text = " ".join(s["text"] for s in script["scenes"])
        if voice_path and os.path.exists(voice_path):
            audio_file = os.path.abspath(voice_path)
        else:
            audio_file = os.path.abspath(os.path.join(work_dir, f"voice_{stamp}.mp3"))
            self.synthesize_free_voiceover(full_voice_text, audio_file)

        audio_dur, _ = self.v_proc.probe_video(audio_file)
        total_dur = max(12.0, min(58.0, audio_dur + 0.8))

        # 2. Build phrase-synced ASS captions matched to audio duration
        scenes = script["scenes"]
        words_data = []
        per_scene = total_dur / max(1, len(scenes))
        for idx, sc in enumerate(scenes):
            s_start = idx * per_scene
            sc_words = sc["subtitle"].split()
            step = per_scene / max(1, len(sc_words))
            for wi, w in enumerate(sc_words):
                words_data.append({
                    "word": w,
                    "start": round(s_start + wi * step, 2),
                    "end": round(s_start + (wi + 1) * step, 2)
                })

        self.v_proc.generate_ass_subtitles(
            words_data,
            script["hook"],
            ass_path,
            page_handle=self.brand_handle,
            clip_duration=total_dur
        )
        escaped_ass = ass_path.replace("\\", "/").replace(":", "\\:")

        # 3. Video track: Weavy AI clips OR kinetic animated Pillow slides
        valid_clips = [c for c in (weavy_clips or []) if os.path.exists(c)]
        temp_video = os.path.abspath(os.path.join(work_dir, f"raw_story_{stamp}.mp4"))

        if valid_clips:
            concat_txt = os.path.abspath(os.path.join(work_dir, f"concat_{stamp}.txt"))
            norm_clips = []
            for idx, cp in enumerate(valid_clips):
                nc = os.path.abspath(os.path.join(work_dir, f"norm_{stamp}_{idx}.mp4"))
                subprocess.run([
                    self.v_proc.ffmpeg_bin, "-y", "-i", cp,
                    "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", nc
                ], capture_output=True, check=True)
                norm_clips.append(nc)
            with open(concat_txt, "w", encoding="utf-8") as cf:
                for nc in norm_clips:
                    cf.write(f"file '{nc.replace(chr(92), '/')}'\n")
            subprocess.run([
                self.v_proc.ffmpeg_bin, "-y", "-stream_loop", "-1",
                "-f", "concat", "-safe", "0", "-i", concat_txt,
                "-t", str(total_dur), "-c:v", "libx264", "-pix_fmt", "yuv420p", temp_video
            ], capture_output=True, check=True)
        else:
            scene_videos = []
            for idx, sc in enumerate(scenes):
                sc_img = os.path.abspath(os.path.join(work_dir, f"sc_{stamp}_{idx}.jpg"))
                sc_mp4 = os.path.abspath(os.path.join(work_dir, f"sc_{stamp}_{idx}.mp4"))
                used_ai = False
                if use_ai_visuals:
                    used_ai = self._fetch_free_ai_scene_image(sc, idx + 1, len(scenes), sc_img, seed=100 + idx)
                if not used_ai:
                    self._render_kinetic_scene_image(sc, idx + 1, len(scenes), sc_img)
                frames = max(60, int(per_scene * 30))
                subprocess.run([
                    self.v_proc.ffmpeg_bin, "-y", "-loop", "1", "-i", sc_img,
                    "-vf", f"zoompan=z='min(zoom+0.0012,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1",
                    "-t", f"{per_scene:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", sc_mp4
                ], capture_output=True, check=True)
                scene_videos.append(sc_mp4)

            concat_txt = os.path.abspath(os.path.join(work_dir, f"concat_{stamp}.txt"))
            with open(concat_txt, "w", encoding="utf-8") as cf:
                for sv in scene_videos:
                    cf.write(f"file '{sv.replace(chr(92), '/')}'\n")
            subprocess.run([
                self.v_proc.ffmpeg_bin, "-y", "-f", "concat", "-safe", "0",
                "-i", concat_txt, "-c:v", "copy", temp_video
            ], capture_output=True, check=True)

        # 4. Final Meta-compliant merge: video + voiceover + burned-in ASS captions/branding
        final_cmd = [
            self.v_proc.ffmpeg_bin, "-y",
            "-i", temp_video,
            "-i", audio_file,
            "-vf", f"ass='{escaped_ass}',setsar=1",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-profile:v", "high", "-level", "4.0",
            "-preset", "veryfast", "-crf", "23", "-r", "30", "-g", "60", "-keyint_min", "60",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
            "-shortest", "-movflags", "+faststart",
            out_mp4
        ]
        subprocess.run(final_cmd, capture_output=True, check=True)

        tags_str = " ".join(script["tags"][:5])
        caption = (
            f"{script['caption_q']}\n"
            f"Follow @{self.brand_handle} for daily stories & business guides!\n"
            f"Comment 'GUIDE' for more!"
        )
        metadata = {
            "hook": script["hook"],
            "caption": caption,
            "caption_length": len(caption),
            "hashtags": script["tags"][:5],
            "full_post": f"{caption}\n\n{tags_str}"
        }
        return {
            "success": os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 10000,
            "mp4_path": out_mp4,
            "prompt_pack": prompt_pack_path,
            "used_weavy_clips": len(valid_clips) > 0,
            "used_custom_voice": bool(voice_path and os.path.exists(voice_path)),
            "duration": round(total_dur, 1),
            "metadata": metadata,
            "script": script
        }
