"""
core/image_post_generator.py
Generates unique, meaningful 1080x1350 (4:5) Instagram Image Posts
with practical life lessons, mindset shifts, and @desi.pulse09 branding.
"""

import os
import json
import textwrap
from typing import Dict, Any, List, Optional
from PIL import Image, ImageDraw, ImageFont

LIFE_WISDOM_LIBRARY: List[Dict[str, str]] = [
    {
        "id": "lw_01",
        "category": "LIFE LESSON",
        "headline": "DISCIPLINE BEATS MOTIVATION",
        "body": "Motivation 2 din mein khatam ho jaati hai, par roz ka 1% discipline 1 saal mein aapko 37x aage le jaata hai.",
        "action": "Aaj ka ek zaroori kaam bina mood dekhe poora karo.",
        "tags": "#LifeLessons #Discipline #MindsetMatters #DailyMotivation #SelfGrowth"
    },
    {
        "id": "lw_02",
        "category": "MINDSET",
        "headline": "PROTECT YOUR MENTAL PEACE",
        "body": "Har argument jeetna zaroori nahi hota. Kuch logon ko unki galatfehmi ke saath chhod dena hi asli samajhdari hai.",
        "action": "Apni energy sirf un logon par lagao jo aapki kadar karte hain.",
        "tags": "#MentalPeace #Wisdom #LifeAdvice #SelfRespect #Mindset"
    },
    {
        "id": "lw_03",
        "category": "SUCCESS RULE",
        "headline": "BUILD IN SILENCE",
        "body": "Apne plans tab tak kisi ko mat batao jab tak aapke results khud duniya mein shor na macha dein.",
        "action": "Aaj 60 minute sirf apni skill aur income badhane par lagao.",
        "tags": "#BuildInSilence #SuccessMindset #HustleSmart #Growth #Focus"
    },
    {
        "id": "lw_04",
        "category": "PSYCHOLOGY",
        "headline": "THE 5-YEAR RULE",
        "body": "Agar koi baat aaj se 5 saal baad matter nahi karegi, toh uspe aaj apni zindagi ke 5 minute bhi barbad mat karo.",
        "action": "Chhoti tensions ko chhodo, apne bade goal par focus karo.",
        "tags": "#Psychology #LifeRules #Overthinking #PeaceOfMind #Mindset"
    },
    {
        "id": "lw_05",
        "category": "CAREER & INCOME",
        "headline": "SKILLS PAY THE BILLS",
        "body": "Degree sirf interview dilati hai, par aapki real-world skill aur communication aapko lifetime income deti hai.",
        "action": "Har hafte ek nayi high-income skill par 3 ghante practice karo.",
        "tags": "#SkillDevelopment #CareerGrowth #FinancialFreedom #Income #Learning"
    },
    {
        "id": "lw_06",
        "category": "REALITY CHECK",
        "headline": "NO ONE IS COMING TO SAVE YOU",
        "body": "Aapki life tabhi badlegi jab aap excuses dena band karke apni har situation ki 100% responsibility khud loge.",
        "action": "Aaj ek excuse khatam karo aur pehla chhota step lo.",
        "tags": "#SelfAccountability #LifeTruth #PersonalGrowth #MindsetShift #Success"
    },
    {
        "id": "lw_07",
        "category": "TIME VALUE",
        "headline": "YOUR CIRCLE DECIDES YOUR FUTURE",
        "body": "Agar aapke 5 close dost sirf timepass aur gossip karte hain, toh aapka future bhi wahin atak jayega.",
        "action": "Un logon ke saath baitho jo ideas, growth aur kaam ki baat karein.",
        "tags": "#GoodCompany #LifeLessons #SuccessHabits #GrowthMindset #Wisdom"
    },
    {
        "id": "lw_08",
        "category": "CONSISTENCY",
        "headline": "SMALL STEPS WIN BIG",
        "body": "Badi kamyabi ek raat mein nahi milti, par roz ke chhote-chhote steps ek din bada empire bana dete hain.",
        "action": "Kal se sirf 1% behtar banne ka target rakho.",
        "tags": "#Consistency #DailyHabits #MotivationIndia #Success #KeepGoing"
    },
    {
        "id": "lw_09",
        "category": "MONEY WISDOM",
        "headline": "SAVE TO INVEST, NOT TO SHOW OFF",
        "body": "Logon ko impress karne ke liye mehngi cheezein kharidna band karo; woh assets banao jo sote hue bhi paisa dein.",
        "action": "Apni har kamai ka kam se kam 20% alag save aur invest karo.",
        "tags": "#MoneyMindset #FinancialLiteracy #WealthBuilding #SmartMoney #LifeAdvice"
    },
    {
        "id": "lw_10",
        "category": "CONFIDENCE",
        "headline": "COMFORT ZONE IS A TRAP",
        "body": "Jis kaam ko shuru karne mein aapko thoda darr lagta hai, aksar wahi kaam aapki poori zindagi badal deta hai.",
        "action": "Aaj ek aisa kaam karo jisse aap kal tak tal rahe the.",
        "tags": "#ComfortZone #Fearless #Confidence #SelfImprovement #Growth"
    },
    {
        "id": "lw_11",
        "category": "EMOTIONAL IQ",
        "headline": "MASTER YOUR REACTION",
        "body": "Zindagi mein 10% cheezein aapke saath hoti hain, aur 90% is par depend karta hai ki aap react kaise karte ho.",
        "action": "Gusse ya tension mein bolne se pehle 10 second rukna seekho.",
        "tags": "#EmotionalIntelligence #SelfControl #CalmMind #Wisdom #LifeTips"
    },
    {
        "id": "lw_12",
        "category": "HEALTH & ENERGY",
        "headline": "BODY IS YOUR REAL WEALTH",
        "body": "Agar aapki health kharab hai toh duniya ki saari daulat aur success bhi aapko sukoon nahi de sakti.",
        "action": "Roz 30 minute walk/workout aur 7 ghante ki poori neend lo.",
        "tags": "#HealthIsWealth #FitnessMindset #DailyRoutine #SelfCare #LifeLesson"
    },
    {
        "id": "lw_13",
        "category": "DHARMIK WISDOM",
        "headline": "KARMA RETURNS EVERYTHING",
        "body": "Bhagavad Gita sikhata hai: aapka kaam sirf imaandari se karma karna hai. Sahi samay aane par Ishwar sabse behtar fal deta hai.",
        "action": "Aaj bina kisi swarth ke kisi ek zarooratmand ki madad karein.",
        "tags": "#BhagavadGita #SanatanDharma #Karma #DharmikThoughts #DesiPulse09"
    },
    {
        "id": "lw_14",
        "category": "BHAKTI & PEACE",
        "headline": "START YOUR DAY WITH FAITH",
        "body": "Jab har rasta band lage, tab Mahadev aur Shri Krishna par bharosa rakho. Bhakti insaan ko har dar se azaad karti hai.",
        "action": "Subah 5 minute shanti se bhajan sunein aur Ishwar ka dhanyawad karein.",
        "tags": "#HarHarMahadev #JaiShriKrishna #MorningBhakti #SpiritualPeace #DesiPulse09"
    }
]

