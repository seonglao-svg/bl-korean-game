# E2E Test Infrastructure & 4-Tier QA Methodology (`TEST_INFRA.md`)

> **Project:** 《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*） — Main Story Plot & Yonsei 1–6 Production Bible  
> **Track Owner:** `sub_orch_e2e` (E2E Testing & QA Track)  
> **Approach:** Strictly **Opaque-Box, Requirement-Driven Verification** against `ORIGINAL_REQUEST.md`, `rooftop_words_blueprint.md` (v2.2), and `PROJECT.md § Interface Contracts`.

---

## 1. Test Runner & Runtime Architecture

- **Suite Directory:** `/home/antigravity/rooftop_words_plot/tests/`
- **Runtime:** Python 3 standard library only (zero third-party package dependencies; uses `unittest`, `re`, `argparse`, `json`, `pathlib`, `itertools`, `unicodedata`).
- **Standard CLI Command:**
  ```bash
  python3 /home/antigravity/rooftop_words_plot/tests/run_e2e_qa.py \
    --tier <1|2|3|4|all> \
    --target <path_to_master_md> \
    [--json-report <optional_report.json>] \
    [--verbose]
  ```
- **Exit Codes:**
  - `0`: All executed tests in the selected tier(s) PASSED (`0` failures, `0` errors).
  - `1`: One or more tests FAILED (detailed per-tier and per-test diagnostics printed to stdout/stderr).
  - `2`: Invalid CLI arguments or missing/unreadable `--target` file.
- **Target Coupling:** The runner passes `--target` to all test modules (via environment variable / runner loader config) so the exact same suite can validate:
  1. Synthetic compliant and negative fixtures during E2E suite self-verification, and
  2. The final assembled Traditional Chinese master plot deliverable at `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5db06b64-e82e-45db-8f9c-9e924c9efbcc/rooftop_words_main_story_plot_zhTW.md` during M5.

### Module Layout (`rooftop_words_plot/tests/`)
| File | Responsibility |
|---|---|
| `run_e2e_qa.py` | CLI entrypoint, tier selector (`1`, `2`, `3`, `4`, `all`), summary table & optional JSON report output. |
| `qa_parser.py` | Shared deterministic markdown parser (Acts, Chapters, Beats `B01–B20`, Free-Time Slots `FT-01–FT-16`, GM Note callouts, Flashbacks `FB-M1..M4`/`FB-C1..C4`, Endings, `.mp4` cues, `[[gloss]]` tokens), Taiwan Traditional vs. Simplified Chinese detector, and Affinity Economy combinatorial engine. |
| `test_tier1_features.py` | **Tier 1 — Feature Coverage:** `>= 5` test cases per feature across all 15 Feature Inventory items (`>= 75` tests). |
| `test_tier2_boundaries.py` | **Tier 2 — Boundary & Corner Cases:** `>= 5` test cases per feature across all 15 Feature Inventory items (`>= 75` tests). |
| `test_tier3_interactions.py` | **Tier 3 — Cross-Feature Interactions:** `>= 20` pairwise consistency & progression tests across features. |
| `test_tier4_scenarios.py` | **Tier 4 — Real-World Playthrough & Production-Readiness Scenarios:** `>= 10` end-to-end simulation & usability scenarios. |

---

## 2. 4-Tier Verification Methodology

