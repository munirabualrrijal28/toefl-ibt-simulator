"""
Verify TEST_1_DATA counts/consistency, generate SVG visual assets,
and write an audio manifest JSON for PowerShell TTS synthesis.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.test_bank import TEST_1_DATA


def verify_bank():
    r = TEST_1_DATA["reading"]
    m1_r = (
        sum(len(c["words"]) for c in r["completeTheWords"])
        + sum(len(d["questions"]) for d in r["dailyLife"])
        + sum(len(a["questions"]) for a in r["academicPassages"])
    )
    m2h_r = sum(len(c["words"]) for c in r["module2Hard"]["completeTheWords"]) + sum(len(a["questions"]) for a in r["module2Hard"]["academicPassages"])
    m2e_r = sum(len(c["words"]) for c in r["module2Easy"]["completeTheWords"]) + sum(len(a["questions"]) for a in r["module2Easy"]["academicPassages"])
    assert m1_r == 35, f"Reading M1 expected 35, got {m1_r}"
    assert m2h_r == 15, f"Reading M2H expected 15, got {m2h_r}"
    assert m2e_r == 15, f"Reading M2E expected 15, got {m2e_r}"

    l = TEST_1_DATA["listening"]
    def count_l(mod):
        return (
            len(mod["chooseResponse"])
            + sum(len(x["questions"]) for x in mod["conversations"])
            + sum(len(x["questions"]) for x in mod["announcements"])
            + sum(len(x["questions"]) for x in mod["academicTalks"])
        )
    assert count_l(l["modules"][0]) == 32
    assert count_l(l["module2Hard"]) == 15
    assert count_l(l["module2Easy"]) == 15

    w = TEST_1_DATA["writing"]
    assert len(w["buildASentence"]) == 10
    for bas in w["buildASentence"]:
        assert len(bas["correctOrder"]) == bas["numBlanks"], f"BAS mismatch {bas['id']}"
        for c in bas["correctOrder"]:
            assert c in bas["wordChunks"], f"Missing chunk {c} in {bas['id']}"

    s = TEST_1_DATA["speaking"]
    assert len(s["listenAndRepeat"]) == 7
    assert len(s["interview"]["questions"]) == 4
    print("Verification PASSED: Reading 35+15, Listening 32+15, Writing 10+1+1, Speaking 7+4 = 120 items.")


def write_svgs():
    img_dir = ROOT / "frontend" / "public" / "assets" / "images"
    (img_dir / "speaking").mkdir(parents=True, exist_ok=True)
    (img_dir / "avatars").mkdir(parents=True, exist_ok=True)
    (img_dir / "listening").mkdir(parents=True, exist_ok=True)

    # 1. Library Scene SVG (800x480) aligned to sceneParts boxes
    library_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 480" width="800" height="480">
  <defs>
    <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f1f5f9"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#d6cfc2"/>
      <stop offset="100%" stop-color="#bfb5a4"/>
    </linearGradient>
  </defs>
  <!-- Background Wall & Floor -->
  <rect width="800" height="340" fill="url(#wall)"/>
  <rect y="340" width="800" height="140" fill="url(#floor)"/>
  <line x1="0" y1="340" x2="800" y2="340" stroke="#94a3b8" stroke-width="2"/>

  <!-- Part 6: Quiet Zone Sign (315, 14, 175, 36) -->
  <rect x="315" y="14" width="175" height="36" rx="6" fill="#0f3d68"/>
  <text x="402" y="37" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="700" fill="#ffffff" letter-spacing="1">QUIET ZONE</text>

  <!-- Part 3: Self-Checkout Kiosk (60, 95, 150, 125) -->
  <rect x="88" y="102" width="94" height="112" rx="8" fill="#334155"/>
  <rect x="98" y="114" width="74" height="52" rx="4" fill="#38bdf8"/>
  <text x="135" y="138" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="700" fill="#0f172a">SELF</text>
  <text x="135" y="152" text-anchor="middle" font-family="Arial, sans-serif" font-size="10" font-weight="700" fill="#0f172a">CHECKOUT</text>
  <rect x="102" y="176" width="66" height="14" rx="2" fill="#94a3b8"/>
  <rect x="122" y="196" width="26" height="10" rx="2" fill="#22c55e"/>

  <!-- Part 1: Book Stacks (265, 55, 245, 175) -->
  <rect x="272" y="62" width="230" height="162" rx="4" fill="#7c4a2d"/>
  <rect x="280" y="70" width="214" height="44" fill="#5c351e"/>
  <rect x="280" y="122" width="214" height="44" fill="#5c351e"/>
  <rect x="280" y="174" width="214" height="44" fill="#5c351e"/>
  <!-- Books row 1 -->
  <rect x="286" y="76" width="16" height="38" fill="#ef4444"/><rect x="304" y="80" width="14" height="34" fill="#3b82f6"/>
  <rect x="320" y="74" width="18" height="40" fill="#10b981"/><rect x="340" y="78" width="15" height="36" fill="#f59e0b"/>
  <rect x="360" y="75" width="17" height="39" fill="#6366f1"/><rect x="380" y="81" width="14" height="33" fill="#ec4899"/>
  <rect x="398" y="76" width="20" height="38" fill="#0ea5e9"/><rect x="422" y="78" width="15" height="36" fill="#84cc16"/>
  <rect x="442" y="74" width="16" height="40" fill="#f97316"/><rect x="462" y="78" width="22" height="36" fill="#14b8a6"/>
  <!-- Books row 2 -->
  <rect x="288" y="128" width="18" height="38" fill="#0284c7"/><rect x="310" y="132" width="14" height="34" fill="#e11d48"/>
  <rect x="328" y="126" width="16" height="40" fill="#eab308"/><rect x="348" y="130" width="20" height="36" fill="#7c3aed"/>
  <rect x="374" y="128" width="15" height="38" fill="#059669"/><rect x="394" y="131" width="17" height="35" fill="#dc2626"/>
  <rect x="416" y="127" width="18" height="39" fill="#2563eb"/><rect x="438" y="132" width="16" height="34" fill="#d97706"/>
  <!-- Books row 3 -->
  <rect x="286" y="180" width="15" height="38" fill="#4f46e5"/><rect x="305" y="184" width="19" height="34" fill="#16a34a"/>
  <rect x="328" y="178" width="16" height="40" fill="#db2777"/><rect x="348" y="182" width="14" height="36" fill="#0891b2"/>
  <rect x="368" y="180" width="20" height="38" fill="#ca8a04"/><rect x="395" y="182" width="17" height="36" fill="#9333ea"/>
  <rect x="418" y="178" width="18" height="40" fill="#ea580c"/><rect x="442" y="181" width="16" height="37" fill="#0d9488"/>

  <!-- Part 2: Study Carrels (545, 80, 215, 145) -->
  <rect x="554" y="88" width="196" height="130" rx="6" fill="#cbd5e1" stroke="#64748b" stroke-width="2"/>
  <line x1="652" y1="88" x2="652" y2="218" stroke="#64748b" stroke-width="3"/>
  <rect x="562" y="162" width="82" height="10" fill="#94a3b8"/>
  <rect x="660" y="162" width="82" height="10" fill="#94a3b8"/>
  <!-- Desk lamps -->
  <path d="M582 162 L582 128 L602 122" stroke="#1e293b" stroke-width="3" fill="none"/>
  <polygon points="596,118 612,126 594,132" fill="#facc15"/>
  <path d="M682 162 L682 128 L702 122" stroke="#1e293b" stroke-width="3" fill="none"/>
  <polygon points="696,118 712,126 694,132" fill="#facc15"/>

  <!-- Part 0: Circulation Desk (38, 248, 195, 115) -->
  <rect x="45" y="290" width="180" height="68" rx="6" fill="#8b5a2b"/>
  <rect x="40" y="280" width="190" height="14" rx="4" fill="#a86f38"/>
  <!-- Librarian behind desk -->
  <circle cx="135" cy="264" r="14" fill="#fde68a"/>
  <path d="M115 280 Q135 268 155 280" fill="#0284c7"/>
  <!-- Monitor on desk -->
  <rect x="70" y="256" width="32" height="22" rx="2" fill="#1e293b"/>
  <rect x="73" y="259" width="26" height="15" fill="#bae6fd"/>
  <rect x="172" y="270" width="36" height="10" rx="2" fill="#e2e8f0"/>
  <text x="135" y="330" text-anchor="middle" font-family="Arial, sans-serif" font-size="11" font-weight="700" fill="#fef3c7">CIRCULATION DESK</text>

  <!-- Part 4: Student at Laptop (310, 268, 195, 155) -->
  <rect x="318" y="338" width="178" height="14" rx="4" fill="#a86f38"/>
  <rect x="332" y="352" width="10" height="62" fill="#78350f"/>
  <rect x="472" y="352" width="10" height="62" fill="#78350f"/>
  <!-- Student -->
  <circle cx="408" cy="292" r="18" fill="#fed7aa"/>
  <path d="M380 338 Q408 308 436 338" fill="#2563eb"/>
  <!-- Laptop -->
  <polygon points="376,338 436,338 442,312 382,312" fill="#334155"/>
  <rect x="368" y="336" width="76" height="4" rx="2" fill="#64748b"/>
  <!-- Power outlet icon on table edge -->
  <rect x="462" y="341" width="16" height="8" rx="2" fill="#f8fafc"/>

  <!-- Part 5: Reserved Books Cart (555, 270, 190, 135) -->
  <rect x="572" y="286" width="154" height="92" rx="6" fill="#475569"/>
  <rect x="580" y="294" width="138" height="32" fill="#cbd5e1"/>
  <rect x="580" y="334" width="138" height="32" fill="#cbd5e1"/>
  <!-- Cart books -->
  <rect x="588" y="296" width="18" height="28" fill="#dc2626"/><rect x="610" y="298" width="16" height="26" fill="#2563eb"/>
  <rect x="630" y="296" width="18" height="28" fill="#16a34a"/><rect x="652" y="297" width="18" height="27" fill="#9333ea"/>
  <rect x="588" y="336" width="22" height="28" fill="#f59e0b"/><rect x="615" y="338" width="18" height="26" fill="#0d9488"/>
  <rect x="640" y="336" width="20" height="28" fill="#e11d48"/>
  <!-- Wheels -->
  <circle cx="592" cy="390" r="10" fill="#1e293b"/>
  <circle cx="706" cy="390" r="10" fill="#1e293b"/>
  <rect x="606" y="272" width="88" height="16" rx="3" fill="#fef08a"/>
  <text x="650" y="284" text-anchor="middle" font-family="Arial, sans-serif" font-size="9" font-weight="700" fill="#854d0e">COURSE RESERVES</text>
</svg>'''
    (img_dir / "speaking" / "library-scene.svg").write_text(library_svg, encoding="utf-8")

    # 2. Clean portrait avatars
    def avatar_svg(bg, skin, hair, shirt, glasses=False):
        g = '<rect x="34" y="45" width="13" height="9" rx="2" fill="none" stroke="#1e293b" stroke-width="2"/><rect x="53" y="45" width="13" height="9" rx="2" fill="none" stroke="#1e293b" stroke-width="2"/><line x1="47" y1="49" x2="53" y2="49" stroke="#1e293b" stroke-width="2"/>' if glasses else ""
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <rect width="100" height="100" rx="50" fill="{bg}"/>
  <path d="M18 100 C22 76 78 76 82 100 Z" fill="{shirt}"/>
  <circle cx="50" cy="48" r="22" fill="{skin}"/>
  <path d="M27 45 C27 20 73 20 73 45 C68 33 32 33 27 45 Z" fill="{hair}"/>
  <circle cx="41" cy="49" r="2.5" fill="#1e293b"/>
  <circle cx="59" cy="49" r="2.5" fill="#1e293b"/>
  <path d="M43 59 Q50 64 57 59" stroke="#9a3412" stroke-width="2.2" fill="none" stroke-linecap="round"/>
  {g}
</svg>'''

    (img_dir / "avatars" / "female-1.svg").write_text(avatar_svg("#dbeafe", "#fde68a", "#451a03", "#2563eb"), encoding="utf-8")
    (img_dir / "avatars" / "female-2.svg").write_text(avatar_svg("#fae8ff", "#fed7aa", "#1c1917", "#9333ea", True), encoding="utf-8")
    (img_dir / "avatars" / "male-1.svg").write_text(avatar_svg("#dcfce7", "#fed7aa", "#292524", "#0d9488"), encoding="utf-8")
    (img_dir / "avatars" / "male-2.svg").write_text(avatar_svg("#fef3c7", "#f5d0a9", "#78350f", "#0369a1", True), encoding="utf-8")
    (img_dir / "avatars" / "prof-male.svg").write_text(avatar_svg("#e0e7ff", "#f5d0a9", "#64748b", "#1e3a8a", True), encoding="utf-8")
    (img_dir / "avatars" / "interviewer.svg").write_text(avatar_svg("#cffafe", "#fde68a", "#0f172a", "#0f766e", True), encoding="utf-8")

    # 3. Listening scene illustrations
    two_people = lambda bg, s1, s2: f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 320" width="480" height="320">
  <rect width="480" height="320" rx="16" fill="{bg}"/>
  <rect x="40" y="36" width="400" height="170" rx="12" fill="#ffffff" opacity="0.7"/>
  <circle cx="165" cy="145" r="36" fill="#fde68a"/>
  <path d="M105 265 C115 205 215 205 225 265 Z" fill="{s1}"/>
  <path d="M129 140 C129 102 201 102 201 140 C190 120 140 120 129 140 Z" fill="#451a03"/>
  <circle cx="315" cy="145" r="36" fill="#fed7aa"/>
  <path d="M255 265 C265 205 365 205 375 265 Z" fill="{s2}"/>
  <path d="M279 138 C279 104 351 104 351 138 C340 124 290 124 279 138 Z" fill="#1c1917"/>
</svg>'''
    (img_dir / "listening" / "two-people-1.svg").write_text(two_people("#eff6ff", "#2563eb", "#0d9488"), encoding="utf-8")
    (img_dir / "listening" / "two-people-2.svg").write_text(two_people("#f0fdf4", "#7c3aed", "#0284c7"), encoding="utf-8")

    ann_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 320" width="480" height="320">
  <rect width="480" height="320" rx="16" fill="#f8fafc"/>
  <rect x="80" y="40" width="320" height="220" rx="16" fill="#e2e8f0"/>
  <circle cx="240" cy="128" r="42" fill="#fed7aa"/>
  <path d="M168 260 C180 194 300 194 312 260 Z" fill="#0f3d68"/>
  <path d="M198 124 C198 84 282 84 282 124 C268 104 212 104 198 124 Z" fill="#334155"/>
  <rect x="206" y="216" width="68" height="44" rx="6" fill="#1e293b"/>
  <circle cx="240" cy="238" r="8" fill="#38bdf8"/>
</svg>'''
    (img_dir / "listening" / "campus-announcement.svg").write_text(ann_svg, encoding="utf-8")

    lecture_svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 320" width="480" height="320">
  <rect width="480" height="320" rx="16" fill="#ecfeff"/>
  <rect x="44" y="34" width="392" height="178" rx="8" fill="#0f766e" stroke="#78350f" stroke-width="8"/>
  <line x1="80" y1="84" x2="250" y2="84" stroke="#ccfbf1" stroke-width="4" stroke-linecap="round"/>
  <line x1="80" y1="112" x2="210" y2="112" stroke="#99f6e4" stroke-width="3" stroke-linecap="round"/>
  <line x1="80" y1="140" x2="230" y2="140" stroke="#99f6e4" stroke-width="3" stroke-linecap="round"/>
  <circle cx="345" cy="155" r="32" fill="#fde68a"/>
  <path d="M292 276 C302 216 388 216 398 276 Z" fill="#1e3a8a"/>
  <path d="M313 150 C313 118 377 118 377 150 Z" fill="#64748b"/>
</svg>'''
    (img_dir / "listening" / "lecture-hall.svg").write_text(lecture_svg, encoding="utf-8")
    print("Generated all SVG visual assets.")


def export_audio_manifest():
    manifest = []
    audio_root = ROOT / "frontend" / "public"

    l = TEST_1_DATA["listening"]
    for mod in [l["modules"][0], l["module2Hard"], l["module2Easy"]]:
        for cr in mod["chooseResponse"]:
            manifest.append({
                "path": str(audio_root / cr["audio"].lstrip("/")),
                "segments": [{"gender": cr.get("speakerGender", "female"), "text": cr["transcript"]}],
            })
        for conv in mod["conversations"]:
            manifest.append({
                "path": str(audio_root / conv["audio"].lstrip("/")),
                "segments": [{"gender": g, "text": t} for g, t in conv["dialogue"]],
            })
        for ann in mod["announcements"]:
            manifest.append({
                "path": str(audio_root / ann["audio"].lstrip("/")),
                "segments": [{"gender": ann.get("speakerGender", "female"), "text": ann["transcript"]}],
            })
        for talk in mod["academicTalks"]:
            manifest.append({
                "path": str(audio_root / talk["audio"].lstrip("/")),
                "segments": [{"gender": talk.get("speakerGender", "male"), "text": talk["transcript"]}],
            })

    s = TEST_1_DATA["speaking"]
    for lr in s["listenAndRepeat"]:
        manifest.append({
            "path": str(audio_root / lr["audioSrc"].lstrip("/")),
            "segments": [{"gender": "female", "text": lr["sentence"]}],
        })
    manifest.append({
        "path": str(audio_root / s["interview"]["scenarioAudio"].lstrip("/")),
        "segments": [{"gender": "male", "text": s["interview"]["scenario"]}],
    })
    for iq in s["interview"]["questions"]:
        manifest.append({
            "path": str(audio_root / iq["audioSrc"].lstrip("/")),
            "segments": [{"gender": "female", "text": iq["prompt"]}],
        })

    out = ROOT / "scripts" / "audio_manifest.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Exported {len(manifest)} audio items to {out}")


if __name__ == "__main__":
    verify_bank()
    write_svgs()
    export_audio_manifest()
