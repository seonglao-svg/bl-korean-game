# Wave 1 Handoff — 《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*）Main Story Plot

> **Purpose:** Compact bootstrap guide for continuing M2–M5 in a **fresh chat window** without re-reading prior chat history or spawning token-heavy `/teamwork` swarms.

---

## 1. What Is Already Completed & Committed on This Branch (`feat/story-plot-m1`)

| File | Size | Status | Notes |
|---|---:|---|---|
| `rooftop_words_plot/manuscript/00_world_bible_and_systems.md` | 810 lines / 143 KB | **M1 Draft + Iter-2 Fixes Complete** | SHA-256 `106220f34559eb55b11ffd4349105f4ba413336a12715d353a08d5b584ae8ce6`. All 8 Iteration-1 blocking defects (Hook A causality, `46/14` Classic Yonsei arithmetic, `T06` spoiler removal, `T08` Doyun `해요체`, §4.4 speaker/register alignment, Korean grammar morphology, Taiwan TC lexical cleanup, §4.5 heading/TOC) + 4 advisory polishes fixed and verified via Python invariant script (`0` errors). Only the formal Iteration-2 verifier sign-off wave was halted by quota. |
| `rooftop_words_plot/tests/*.py` (`qa_parser.py`, `run_e2e_qa.py`, `test_tier1..4`) | 6 files / 4,987 lines | **194-Test Pure-Stdlib QA Suite Built** | Forensic auditor rated `CLEAN`. Passes `194/194` on compliant synthetic fixture & catches `20/20` negative mutations. One minor known bug in tests: some unguarded `self.doc.<dict>[key]` lookups raise `KeyError` (`ERROR`) instead of `AssertionError` (`FAIL`) when a section is missing (`require_act`/`require_chapter` migration needed). |
| `rooftop_words_plot/PROJECT.md` | 141 lines | **Locked Architecture & Contracts** | 15-feature inventory, 5 milestones, exact 5-block Beat & 4-LI Free-Time Slot schemas, 11-ending ID contract. |
| `rooftop_words_plot/TEST_INFRA.md` | 103 lines | **Locked 4-Tier QA Spec** | Tier 1 (features), Tier 2 (boundaries), Tier 3 (interactions), Tier 4 (playthrough scenarios). |
| `rooftop_words_plot/rooftop_words_blueprint.md` | 10.7 KB | **Authoritative v2.2 Blueprint** | Source game design spec (Hook A, 4 LIs, Player vs GM mode, dialogue-first learning, 11 endings, Yonsei 1–6 table). |

---

## 2. Locked Canon Quick-Reference (Zero Need to Re-Read Full Bible)

- **Title & Locations:** 《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*）｜厚岩洞（후암동）facing Namsan Seoul Tower｜境界別墅（경계빌라）｜境界屋塔房（경계의 옥탑방）｜1F 縫隙咖啡館（카페 틈）｜閣樓 百年書庫（백년서고）.
- **Protagonist:** Male 2nd-person POV「你」, pre-story bilingual 無所屬言靈師（무소속 언령사）; already reads Hangul (**no Hangul alphabet lessons**); memories & Korean sealed 3 months pre-story after *The Night of the Broken Clause*（《毀約之夜》）.
- **4 LIs & Locked Registers:**
  1. `minjun` — **河敏俊（하민준）**, `반말` (roommate, runaway Ward-Runner rescued by you).
  2. `doyun` — **徐道允（서도윤）**, `해요체` (1F café owner, Ledger Keeper who co-signed Emergency Sanctuary Seal & pays nightly midnight toll).
  3. `taehyun` — **姜泰賢（강태현）**, `하십시오체 & 높임말` (building owner / Contract Bureau Director who burned your arrest warrant & hid you on the rooftop; shifts to `반말` only at Act 6 emotional payoff).
  4. `yeonwoo` — **白延宇（백연우）**, `문어체 / 해라체` (attic century-bound scholar who staked his remaining 100 years to pull your soul across the threshold & co-signed the seal).
- **Structural Spine:** 6 Acts · 12 Yonsei Half-Books (`1-1`..`6-2`) · 24 Chapters · 20 Main Beats (`B01–B20`, `+1` to all 4 LIs = `+20` base) · 16 Free-Time Slots (`FT-01–FT-16`, `+10` to 1 chosen LI; `3+3+3+3+3+1`) · Ending threshold = `100` (`20 + 8×10`, **strict max 2 LIs simultaneously**).
- **11 Ending IDs (exact):**
  - Single (4): `single_minjun`, `single_doyun`, `single_taehyun`, `single_yeonwoo`
  - Double (6, alphabetical): `double_doyun_minjun`, `double_minjun_taehyun`, `double_minjun_yeonwoo`, `double_doyun_taehyun`, `double_doyun_yeonwoo`, `double_taehyun_yeonwoo`
  - No-LI (1): `none_found_family` (even-spread vs. near-miss variants + NG+)
  - Plus **Dignified Runner-Up Blessing** when a non-winning LI finishes `>= 70`.
