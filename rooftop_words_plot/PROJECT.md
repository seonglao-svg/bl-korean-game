# Project: 옥탑방의 말 / Rooftop Words — Main Story Plot & Yonsei 1–6 Production Bible

> **Authoritative Inputs:**
> - `/home/antigravity/.agents/teamwork/ORIGINAL_REQUEST.md` (verbatim user request)
> - `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5db06b64-e82e-45db-8f9c-9e924c9efbcc/rooftop_words_blueprint.md` (v2.2 Blueprint)
> - Survey Reports: `spec_miner_survey_1/handoff.md` (Yonsei 1–6 / TOPIK 1–6), `explorer_survey_2/handoff.md` (Prototype & Visual Continuity), `explorer_survey_3/handoff.md` (Narrative Architecture, Economy Math & 11 Endings)

---

## Architecture

### Core Concept & Deliverable Purpose
Produce a **comprehensive, production-ready main story plot** for **《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*）** — a BL modern urban-fantasy Korean learning game for learners who already read/pronounce Hangul, progressing across **TOPIK 1 → TOPIK 6** explicitly paired with **Classic Yonsei University Korean Books 1–6 (*연세 한국어 1-1 ~ 6-2*, cross-referenced with *새 연세한국어*)**.

- **Language & Dual Usability:** Narrative written in **Taiwan-standard Traditional Chinese (繁體中文)** for the user's speed proofread, with Korean character names, canonical lore terms, natural multi-turn Korean dialogues (using `[[word]]` inline gloss tokens), and boxed **`> [!NOTE] GM 製作註記（Player Mode 完全隱藏）`** production blocks so game developers, cutscene directors (MiniMax H3 + ElevenLabs), and writers can use the document directly for production.
- **Canonical Proper Names (Locked for Cross-Act Continuity):**
  - **Title:** 《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*）
  - **Neighborhood:** **厚岩洞（후암동）** — Namsan western-slope hillside neighborhood facing **Namsan Seoul Tower (N서울타워)**, matching `seoul_rooftop_bg_1797895200423.jpg`.
  - **Building:** **境界別墅（경계빌라）** — weathered 4-story brick building with elevator, stairwell, 1F café, attic annex, and rooftop studio (**境界屋塔房 / 경계의 옥탑방**).
  - **Doyun's 1F Café:** **縫隙咖啡館（카페 틈）** — warm tungsten wood-beam café (`doyun_base_1797913488512.jpg`).
  - **Yeonwoo's Attic Antique Study:** **百年書庫（백년서고）** — twin-skylight timber attic with brass oil lantern (`yeonwoo_base_1797913479516.jpg`).
  - **Protagonist:** Male second-person POV **「你」** (`너` / `당신` / `[이름] 씨` / `너·그대`), no forced fixed name; pre-story bilingual **無所屬言靈師（무소속 언령사）**.
  - **4 Love Interests (Locked Names, Visuals, Registers & Hook A Backstories):**
    1. **河敏俊（하민준 / Ha Minjun）** — Same-age roommate (`동갑`), **반말** (Casual); cream & amber knit hoodie; runaway **Ward-Runner (結界奔走者 / 결계 주자)** rescued by protagonist from the **Ward Guild (結界公會 / 결계 길드)**.
    2. **徐道允（서도윤 / Seo Doyun）** — 1F café owner (`형`), **해요체** (Polite everyday); linen shirt & forest-teal barista apron; **Ledger Keeper (守帳人 / 장부지기)** who drafted & co-signed the **Emergency Sanctuary Seal (緊急封印契約 / 긴급 봉인 계약서)** and pays the daily midnight concealment toll.
    3. **姜泰賢（강태현 / Kang Taehyun）** — Building owner / **Contract Bureau Director (契約局長 / 계약국 대표님)**, **하십시오체 & 높임말** (Formal / Honorific); silver-wire rectangular glasses & charcoal-navy suit; sent to arrest protagonist, **burned the arrest dossier** (scorching his silver cufflink), and bought the building to hide them.
    4. **白延宇（백연우 / Baek Yeonwoo）** — Attic antiquarian (`미스터리`), **문어체 / 해라체** (Literary / Written); silvery-ash hair, charcoal modernized Hanbok wrap coat (`매듭 단추`), brass oil lantern; **century-bound scholar** who staked his remaining 100 years to pull protagonist's fading soul across the threshold.

