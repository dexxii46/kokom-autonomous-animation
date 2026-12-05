# 001 — Formula RIZAL: Tidur Berkualiti (versi Kokom)

Language: Malay · Duration: 56 s · Format: 1080x1920, 30 fps · Character: Design A flat 3D stickman
Setting: one simple 3D bedroom (bed, bedside lamp, small table), soft night lighting.

| # | Time | Narration (BM) | On-screen caption | Action / visuals |
|---|------|----------------|-------------------|------------------|
| 1 | 0–3 s **HOOK** | "Pernah tak, dah tidur cukup lapan jam… tapi bangun rasa macam tak tidur langsung?" | Tidur **8 jam**, tapi bangun *penat?* | Stickman sits up in bed, slumps; battery icon drops to 20%. |
| 2 | 3–9 s | "Sebenarnya, yang penting bukan berapa lama kita tidur… tapi apa yang kita buat sebelum tidur." | Bukan **berapa lama**… tapi **sebelum tidur** | Clock spins, then a thought cloud appears over his head. |
| 3 | 9–14 s | "Jom cuba Formula RIZAL, yang dikongsi oleh Dato' Dr Rizal." | Formula **RIZAL** | Five letter blocks R-I-Z-A-L drop in one by one. |
| 4 | 14–21 s | "R — Remove. Letak telefon jauh-jauh, dan tutup lampu." | **R** Remove · jauhkan **telefon**, tutup **lampu** | Puts phone on the table, switches the lamp off; room dims. Badge 1/5. |
| 5 | 21–28 s | "I — Inhalation. Tarik nafas perlahan-lahan melalui hidung… dan hembus." | **I** Inhalation · tarik nafas *perlahan* | Chest rises and falls slowly, soft air particles. Badge 2/5. |
| 6 | 28–34 s | "Z — Zikir. Tenangkan hati dan fikiran dengan berzikir." | **Z** Zikir · tenangkan **fikiran** | Sits calmly with prayer beads, eyes closed. Badge 3/5. |
| 7 | 34–40 s | "A — Ablution. Ambil wuduk sebelum tidur." | **A** Ablution · ambil **wuduk** | Water droplets around hands and face. Badge 4/5. |
| 8 | 40–46 s | "L — Lie. Baring mengiring ke sebelah kanan." | **L** Lie · mengiring ke **kanan** | Lies down on his right side; arrow "KANAN". Badge 5/5. |
| 9 | 46–52 s | "Kita selalu set alarm untuk bangun… tapi jarang sekali set alarm untuk tidur." | Alarm **bangun** ✓ · alarm **tidur?** | Two alarm clocks: one rings, the other shows a question mark. |
| 10 | 52–56 s **CTA** | "Tidur yang berkualiti bermula sebelum mata terpejam. Komen 'TIDUR' untuk lebih banyak tips!" | Komen **TIDUR** | Stickman waves from bed, speech bubble "TIDUR". |

## Assets
- **Decision (5 Dec 2026):** Gemini image generation is unavailable on the free tier, so the bedroom is built as a free
  procedural 3D set in Blender (`blender/bedroom_set.py`). Real geometry: every camera angle works.
- Gemini background: 1 bedroom background plate for all scenes (Phase 1 needs only this one image).
- Blender props to model later: bed, lamp, phone, prayer beads, alarm clocks, letter blocks.
- Voiceover: ElevenLabs cloned voice "Suara Aku" (`hkFe0NQxVRn7UQ6sL1FT`), Malay, ~620 characters (Phase 2).

## Phase 1 POC (5 seconds)
Scene 1 (hook) + start of scene 2, using the bedroom background.
Limitation: the current Blender POC only has a standing stickman with a small gesture; the wake-up
animation, props, captions and voice come in Phase 2.

Gemini scene prompt for the POC:
"A cozy, simple modern bedroom at night: a single bed with white sheets, a small bedside table with a lamp
and a phone, soft warm lamp light and cool moonlight from a window, clean uncluttered walls."