### Tier 1 — Feature Coverage (`test_tier1_features.py`, ≥ 75 tests: ≥ 5 per 15 Features)
Validates presence, completeness, and canonical structure of every item in `PROJECT.md § Feature Inventory` (Features #1–#15):
- **F1 (Pre-Story & 5 Magic Rules):** Night of the Broken Clause causal web + all 5 *언령* / Threshold rules.
- **F2 (Canonical Cast, Visuals & Proper Nouns):** Title, `厚岩洞（후암동）`, `N서울타워`, `境界別墅（경계빌라）`, `縫隙咖啡館（카페 틈）`, `百年書庫（백년서고）`, all 4 LIs (Korean + Traditional Chinese + speech registers + Hook A backstories + CG motifs).
- **F3 (12-Volume Yonsei 1-1..6-2 & TOPIK 1–6 Spine):** All 6 Acts, all 12 Yonsei Half-Books (`1-1`..`6-2`), all 24 Chapters, all 33 explicit Blueprint §5 grammar/lexical checkpoints, TOPIK II Q51–53/54, `관용어`/`속담`/`사자성어`.
- **F4 (4-Register Progressive Scaffolding):** All 4 registers (`반말`, `해요체`, `하십시오체`/`높임말`, `문어체`/`해라체`) active across Acts 1–6 + Act 1–2 guardrails + Act 6 `말 놓기`.
- **F5 (Player vs. GM Separation & MiniMax H3 Schema):** Exact 5-Block Beat headings (`【速讀劇情摘要】`, `【Dialogue-First 演出劇本】`, `【關鍵韓語抉擇點】`, `> [!NOTE] GM 製作註記`), H3 presets (`warm`/`blush`/`shock`/`magic`/`idle`), `[[gloss]]` tokens, ASCII `.mp4` cues.
- **F6 (Scarcity Affinity Economy & Max-2 LI Cap):** 20 Shared Main Beats (`B01–B20`), 16 Free-Time Slots (`FT-01–FT-16`), `20 + 8×10 = 100` math, `+3/+7=+10` capped mistake redemption, Pre-Dawn Callback Window.
- **F7 (Acts 1–2 Daily Comedy):** Chapters 1–8 (`B01–B06`, `FT-01–FT-06`), move-in comedy, ramyeon/café shifts, Taehyun accidental `반말`, clinic/Ward Office clues, indirect quote relay.
- **F8 (Organic Muffled Flashbacks):** `FB-M1..M4` present in Acts 1–2 with canonical trigger objects and muffled Korean whispers; `FB-C1..C4` present in Acts 3–5.
- **F9 (Dialogue-First Loop & Mistake Recycling):** Multi-turn Korean dialogue + `[[gloss]]` + Pass/Mistake branching + brand-new Callback Scene hooks (`cb_main_*`, `cb_<01-16>_<li_id>_*`).
- **F10 (Act 3 Fantasy Pivot & Reminiscence):** Chapters 9–12 (`B07–B10`, `FT-07–FT-09`), frozen-rain pivot, `-다니요?`/`-단 말이에요?`/`-는다면서요?`, `-더라`/`-곤 하다`/`-다가도`, `곤란할 것 같은데요`, Minjun & Doyun unmuffled reveals.
- **F11 (Act 4 Bureau/Guild Intrigue & Idioms):** Chapters 13–16 (`B11–B13`, `FT-10–FT-12`), Bureau Audit & Ward Guild hunt, Seoul anomaly media/omen lore, Taehyun burned-warrant reveal, `-는 바람에`, `-(으)ㄹ 뿐만 아니라`, `-는 척하다`, `-는 셈이다`, `관용어`.
- **F12 (Act 5 Crisis, Sealed Ledger & Q51–53):** Chapters 17–20 (`B14–B17`, `FT-13–FT-15`), Doyun toll collapse, Yeonwoo `-ㄴ다/는다` Sealed Ledger & 100-year stake, `-기 마련이다`, `-(으)ㄹ 뿐이다`, `속담`, TOPIK Q51–53 formal declarations.
- **F13 (Act 6 Climax, Four-Pillar Rewrite & Standoff):** Chapters 21–23 (`B18–B20`, `FT-16`), Dawn Siege & Tribunal debate, `사자성어`, `-건만`, `-(으)ㄹ 따름이다`, `-(으)ㄹ지라도`, `-(으)ㅁ으로써`, 6-pair Climax Standoff (`진퇴양난`).
- **F14 (All 11 Endings, Runner-Up Blessings & NG+):** Chapter 24 containing all 11 canonical Ending IDs (`single_*` × 4, `double_*` × 6, `none_found_family` × 1), dual No-LI variants, Runner-Up Blessing (`>= 70`), Gallery & NG+.
- **F15 (Master Assembly & Speed-Proofread Structure):** Unified document metadata, navigable TOC, consistent heading hierarchy, Traditional Chinese prose readability, production checklists.

### Tier 2 — Boundary & Corner Cases (`test_tier2_boundaries.py`, ≥ 75 tests: ≥ 5 per 15 Features)
Tests strict invariants, negative constraints, zero-tolerance filters, and edge boundaries:
- **Zero Forbidden `(?)` Policy:** Strictly `0` occurrences of the 3-character string `(` + `?` + `)` anywhere in the document (including GM notes and policy descriptions).
- **Zero Simplified Chinese Character Leaks:** High-precision Taiwan Traditional vs. Simplified Chinese audit on Chinese prose segments, excluding Korean Hangul/Hanja citations and validated against false positives on legitimate Traditional Chinese characters (e.g., `台`/`臺`, `裏`/`裡`, `著`/`着` policy carefully scoped to strictly-Simplified-only Unicode codepoints like `简`, `体`, `这`, `说`, `们`, `为`, `进`, `国`, `语`, `韩`, `门`, `开`, `关`, `时`, `间`, `觉`, `现`, `实`, `发`, `后` in non-Hanja context? Wait: `后` IS valid Traditional in 皇后/天后, so the SC detector MUST strictly use an unambiguous Simplified-only codepoint set whose glyphs are NEVER valid Taiwan Traditional Chinese!).
- **Combinatorial Math Invariants:** Exact counts (`6` Acts, `12` half-books, `24` chapters, `20` beats `B01–B20` with no gaps/duplicates, `16` Free-Time slots `FT-01–FT-16` with no gaps/duplicates, `64` LI options, `64` FT callbacks), exact `0/969` triple-LI `>= 100` combinations under integer compositions of `16` across `4` LIs, `+3/+7=+10` hard ceiling, Act-level beat/slot distribution (`3/3/4/3/4/3` beats; `3/3/3/3/3/1` slots).
- **Strict ASCII Video Cue Regex & Uniqueness:** Every `.mp4` token matches `^[a-z0-9_]+\.mp4$`; no uppercase, spaces, hyphens, or non-ASCII characters; no duplicate cue IDs reused across distinct beats/slots/callbacks.
- **Zero Placeholders, Stubs & Non-Canon Bleed:** Zero occurrences of `TODO`, `TBD`, `FIXME`, `待補`, `待寫`, `略去`, `（略）`, `車銀宇`, `Love in Seoul`, or truncated placeholder sections.
- **Beginner Guardrail Boundaries (Acts 1–2):** Zero Hangul alphabet/consonant-vowel decoding lessons in Act 1; Act 5–6 literary grammar (`-건만`, `-(으)ㄹ 따름이다`, `사자성어`) NOT assigned as active player test targets in Acts 1–2.
- **Player vs. GM Boundary:** Numeric HUD/affinity deltas (`+10`, `+3`, `+7`, `remainingPts`, `Affinity`) and MiniMax H3 presets stay strictly inside GM Note callouts or system spec tables, NEVER leaking into `【速讀劇情摘要】` or Player-facing `【Dialogue-First 演出劇本】` lines.

### Tier 3 — Cross-Feature Interactions (`test_tier3_interactions.py`, ≥ 20 tests)
Validates pairwise contracts between features:
- Every Muffled Flashback (`FB-M1..M4`) in Acts 1–2 links 1-to-1 to its Unmuffled Payoff (`FB-C1..C4`) in Acts 3–5 with consistent LI ID and trigger motif.
- Every Free-Time Slot (`FT-01..FT-16`) includes all 4 LIs with distinct evening hooks, Korean dialogue, pivotal prompts, and distinct `cb_<NN>_<li_id>_*.mp4` Callback Hooks (no reusing the same scene/cue).
- Every Main Beat (`B01..B20`) enforces Dialogue-First ordering: `【速讀劇情摘要】` → `【Dialogue-First 演出劇本】` (with authentic Hangul + `[[gloss]]`) → `【關鍵韓語抉擇點】` → `> [!NOTE] GM 製作註記` (strictly isolated).
- Tone Pivot & Grammar Progression: Acts 1–2 maintain slice-of-life comedy; Act 3 introduces frozen rain & `-다니요?`/`-더라`/`-곤 하다`; Act 4 escalates with Bureau/Guild + `관용어`; Act 5 deploys `-ㄴ다/는다` + `속담` + TOPIK Q51–53; Act 6 integrates `사자성어` + Taehyun's `말 놓기` + 6-pair Climax Standoff connected to all 6 `double_*` endings.
- Shared Base cumulative counter consistency across `B01` (`1/20`) through `B20` (`20/20`).

### Tier 4 — Playthrough & Production-Readiness Scenarios (`test_tier4_scenarios.py`, ≥ 10 scenarios)
Simulates full end-to-end player journeys directly against the parsed document structure:
1. Single-LI Path: `single_minjun` (8+ slots Minjun, <8 others)
2. Single-LI Path: `single_doyun`
3. Single-LI Path: `single_taehyun` (verifying `말 놓기` transition & Act 6 payoff)
4. Single-LI Path: `single_yeonwoo`
5. Double-LI Path (`8/8/0/0` + mistake-callback redemption `+3/+7`): `double_doyun_minjun`
6. Double-LI Path: `double_minjun_taehyun` & `double_minjun_yeonwoo`
7. Double-LI Path: `double_doyun_taehyun` & `double_doyun_yeonwoo`
8. Double-LI Path: `double_taehyun_yeonwoo` (all 6 standoff pairs verified!)
9. No-LI Even-Spread Path (`4/4/4/4` → `60/60/60/60` → `none_found_family` even-spread variant + NG+)
10. No-LI Near-Miss Path (`7/7/2/0` → `90/90/40/20` → `none_found_family` near-miss variant)
11. High Runner-Up Single-LI Path (`8/6/2/0` → `100/80/40/20` → Single-LI + Runner-Up Blessing `>= 70`)
12. Mistake-Farming Anti-Exploit Scenario (`8/7/1/0` with intentional mistakes across callbacks cannot breach `+10/slot` cap or trigger triple-LI)
13. Speed-Proofread Structural Usability & Cutscene Production Readiness (TOC navigation, every chapter has 繁中 summary + Korean dialogue + GM spec + valid `.mp4` cues).

---

## 3. Self-Test & Fixture Verification Protocol

Before `TEST_READY.md` is published, the E2E suite MUST be verified against:
1. **Compliant Synthetic Master Fixture:** A complete minimal-but-contract-conforming synthetic markdown document constructed inside a temporary directory (`mktemp -d -- "${TMPDIR:-/tmp}/teamwork_probe.XXXXXX"`). All Tiers 1–4 MUST PASS 100% (`exit code 0`), proving zero false positives on valid Taiwan Traditional Chinese, Korean Hangul/glosses, and interface contracts.
2. **Negative / Broken Fixtures (Mutation Suite):** Deliberately injected defects (e.g., 1 forbidden `(?)`, 1 Simplified Chinese character leak like `简体`/`这`, missing `B15`, duplicate `FT-08`, non-ASCII `.mp4` cue, missing LI in `FT-04`, missing `double_taehyun_yeonwoo`, `TODO` stub, `車銀宇` bleed, Act 6 `-건만` dropped into Act 1 player choice, broken `FB-M2`/`FB-C2` link, HUD leak in Player summary) MUST each trigger the exact expected test failure (`exit code 1`).
3. **Cleanup:** All temporary fixture directories MUST be deleted before reporting so the working tree remains spotless.