### Structural Spine: 6 Acts · 12 Yonsei Half-Books · 24 Chapters · 20 Main Beats · 16 Free-Time Slots · 11 Endings
- **24 Chapters** (4 Chapters per Act; 2 Chapters per Yonsei Half-Book `1-1` through `6-2`).
- **20 Shared Main Story Beats (`B01–B20`):** `+1` base Affinity to **all 4 LIs** per beat (`+20` per LI = `80` total). Distribution: Act 1 (`B01–B03`, `+3`), Act 2 (`B04–B06`, `+3`), Act 3 (`B07–B10`, `+4`), Act 4 (`B11–B13`, `+3`), Act 5 (`B14–B17`, `+4`), Act 6 (`B18–B20`, `+3`, completing before `resolveFinale()`). Main Story mistakes log pedagogical callbacks (`remainingPts: 0`) and never deduct from the `+20` base.
- **16 Choosable Free-Time Slots (`FT-01–FT-16`):** `+10` Affinity to 1 chosen LI per slot (`160` distributable). Distribution: Act 1 (`FT-01–03`), Act 2 (`FT-04–06`), Act 3 (`FT-07–09`), Act 4 (`FT-10–12`), Act 5 (`FT-13–15`), Act 6 Ch. 21 (`FT-16` "Eve of the Rewrite" + Pre-Dawn Callback Window before Ch. 22 Siege). Each slot defines **all 4 LI options** (`64` evening hangout beats + `64` distinct brand-new Callback Scene hooks).
- **Strict Max-2 LI Cap Math:** Ending eligibility threshold = **`100`** (`20` base + `8 × 10` slots). `16 ÷ 8 = 2` → **at most 2 LIs** can simultaneously hit `100` (`0/969` triple-LI runs). Mistake-recycling awards `+3` immediate + `+7` capped redemption in a brand-new Callback Scene (`+10` hard ceiling per slot; Capped Scaffolded Re-Queue allows 1 scaffolded retry on callback miss without exceeding `+10`).

---

## Feature Inventory

Every feature discovered across all 3 Step 0 Survey reports is assigned to a milestone (none unassigned):

| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | **Unified Pre-Story (*The Night of the Broken Clause*) & 5 Magic Rules** | Interlocks all 4 LIs into one causal pre-story crisis + 5 airtight *언령* / Threshold rules (Resonance Alignment, Four-Register Contract Pillars, Soul-Vessel Korean-Only Rule, Threshold Concealment & Act 3 Spike, Breaking vs. Rewriting). | M1 | `explorer_survey_3` |
| 2 | **Canonical Cast, Visual Continuity & Proper-Noun Glossary** | Locks all 4 LIs (names, Hanja/繁體中文, CG visual motifs, Hook A backstories), Namsan-facing `후암동` rooftop/café/attic proper names, and Taiwan 繁體中文 glossary (zero Simplified Chinese; excludes non-canon legacy K-pop `index.html`). | M1 | `explorer_survey_2`, `explorer_survey_3` |
| 3 | **12-Volume Yonsei 1-1..6-2 & TOPIK 1–6 Master Curriculum Spine** | Maps all 60 units of Classic *연세 한국어 1–6* (cross-referenced with *새 연세한국어*), all 33 Blueprint §5 checkpoints, NIKL 10,635-word bands, TOPIK II Q51–54 writing targets, and curated `관용어` / `속담` / `사자성어` + Mistake Queue error trap bank. | M1 (spec), M2–M4 (active beats) | `spec_miner_survey_1` |
| 4 | **4-Register Progressive Scaffolding Matrix** | Keeps all 4 registers active across Acts 1–6 with Beginner Guardrails in Acts 1–2 (Mirror Rule for Minjun, Micro-Epigram Rule for Yeonwoo, Dual-Echo Rule) escalating to full code-switching & Taehyun's Act 6 *말 놓기* payoff. | M1 (spec), M2–M4 (execution) | `spec_miner_survey_1`, `explorer_survey_2` |
| 5 | **Player Mode vs. Game Master Mode Separation & MiniMax H3 Cutscene Schema** | Clean speed-proofread Traditional Chinese prose (Player experience: zero numbers/HUD/Yonsei pills) paired with boxed `> [!NOTE] GM 製作註記` blocks containing ASCII Video Cue IDs (`[a-z0-9_]+.mp4`), MiniMax H3 presets (`warm`/`blush`/`shock`/`magic`/`idle`), `[[gloss]]` tokens, and state flags. | M1 (schema), M2–M4 (beats), M5 (assembly) | `explorer_survey_2`, `explorer_survey_3` |
| 6 | **Scarcity-Driven Affinity Economy & Strict Max-2 LI Cap** | `+20` Shared Base (`B01–B20`) + `16` Choosable Free-Time Slots (`FT-01–FT-16`, `+10` each) + `100` Ending Threshold; Capped Scaffolded Re-Queue (`+3` + `+7` = `+10` max); Pre-Dawn Callback Window; diegetic Act 1 scarcity foreshadowing. | M1 (spec), M2–M4 (slots), M5 (audit) | `explorer_survey_2`, `explorer_survey_3`, `spec_miner_survey_1` |
| 7 | **Acts 1–2 Pure Daily-Life Comedy & Beginner Korean (Yonsei 1–2 / TOPIK 1–2)** | Chapters 1–8 (`B01–B06`, `FT-01–FT-06`): no Hangul alphabet lessons; move-in chaos, ramyeon/café shifts, Taehyun accidental `반말` horror, neighborhood errands, clinic ("zero head trauma" clue), Ward Office missing ID, indirect quote relay (`-다고/라고/자고 하다`). | M2 | `ORIGINAL_REQUEST`, `spec_miner_survey_1`, `explorer_survey_3` |
| 8 | **Organic Muffled Memory Flashbacks (Zero `(?)` Policy)** | Strictly ZERO `(?)` labels anywhere. 4 physical Act 1–2 object triggers (Minjun's ward-tag keychain/scar, Doyun's gold-repaired cracked mug, Taehyun's scorched silver cufflink, Yeonwoo's rain on attic glass/talisman) firing brief muffled Korean whispers without breaking daily comedy. | M2 (triggers), M3–M4 (clear payoffs) | `ORIGINAL_REQUEST`, `explorer_survey_2`, `explorer_survey_3` |
| 9 | **Dialogue-First Learning Loop & Non-Blocking Mistake Recycling** | Every Main Beat and Free-Time Slot models target Yonsei grammar via 2–5 turns of natural Korean dialogue (`[[gloss]]` + 繁中) before a pivotal diegetic Korean choice + branching pass/mistake reactions + brand-new future Callback Scene (`+3` → `+7` capped). | M2, M3, M4 | `ORIGINAL_REQUEST`, `explorer_survey_2`, `spec_miner_survey_1` |
| 10 | **Act 3 Urban-Fantasy Pivot & Unmuffled Reminiscence (Yonsei 3 / TOPIK 3)** | Chapters 9–12 (`B07–B10`, `FT-07–FT-09`): stormy night rain freezes mid-air when protagonist confronts LIs (`-다니요?!`, `-단 말이에요?`, `-는다면서요?`); *언령* & *경계의 옥탑방* unveiled; Minjun & Doyun unmuffled flashbacks powered by `-더라`, `-곤 하다`, `-다가도`; polite boundary hedging (`곤란할 것 같은데요`). | M3 | `ORIGINAL_REQUEST`, `spec_miner_survey_1`, `explorer_survey_3` |
| 11 | **Act 4 Bureau/Guild Intrigue, Idioms & Persuasion (Yonsei 4 / TOPIK 4)** | Chapters 13–16 (`B11–B13`, `FT-10–FT-12`): Resonance Spike triggers Contract Bureau Audit & Ward Guild hunt; Seoul anomaly news articles, Unit 7 `미신` omen/dream lore, Taehyun's unmuffled burned-warrant reveal (`-는 바람에`, `-(으)ㄹ 뿐만 아니라`, `-는 척하다`, `-는 셈이다`, `관용어`, Sino-Korean roots). | M3 | `spec_miner_survey_1`, `explorer_survey_3` |
| 12 | **Act 5 Crisis, Sealed Ledger & TOPIK II Q51–53 Confessions (Yonsei 5 / TOPIK 5)** | Chapters 17–20 (`B14–B17`, `FT-13–FT-15`): Doyun collapses from daily toll; Yeonwoo opens the `-ㄴ다/는다` Sealed Ledger unveiling the full Night of the Broken Clause & his 100-year soul stake; TOPIK Q51–53 formal petitions (`-기 마련이다`, `-(으)ㄹ 뿐이다`), `속담` (`말이 씨가 된다` etc.), and high-stakes confessions. | M4 | `spec_miner_survey_1`, `explorer_survey_3` |
| 13 | **Act 6 Climax, Four-Pillar Contract Rewrite & Climax Standoff (Yonsei 6 / TOPIK 6)** | Chapters 21–23 (`B18–B20`, `FT-16` Eve of Rewrite + Pre-Dawn Callback Window): Dawn Bureau/Guild Siege & High Tribunal debate (`사자성어`, `-건만`, `-(으)ㄹ 따름이다`, `-(으)ㄹ지라도`, `-(으)ㅁ으로써`, full 4-register code-switching), followed by the Act 6 Climax Standoff (`진퇴양난`) whenever 2 LIs reach `100`. | M4 | `spec_miner_survey_1`, `explorer_survey_3` |
| 14 | **All 11 Unlockable Endings, Runner-Up Blessings & NG+** | Chapter 24: 4 Single-LI endings (incl. Taehyun's `하십시오체 → 반말` breakthrough), 6 distinct Double-LI Triad endings (`double_doyun_minjun`, `double_minjun_taehyun`, `double_minjun_yeonwoo`, `double_doyun_taehyun`, `double_doyun_yeonwoo`, `double_taehyun_yeonwoo`), 1 dual-variant No-LI Found-Family ending (even spread vs. near-miss), Dignified Runner-Up Blessing (`>= 70`), and 11-Ending Gallery + New Game+ preserving TOPIK mastery. | M4 | `ORIGINAL_REQUEST`, `explorer_survey_2`, `explorer_survey_3` |
| 15 | **Master Speed-Proofread Assembly, Opaque-Box E2E QA (Tiers 1–4) & Tier 5 Hardening** | Assembles M1–M4 into one seamless Traditional Chinese deliverable in the Artifact Directory; passes 100% of E2E Verification Suite (Tiers 1–4) and Tier-5 white-box adversarial literary/Korean/continuity hardening. | M5 (+ E2E Track) | `ORIGINAL_REQUEST`, `explorer_survey_3` |

---

## Milestones

| # | Name | Scope | Dependencies | Status |
|---|------|-------|--------------|--------|
| **E2E** | **E2E Testing & QA Track** (`sub_orch_e2e_r2`) | Opaque-box requirement-driven verification suite under `rooftop_words_plot/tests/` + `TEST_INFRA.md` + `TEST_READY.md` (Tiers 1–4: automated Python invariant checks + structured compliance suite covering all 15 Feature Inventory items). | none (parallel with M1) | `IN_PROGRESS` (`e4ad624f4596c8fdfffbff335b9ee339`) |
| **M1** | **World Bible, Pre-Story & System Spec** (`sub_orch_m1_r2`) | Author `rooftop_words_plot/manuscript/00_world_bible_and_systems.md`: unified pre-story, 5 magic rules, canonical cast/glossary/locations, 12-volume Yonsei 1–6 master curriculum & idiom/proverb/사자성어 bank, 20-beat + 16-slot economy & mistake-recycling spec, Video Cue ID & 5-Block Beat Template. | none | `IN_PROGRESS` (`252cc33d62172c5ec7825b8240cd02ce`) |
| **M2** | **Acts 1–2 Script: Daily Comedy** (`sub_orch_m2`) | Author `rooftop_words_plot/manuscript/01_acts_1_2_daily_comedy.md`: Acts 1–2 (Yonsei 1-1..2-2 / TOPIK 1–2), Chapters 1–8, Main Beats `B01–B06`, Free-Time Slots `FT-01–FT-06` (24 scenes + callbacks), all 4 Muffled Memory Flashback triggers (`0` `(?)`), Beginner Register Guardrails. | M1 | `PLANNED` |
| **M3** | **Acts 3–4 Script: Fantasy Pivot & Intrigue** (`sub_orch_m3`) | Author `rooftop_words_plot/manuscript/02_acts_3_4_fantasy_pivot_and_intrigue.md`: Acts 3–4 (Yonsei 3-1..4-2 / TOPIK 3–4), Chapters 9–16, Main Beats `B07–B13`, Free-Time Slots `FT-07–FT-12` (24 scenes + callbacks), Frozen-Rain Pivot, Unmuffled Flashbacks (Minjun, Doyun, Taehyun), Bureau/Guild intrigue & `관용어`. | M1 | `PLANNED` |
| **M4** | **Acts 5–6 Script & All 11 Endings** (`sub_orch_m4`) | Author `rooftop_words_plot/manuscript/03_acts_5_6_climax_and_11_endings.md`: Acts 5–6 (Yonsei 5-1..6-2 / TOPIK 5–6), Chapters 17–24, Main Beats `B14–B20`, Free-Time Slots `FT-13–FT-16` (16 scenes + Pre-Dawn Callback Window), Yeonwoo's Unmuffled 100-year reveal, Four-Pillar Rewrite, Climax Standoff, all 11 Endings + Runner-Up Blessings + NG+. | M1 | `PLANNED` |
| **M5** | **Final Milestone: Assembly, E2E Pass (T1–T4) & Tier 5 Hardening** (`sub_orch_m5`) | Assemble unified deliverable at `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5db06b64-e82e-45db-8f9c-9e924c9efbcc/rooftop_words_main_story_plot_zhTW.md`, run Tiers 1–4 E2E suite to 100% pass, then run Tier 5 white-box adversarial coverage & literary/Korean hardening. | M1, M2, M3, M4, E2E (`TEST_READY.md`) | `PLANNED` |

---

## Interface Contracts

### 1. Standardized 5-Block Main Beat Template (M1 ↔ M2, M3, M4 ↔ M5 & E2E)
Every Main Story Beat (`B01` through `B20`) across M2–M4 MUST use these exact section headings so both speed-proofreaders and automated E2E QA parsers can verify them deterministically:
- `### Beat B<NN>｜<繁體中文場景標題>` (where `<NN>` is `01`–`20`, nested under `## Act <1-6>` and `### 第 <N> 章｜<標題>（연세 한국어 <X-Y> · TOPIK <X>）`)
- `#### 【速讀劇情摘要】` — 2–4 crisp Traditional Chinese bullets for rapid story proofreading (Player perspective; zero numbers/HUD).
- `#### 【Dialogue-First 演出劇本】` — 3–5 multi-turn Korean lines modeling the beat's target Yonsei grammar & speech registers, formatted with speaker (`하민준/서도윤/강태현/백연우`), register tag, `[[word]]` inline gloss tokens, 繁體中文 translation, and ASCII MiniMax H3 cue ID (`act<1-6>_b<01-20>_<speaker>_<slug>.mp4`).
- `#### 【關鍵韓語抉擇點】` — Diegetic prompt (繁體中文) + **自然韓語選項（Pass）** with story reaction + **誤解失誤選項（Mistake）** with comedy/dramatic reaction + **全新錯題回收場景（Callback Hook）** (`cb_main_<01-20>_<slug>.mp4`, different location/prop, `remainingPts: 0` for Main Beats).
- `#### 【記憶碎片觸發】` *(present on flashback beats)* — Physical trigger object + state (`muffled` in Acts 1–2; `clear` in Acts 3–5) + LI ID + Korean echo & 繁體中文 subtitle (strictly ZERO `(?)`).
- `> [!NOTE] GM 製作註記（Player Mode 完全隱藏）` — Exact fields: `Yonsei Unit`, `TOPIK Level`, `Target Grammar`, `Culture Note (서울 문화 노트)`, `Stage Mood & H3 Preset` (`normal`/`flashback`/`magic` + `warm`/`blush`/`shock`/`magic`/`idle`), `Shared Base Delta: +1 (all 4 LIs; cumulative <X>/20)`, `Video Cue IDs`.

### 2. Standardized 4-LI Free-Time Slot Contract (`FT-01` through `FT-16`)
Every Free-Time Slot (`FT-01`–`FT-16`) MUST include heading `### Free-Time Slot FT-<NN>｜<繁體中文晚間情境標題>` and a complete 4-LI breakdown (`하민준`, `서도윤`, `강태현`, `백연우`) specifying for EACH LI:
- Diegetic Evening Hook (繁體中文) & Location
- Multi-turn Dialogue Setup (2–3 Korean lines with `[[gloss]]` + 繁體中文) & Pivotal Korean Prompt
- Target Yonsei Grammar & Speech Register
- Pass Reaction (`+10` hidden) vs. Mistake Comedy Reaction (`+3` hidden) + **Brand-New Callback Scene Hook** (`cb_<01-16>_<li_id>_<slug>.mp4`, distinct location/prop, `+7` capped redemption, max `+10`)
- ASCII Video Cue ID (`ft_<01-16>_<li_id>_<slug>.mp4`)

### 3. Muffled → Unmuffled 1-to-1 Flashback Contract (M2 ↔ M3, M4)
| LI | M2 Trigger Beat & Object (Muffled, Zero `(?)`) | M3/M4 Unmuffled Payoff Beat (Clear Korean) |
|---|---|---|
| `minjun` | **Act 1 Ch. 3 (`FB-M1`):** Scuffed silver ward-tag keychain + wrist burn scar (`…절대 혼자 두지… 약속했잖아…`) | **Act 3 Ch. 10–11 (`FB-C1`):** Breaking the Ward Guild execution barrier (`playable.html:209` canonical line + `-더라/-곤 하다`) |
| `doyun` | **Act 2 Ch. 5 (`FB-M2`):** Gold-repaired cracked ceramic mug + burnt-paper espresso steam (`…봉인을 걸어야 살아요… 잊혀지더라도… 미안해요…`) | **Act 3 Ch. 12 (`FB-C2`):** Co-signing the Emergency Sanctuary Seal & midnight concealment toll (`playable.html:216` canonical line) |
| `taehyun` | **Act 2 Ch. 7 (`FB-M3`):** Scorched silver cufflink + charred red-wax scent in stairwell (`…서류는 제가 숨기겠습니다… 도망치십시오…`) | **Act 4 Ch. 14–15 (`FB-C3`):** Burning the Bureau arrest warrant in alley rain (`playable.html:223` canonical line + `-는 바람에/-는 척하다`) |
| `yeonwoo` | **Act 2 Ch. 8 (`FB-M4`):** Frozen raindrops on attic skylight + glowing talisman under cup-noodle receipt (`…네 이름이 사라지기 전에… 이쪽으로…`) | **Act 5 Ch. 18–19 (`FB-C4`):** Staking 100 years to pull protagonist's soul across threshold (`playable.html:230` canonical line + `-ㄴ다/는다/-기 마련이다`) |

### 4. Exact 11-Ending ID & Standoff Contract (M1 ↔ M4 ↔ E2E)
- Canonical IDs (exact match to `rooftop_words_playable.html`):
  - Single (4): `single_minjun`, `single_doyun`, `single_taehyun`, `single_yeonwoo`
  - Double (6, alphabetical): `double_doyun_minjun`, `double_minjun_taehyun`, `double_minjun_yeonwoo`, `double_doyun_taehyun`, `double_doyun_yeonwoo`, `double_taehyun_yeonwoo`
  - No-LI (1): `none_found_family` (with even-spread vs. near-miss dynamic branch + NG+)
- Plus **Dignified Runner-Up Blessing** micro-beat when a non-winning LI finishes at `Affinity >= 70`.

### 5. Editorial & Formatting Contract (All Milestones ↔ E2E)
- **Language:** Pure Traditional Chinese (繁體中文 — Taiwan standard) for all prose/explanations; ZERO Simplified Chinese character leaks; authentic natural Korean with Hangul & `[[gloss]]` tokens for dialogues/terms.
- **Zero `(?)` Policy:** Zero occurrences of `(?)` anywhere in the final deliverable (even when mentioning the policy, describe it as 「無問號標記政策」 rather than printing the literal forbidden token!).
- **ASCII Video Cue Regex:** Every `.mp4` cue ID MUST match `^[a-z0-9_]+\.mp4$`.

---

## Code Layout

All project deliverables, manuscript modules, assembly scripts, and E2E tests live strictly outside `.agents/teamwork/`:

```text
/home/antigravity/
├── PROJECT.md                                        # Global source of truth (Orchestrator)
├── TEST_INFRA.md                                     # E2E QA infrastructure & methodology (E2E Track)
├── TEST_READY.md                                     # E2E suite completion signal (E2E Track)
├── rooftop_words_plot/
│   ├── manuscript/
│   │   ├── 00_world_bible_and_systems.md             # Owned by M1
│   │   ├── 01_acts_1_2_daily_comedy.md               # Owned by M2
│   │   ├── 02_acts_3_4_fantasy_pivot_and_intrigue.md # Owned by M3
│   │   └── 03_acts_5_6_climax_and_11_endings.md      # Owned by M4
│   ├── scripts/
│   │   └── assemble_master.py                        # Owned by M5 (assembles final master deliverable)
│   └── tests/                                        # Owned EXCLUSIVELY by E2E Testing Track
│       ├── run_e2e_qa.py                             # CLI test runner (--tier 1|2|3|4|all --target <md>)
│       ├── test_tier1_features.py                    # Tier 1: Feature coverage (>=5 per feature)
│       ├── test_tier2_boundaries.py                  # Tier 2: Boundaries, zero (?), zero SC, 16-slot math
│       ├── test_tier3_interactions.py                # Tier 3: Cross-feature pairwise consistency
│       └── test_tier4_scenarios.py                   # Tier 4: Full playthrough & production-readiness scenarios
└── .gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5db06b64-e82e-45db-8f9c-9e924c9efbcc/
    └── rooftop_words_main_story_plot_zhTW.md         # FINAL MASTER DELIVERABLE (assembled & verified in M5)
```