- **Hard Invariants (checked automatically by `run_e2e_qa.py`):**
  1. Pure **Taiwan Traditional Chinese (繁體中文)** prose; **0 Simplified Chinese leaks**; natural Korean dialogues with `[[word]]` inline glosses.
  2. **無問號標記政策:** Zero occurrences of the forbidden parenthesized question-mark marker anywhere in the manuscript.
  3. **Player vs. GM Separation:** Never put affinity numbers, slot counts, or Yonsei/TOPIK labels inside `【速讀劇情摘要】` or `【Dialogue-First 演出劇本】`; keep all metadata inside `> [!NOTE] GM 製作註記（Player Mode 完全隱藏）`.
  4. **ASCII Video Cue IDs:** Every `.mp4` cue matches `^[a-z0-9_]+\.mp4$`; callback cues must differ from primary cues.
  5. **Flashback Spoiler Guard:** Acts 1–2 contain only `FB-M1..M4` (muffled, never mention `FB-C*`); Act 3 reveals `FB-C1` (Minjun) & `FB-C2` (Doyun); Act 4 reveals `FB-C3` (Taehyun, never mention `FB-C4`); Act 5 reveals `FB-C4` (Yeonwoo).

---

## 3. Token-Saving Reading Map for `00_world_bible_and_systems.md`

Do **not** load all 810 lines (~40k tokens) into every prompt. Read only the slices needed for your current milestone:

- **Always useful (~108 lines):** `L703–L810` (exact Beat & Free-Time Slot Markdown templates).
- **For M2 (Acts 1–2, `01_acts_1_2_daily_comedy.md`):** Read `L168–L266` (Cast & 4-Register Guardrails), `L374–L390` (Ch. 1–8 Yonsei 1–2 rows), `L410–L427` (BP5-01..12), `L501–L511` (`T01–T05`), `L606–L618` (`FB-M1..M4`), `L703–L810` (Templates).
- **For M3 (Acts 3–4, `02_acts_3_4_fantasy_pivot_and_intrigue.md`):** Read `L120–L158` (Pre-Story & Rules R1–R5), `L391–L398` (Ch. 9–16 Yonsei 3–4 rows), `L428–L439` (BP5-13..24), `L452–L470` (Act 4 `관용어` & Hanja roots), `L512–L515` (`T06–T09`), `L606–L618` (`FB-C1..C3`), `L703–L810`.
- **For M4 (Acts 5–6 & 11 Endings, `03_acts_5_6_climax_and_11_endings.md`):** Read `L120–L158` (Pre-Story & Rules R1–R5), `L399–L408` (Ch. 17–24 Yonsei 5–6 rows), `L440–L451` (BP5-25..33), `L471–L500` (Act 5 `속담` & Act 6 `사자성어`), `L516–L521` (`T10–T12`), `L606–L658` (`FB-C4` + 11 Endings + Standoff), `L703–L810`.

---

## 4. Remaining Work Checklist

1. **(Optional, small — ~10 min) E2E QA Guard Fix:** Add `require_act` / `require_chapter` and replace unguarded dict subscripts in `rooftop_words_plot/tests/test_tier1..4.py` so missing sections fail with `AssertionError` instead of `KeyError`.
2. **M2 — Write `rooftop_words_plot/manuscript/01_acts_1_2_daily_comedy.md`:** Acts 1–2, Chapters 1–8 (`1-1`..`2-2`), Main Beats `B01–B06`, Free-Time Slots `FT-01–FT-06` (24 evening scenes + 24 callback hooks), `FB-M1..M4`.
3. **M3 — Write `rooftop_words_plot/manuscript/02_acts_3_4_fantasy_pivot_and_intrigue.md`:** Acts 3–4, Chapters 9–16 (`3-1`..`4-2`), Main Beats `B07–B13`, Free-Time Slots `FT-07–FT-12` (24 scenes + 24 callback hooks), Frozen-Rain Pivot, `FB-C1..C3`.
4. **M4 — Write `rooftop_words_plot/manuscript/03_acts_5_6_climax_and_11_endings.md`:** Acts 5–6, Chapters 17–24 (`5-1`..`6-2`), Main Beats `B14–B20`, Free-Time Slots `FT-13–FT-16` (16 scenes + Pre-Dawn Callback Window), `FB-C4`, Four-Pillar Rewrite, Climax Standoff, all 11 Endings + Runner-Up Blessings + NG+.
5. **M5 — Assemble & Verify:** Write `rooftop_words_plot/scripts/assemble_master.py` to concatenate `00`..`03` into `rooftop_words_main_story_plot_zhTW.md`, run `python3 rooftop_words_plot/tests/run_e2e_qa.py --tier all --target <assembled_file>` until **194/194 PASS** (zero LLM verifier tokens needed!), then commit/push.