THEMES = [
    {"bg1": (6, 13, 10), "bg2": (12, 34, 24), "accent": (0, 255, 102), "accent2": (16, 185, 129)},
    {"bg1": (9, 20, 16), "bg2": (18, 44, 34), "accent": (57, 255, 20), "accent2": (52, 211, 153)},
    {"bg1": (10, 16, 20), "bg2": (16, 36, 32), "accent": (52, 211, 153), "accent2": (245, 158, 11)},
]


class MeaningfulImagePostGenerator:
    WIDTH = 1080
    HEIGHT = 1350

    def __init__(self, brand_handle: str = "desi.pulse09", logo_path: str = "assets/desi_pulse_logo.jpg"):
        self.brand_handle = brand_handle.replace("@", "")
        self.logo_path = logo_path
        self.used_file = os.path.join("storage", "used_quote_ids.json")

    def _load_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        candidates = []
        if bold:
            candidates = [
                "C:/Windows/Fonts/arialbd.ttf",
                "C:/Windows/Fonts/segoeuib.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
        else:
            candidates = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/segoeui.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
        return ImageFont.load_default()

    def pick_next_wisdom(self) -> Dict[str, str]:
        used = []
        if os.path.exists(self.used_file):
            try:
                with open(self.used_file, "r", encoding="utf-8") as f:
                    used = json.load(f)
            except Exception:
                used = []

        available = [item for item in LIFE_WISDOM_LIBRARY if item["id"] not in used]
        if not available:
            used = []
            available = LIFE_WISDOM_LIBRARY

        chosen = available[0]
        used.append(chosen["id"])
        os.makedirs(os.path.dirname(self.used_file), exist_ok=True)
        with open(self.used_file, "w", encoding="utf-8") as f:
            json.dump(used, f, indent=2)
        return chosen

    def render_post_image(
        self,
        wisdom: Dict[str, str],
        output_path: str,
        theme_idx: int = 0
    ) -> str:
        """Renders a crisp 1080x1350 meaningful wisdom graphic card as JPEG."""
        theme = THEMES[theme_idx % len(THEMES)]
        img = Image.new("RGB", (self.WIDTH, self.HEIGHT), theme["bg1"])
        draw = ImageDraw.Draw(img)

        # Vertical gradient background
        r1, g1, b1 = theme["bg1"]
        r2, g2, b2 = theme["bg2"]
        for y in range(self.HEIGHT):
            t = y / self.HEIGHT
            r = int(r1 + (r2 - r1) * t)
            g = int(g1 + (g2 - g1) * t)
            b = int(b1 + (b2 - b1) * t)
            draw.line([(0, y), (self.WIDTH, y)], fill=(r, g, b))

        # Outer & inner framed card
        margin = 54
        draw.rounded_rectangle(
            [margin, margin, self.WIDTH - margin, self.HEIGHT - margin],
            radius=36,
            outline=theme["accent"],
            width=4
        )
        draw.rounded_rectangle(
            [margin + 14, margin + 14, self.WIDTH - margin - 14, self.HEIGHT - margin - 14],
            radius=28,
            outline=(55, 65, 81),
            width=2
        )

        # Fonts
        f_brand = self._load_font(30, bold=True)
        f_cat = self._load_font(28, bold=True)
        f_head = self._load_font(60, bold=True)
        f_body = self._load_font(42, bold=False)
        f_act_lbl = self._load_font(26, bold=True)
        f_act = self._load_font(34, bold=True)
        f_foot = self._load_font(25, bold=False)

        # Brand badge + optional DP logo thumbnail
        y_cursor = 110
        x_brand = 105
        if os.path.exists(self.logo_path):
            try:
                logo = Image.open(self.logo_path).convert("RGB").resize((68, 68))
                mask = Image.new("L", (68, 68), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, 68, 68), fill=255)
                img.paste(logo, (x_brand, y_cursor - 10), mask)
                x_brand += 86
            except Exception:
                pass
        draw.text((x_brand, y_cursor + 6), f"@{self.brand_handle.upper()}", font=f_brand, fill=(243, 244, 246))

        # Category pill on top-right
        cat_txt = wisdom["category"]
        cat_w = int(draw.textlength(cat_txt, font=f_cat)) + 48
        pill_x1 = self.WIDTH - 105 - cat_w
        draw.rounded_rectangle([pill_x1, y_cursor - 2, self.WIDTH - 105, y_cursor + 52], radius=24, fill=theme["accent"])
        draw.text((pill_x1 + 24, y_cursor + 10), cat_txt, font=f_cat, fill=(10, 14, 26))

        # Divider bar
        y_cursor = 235
        draw.rectangle([105, y_cursor, 280, y_cursor + 8], fill=theme["accent2"])

        # Headline
        y_cursor = 275
        head_lines = textwrap.wrap(wisdom["headline"], width=22)
        for line in head_lines:
            draw.text((105, y_cursor), line, font=f_head, fill=theme["accent"])
            y_cursor += 76

        # Body lesson
        y_cursor += 35
        body_lines = textwrap.wrap(wisdom["body"], width=34)
        for line in body_lines:
            draw.text((105, y_cursor), line, font=f_body, fill=(241, 245, 249))
            y_cursor += 60

        # Action Tip Highlight Box near bottom
        box_y1 = 945
        box_y2 = 1145
        draw.rounded_rectangle([105, box_y1, self.WIDTH - 105, box_y2], radius=24, fill=(24, 34, 56), outline=theme["accent2"], width=3)
        draw.text((138, box_y1 + 26), "TODAY'S LIFE ACTION:", font=f_act_lbl, fill=theme["accent2"])
        act_lines = textwrap.wrap(wisdom["action"], width=36)
        ay = box_y1 + 70
        for line in act_lines[:2]:
            draw.text((138, ay), line, font=f_act, fill=(255, 255, 255))
            ay += 46

        # Footer CTA
        footer_txt = f"SAVE THIS POST  •  SHARE WITH A FRIEND  •  @{self.brand_handle.upper()}"
        fw = draw.textlength(footer_txt, font=f_foot)
        draw.text(((self.WIDTH - fw) / 2, 1215), footer_txt, font=f_foot, fill=(156, 163, 175))

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        img.save(output_path, format="JPEG", quality=95)
        return output_path

    def build_caption(self, wisdom: Dict[str, str]) -> str:
        return (
            f"{wisdom['headline'].title()} — {wisdom['body']}\n\n"
            f"Aaj ka step: {wisdom['action']}\n"
            f"Save this & follow @{self.brand_handle} for daily wisdom, facts & viral reels!\n\n"
            f"{wisdom['tags']}"
        )
