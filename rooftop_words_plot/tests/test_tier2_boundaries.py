"""Tier 2 — Boundary, Invariant & Corner-Case Verification Suite (`test_tier2_boundaries.py`).

Covers all 15 items in PROJECT.md § Feature Inventory with 5–6 strict boundary
and negative-constraint tests per feature (78 tests total, >= 75 required).
"""

from __future__ import annotations

import re
import unittest

import qa_parser


class RooftopTier2Base(unittest.TestCase):
    doc: qa_parser.ParsedDocument

    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = qa_parser.get_document()

    def require_beat(self, bid: str) -> qa_parser.ParsedBeat:
        beat = self.doc.beats.get(bid)
        self.assertIsNotNone(beat, f"Missing Main Beat {bid}")
        assert beat is not None
        return beat

    def require_slot(self, sid: str) -> qa_parser.ParsedFTSlot:
        slot = self.doc.ft_slots.get(sid)
        self.assertIsNotNone(slot, f"Missing Free-Time Slot {sid}")
        assert slot is not None
        return slot

    def require_fb(self, fb_id: str) -> qa_parser.ParsedFlashback:
        fb = self.doc.flashbacks.get(fb_id)
        self.assertIsNotNone(fb, f"Missing Flashback {fb_id}")
        assert fb is not None
        return fb

    def require_ending(self, eid: str) -> qa_parser.ParsedEnding:
        end = self.doc.endings.get(eid)
        self.assertIsNotNone(end, f"Missing Ending {eid}")
        assert end is not None
        return end


# ===========================================================================
# F01 — Unified Pre-Story & 5 Magic Rules (5 tests)
# ===========================================================================


class TestF01Boundaries(RooftopTier2Base):
    def test_f01_b1_five_magic_rules_non_stub(self) -> None:
        wb = self.doc.world_bible_text
        rule_patterns = [
            ("Rule 1 Resonance Alignment", r"(?:共鳴校準|Resonance\s+Alignment|共鳴法則)"),
            ("Rule 2 Four-Register Pillars", r"(?:四語階|Four-Register|契約支柱)"),
            ("Rule 3 Soul-Vessel Korean-Only", r"(?:純韓語|Soul-Vessel|Korean-Only|魂器)"),
            ("Rule 4 Threshold Concealment", r"(?:境界隱蔽|Threshold\s+Concealment|隱蔽結界)"),
            ("Rule 5 Breaking vs Rewriting", r"(?:毀約|破壞契約|Breaking).{0,20}(?:重寫|改寫|Rewriting)"),
        ]
        for label, pat in rule_patterns:
            m = re.search(pat, wb, re.IGNORECASE)
            self.assertIsNotNone(m, f"Missing magic rule in World Bible: {label}")
            assert m is not None
            snippet = wb[m.start() : min(len(wb), m.start() + 260)]
            cjk_cnt = len(qa_parser.CJK_CHAR_RE.findall(snippet))
            self.assertGreaterEqual(
                cjk_cnt, 30, f"{label} appears to be a stub ({cjk_cnt} CJK chars < 30)"
            )

    def test_f01_b2_no_mundane_head_trauma_amnesia_contradiction(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIsNotNone(
            re.search(r"(?:封印|契約|破約).*(?:記憶|失憶)|(?:記憶|失憶).*(?:封印|契約|破約)", wb),
            "World Bible must attribute amnesia to the forbidden contract/seal",
        )
        self.assertIsNone(
            re.search(r"(?:因為車禍失憶|腦震盪導致失憶|頭部重擊造成失憶|真實死因是車禍)", wb),
            "World Bible must NOT retcon amnesia to mundane physical head trauma / car crash",
        )

    def test_f01_b3_four_li_prestory_roles_mutually_distinct(self) -> None:
        wb = self.doc.world_bible_text
        role_checks = [
            ("minjun", r"(?:河敏俊|하민준)[^\n]{0,160}(?:結界奔走者|결계\s*주자|結界公會|결계\s*길드|逃亡|救)"),
            ("doyun", r"(?:徐道允|서도윤)[^\n]{0,160}(?:守帳人|장부지기|緊急封印|긴급\s*봉인|午夜|代價)"),
            ("taehyun", r"(?:姜泰賢|강태현)[^\n]{0,160}(?:契約局|계약국|逮捕|燒毀|銷毀|檔案|買下)"),
            ("yeonwoo", r"(?:白延宇|백연우)[^\n]{0,160}(?:百年|100\s*年|100년|靈魂|境界|拉回)"),
        ]
        for li_id, pat in role_checks:
            self.assertIsNotNone(
                re.search(pat, wb, re.DOTALL),
                f"World Bible pre-story must map distinct causal role to {li_id}",
            )

    def test_f01_b4_korean_only_vessel_boundary(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIsNotNone(
            re.search(r"(?:純韓語|Korean-Only|只說韓語|僅能.*韓語|無法用母語)", wb, re.IGNORECASE),
            "Magic rules must lock the Korean-only spoken channel",
        )

    def test_f01_b5_no_premature_magic_siege_in_acts1_2(self) -> None:
        acts12 = self.doc.acts[1].raw_text + "\n" + self.doc.acts[2].raw_text
        forbidden = re.findall(r"(?:最高審判庭|High\s+Tribunal|黎明圍城|Dawn\s+Siege|契約重寫儀式)", acts12, re.IGNORECASE)
        self.assertEqual(forbidden, [], f"Acts 1–2 must not contain premature Act 6 Siege/Tribunal scenes: {forbidden}")


# ===========================================================================
# F02 — Canonical Cast, Visual Continuity & Proper-Noun Glossary (6 tests)
# ===========================================================================


class TestF02Boundaries(RooftopTier2Base):
    def test_f02_b1_zero_non_canon_bleed_legacy_kpop(self) -> None:
        raw = self.doc.raw_text
        legacy_patterns = [
            ("車銀宇", r"車銀宇"),
            ("차은우", r"차은우"),
            ("Love in Seoul", r"Love\s+in\s+Seoul"),
            ("K-pop idol bleed", r"(?:K-?pop\s*idol|偶像男團主角|出道男團)"),
        ]
        hits: list[str] = []
        for label, pat in legacy_patterns:
            if re.search(pat, raw, re.IGNORECASE):
                hits.append(label)
        self.assertEqual(hits, [], f"Non-canon legacy prototype bleed detected: {hits}")

    def test_f02_b2_zero_li_name_corruptions_or_typos(self) -> None:
        raw = self.doc.raw_text
        typos = ("何敏俊", "徐道尹", "江泰賢", "白研宇", "白蓮宇", "강태연", "서도연", "하민중", "백연후")
        found = [t for t in typos if t in raw]
        self.assertEqual(found, [], f"LI name typos/corruptions detected: {found}")

    def test_f02_b3_no_hardcoded_protagonist_personal_name(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIsNotNone(re.search(r"(?:「你」|\[이름\]\s*씨|無固定本名|不強制命名|無強制固定姓名)", wb))
        self.assertIsNone(re.search(r"(?:主角本名[：:]\s*[\u4e00-\u9fff]{2,3}(?!「你」))", wb))

    def test_f02_b4_canonical_setting_proper_nouns_no_district_conflict(self) -> None:
        raw = self.doc.raw_text
        for token in ("厚岩洞", "후암동", "境界別墅", "경계빌라", "縫隙咖啡館", "카페 틈", "百年書庫", "백년서고", "N서울타워"):
            self.assertIn(token, raw, f"Missing canonical setting proper noun: {token}")
        self.assertIsNone(
            re.search(r"(?:屋塔房位於(?:弘大|江南|明洞|梨泰院|聖水洞))", raw),
            "Conflicting home-district declaration contradicts locked 厚岩洞（후암동） setting",
        )

    def test_f02_b5_exact_four_love_interests_registry(self) -> None:
        li_set_from_ft: set[str] = set()
        for slot in self.doc.ft_slots.values():
            li_set_from_ft.update(slot.li_entries.keys())
        self.assertEqual(li_set_from_ft, set(qa_parser.CANONICAL_LIS), f"Expected exact 4 LIs, got {li_set_from_ft}")

    def test_f02_b6_zero_sc_in_proper_noun_glossary(self) -> None:
        raw = self.doc.raw_text
        sc_nouns = ("姜泰贤", "边界别墅", "缝隙咖啡馆", "百年书库", "屋塔房的言语", "结界公会", "契约局", "无所属言灵师")
        found = [s for s in sc_nouns if s in raw]
        self.assertEqual(found, [], f"Simplified Chinese proper nouns detected: {found}")


# ===========================================================================
# F03 — 12-Volume Yonsei 1-1..6-2 & TOPIK 1–6 Curriculum Spine (5 tests)
# ===========================================================================


class TestF03Boundaries(RooftopTier2Base):
    def test_f03_b1_exact_6_acts_12_halfbooks_24_chapters_contiguous(self) -> None:
        self.assertEqual(len(self.doc.act_occurrences), 6, f"Expected 6 Act headings (no dups), got {self.doc.act_occurrences}")
        self.assertEqual([a for a, _ in self.doc.act_occurrences], [1, 2, 3, 4, 5, 6])
        self.assertEqual(len(self.doc.chapter_occurrences), 24, f"Expected 24 Chapter headings (no dups), got {len(self.doc.chapter_occurrences)}")
        self.assertEqual([c for c, _ in self.doc.chapter_occurrences], list(range(1, 25)))

    def test_f03_b2_strict_monotonic_yonsei_topik_chapter_progression(self) -> None:
        for ch_num in range(1, 25):
            ch = self.doc.chapters[ch_num]
            act_expected = (ch_num - 1) // 4 + 1
            half_expected = f"{act_expected}-{1 if ((ch_num - 1) % 4) < 2 else 2}"
            self.assertEqual(ch.act_num, act_expected, f"Ch. {ch_num} must be inside Act {act_expected}")
            self.assertEqual(ch.half_book, half_expected, f"Ch. {ch_num} must map to Yonsei {half_expected}, got {ch.half_book}")
            self.assertEqual(ch.topik_level, act_expected, f"Ch. {ch_num} must map to TOPIK {act_expected}, got {ch.topik_level}")

    def test_f03_b3_zero_hangul_alphabet_lessons_in_act1(self) -> None:
        act1 = self.doc.acts[1].raw_text
        forbidden_patterns = [
            r"ㄱ\s*[,，、/]\s*ㄴ\s*[,，、/]\s*ㄷ",
            r"ㅏ\s*[,，、/]\s*ㅑ\s*[,，、/]\s*ㅓ\s*[,，、/]\s*ㅕ",
            r"(?:四十音教學|韓文字母(?:發音)?教學|子母音拼讀|字母表教學|從零學拼讀)",
        ]
        hits: list[str] = []
        for pat in forbidden_patterns:
            m = re.search(pat, act1)
            if m:
                hits.append(m.group(0))
        self.assertEqual(hits, [], f"Act 1 must NOT contain Hangul alphabet/jamo lessons: {hits}")

    def test_f03_b4_no_act5_6_literary_grammar_tested_in_acts1_2(self) -> None:
        forbidden_re = re.compile(
            r"(?:-?건만|-\(으\)ㄹ\s*따름이다|-\(으\)ㄹ지라도|-\(으\)ㅁ으로써|-?기\s*마련이다|사자성어|TOPIK\s*(?:II\s*)?Q5[1-4])",
            re.IGNORECASE,
        )
        violations: list[str] = []
        for bid in ("B01", "B02", "B03", "B04", "B05", "B06"):
            beat = self.doc.beats.get(bid)
            if beat is None:
                continue
            for scope_name, scope_txt in (("choice", beat.choice_text), ("gm_target_grammar", beat.gm_target_grammar or "")):
                m = forbidden_re.search(qa_parser.strip_gloss_markers(scope_txt))
                if m:
                    violations.append(f"{bid}.{scope_name}: {m.group(0)}")
        self.assertEqual(violations, [], f"Act 5–6 literary grammar leaked into Acts 1–2 active tests: {violations}")

    def test_f03_b5_blueprint_33_checkpoints_bounded_in_assigned_acts(self) -> None:
        spot_checks = [
            ("CP01", 1), ("CP02", 1), ("CP11", 2), ("CP13", 3), ("CP19", 3),
            ("CP24", 4), ("CP28", 4), ("CP29", 5), ("CP30", 5), ("CP31", 5), ("CP33", 6),
        ]
        for cp_id, act_num in spot_checks:
            self.assertTrue(
                qa_parser.check_blueprint_checkpoint(cp_id, self.doc.acts[act_num].raw_text),
                f"Checkpoint {cp_id} missing inside its assigned Act {act_num}",
            )


# ===========================================================================
# F04 — 4-Register Progressive Scaffolding Matrix (5 tests)
# ===========================================================================


class TestF04Boundaries(RooftopTier2Base):
    def test_f04_b1_all_four_registers_active_in_every_act(self) -> None:
        reg_checks = [
            ("반말", r"반말"),
            ("해요체", r"해요체"),
            ("하십시오체/높임말", r"(?:하십시오체|높임말)"),
            ("문어체/해라체", r"(?:문어체|해라체)"),
        ]
        for act_num in range(1, 7):
            act_txt = self.doc.acts[act_num].raw_text
            for label, pat in reg_checks:
                self.assertIsNotNone(re.search(pat, act_txt), f"Act {act_num} missing active register: {label}")

    def test_f04_b2_yeonwoo_acts1_2_micro_epigram_guardrail(self) -> None:
        advanced_re = re.compile(r"(?:-?건만|-\(으\)ㄹ\s*따름이다|-\(으\)ㅁ으로써)")
        for sid in ("FT-01", "FT-02", "FT-03", "FT-04", "FT-05", "FT-06"):
            slot = self.doc.ft_slots.get(sid)
            if not slot or "yeonwoo" not in slot.li_entries:
                continue
            txt = qa_parser.strip_gloss_markers(slot.li_entries["yeonwoo"].raw_text)
            m = advanced_re.search(txt)
            self.assertIsNone(m, f"{sid} Yeonwoo Acts 1–2 prompt violates Micro-Epigram guardrail: {m.group(0) if m else ''}")

    def test_f04_b3_taehyun_mal_noki_reserved_for_act6(self) -> None:
        for act_num in (1, 2, 3, 4):
            act_txt = self.doc.acts[act_num].raw_text
            self.assertIsNone(
                re.search(r"(?:姜泰賢|강태현).{0,30}(?:正式改說平語|放下敬語告白|完成\s*말\s*놓기)", act_txt),
                f"Taehyun's 말 놓기 romantic payoff must be reserved for Act 6, not Act {act_num}",
            )
        self.assertIsNotNone(re.search(r"말\s*놓기", self.doc.acts[6].raw_text), "Taehyun's 말 놓기 must occur in Act 6")

    def test_f04_b4_minjun_primary_register_never_mislabeled_formal(self) -> None:
        bad = re.findall(r"(?:하민준|河敏俊)\s*[（(\[]\s*(?:하십시오체|문어체)", self.doc.raw_text)
        self.assertEqual(bad, [], f"Minjun dialogue mislabeled as formal/literary: {bad}")

    def test_f04_b5_doyun_primary_register_never_mislabeled_literary(self) -> None:
        bad = re.findall(r"(?:서도윤|徐道允)\s*[（(\[]\s*(?:문어체|해라체)", self.doc.raw_text)
        self.assertEqual(bad, [], f"Doyun dialogue mislabeled as literary: {bad}")


# ===========================================================================
# F05 — Player Mode vs. GM Mode Separation & MiniMax H3 Schema (6 tests)
# ===========================================================================


class TestF05Boundaries(RooftopTier2Base):
    def test_f05_b1_strict_ascii_mp4_regex_all_cues(self) -> None:
        invalid = [
            f"L{vc.line_no} ({vc.owner_id}): {vc.token}"
            for vc in self.doc.video_cues
            if not vc.is_schema_pattern and not vc.is_valid_ascii
        ]
        self.assertEqual(invalid, [], f"Non-ASCII or malformed .mp4 Video Cue IDs found: {invalid}")

    def test_f05_b2_global_mp4_cue_uniqueness_across_distinct_scenes(self) -> None:
        # 1. Across distinct Main Beats
        seen_beat_cues: dict[str, str] = {}
        beat_dups: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            for cue in set(beat.all_cues):
                if cue in seen_beat_cues:
                    beat_dups.append(f"{cue} shared by {seen_beat_cues[cue]} and {bid}")
                else:
                    seen_beat_cues[cue] = bid
            overlap = set(beat.main_cues) & set(beat.callback_cues)
            if overlap:
                beat_dups.append(f"{bid} callback reuses primary cue: {sorted(overlap)}")

        # 2. Across distinct Free-Time Slots & distinct LIs
        seen_ft_cues: dict[str, str] = {}
        ft_dups: list[str] = []
        for sid, slot in sorted(self.doc.ft_slots.items()):
            for li_id, entry in sorted(slot.li_entries.items()):
                owner = f"{sid}:{li_id}"
                for cue in set(entry.all_cues):
                    if cue in seen_ft_cues:
                        ft_dups.append(f"{cue} shared by {seen_ft_cues[cue]} and {owner}")
                    elif cue in seen_beat_cues:
                        ft_dups.append(f"{cue} shared by {seen_beat_cues[cue]} and {owner}")
                    else:
                        seen_ft_cues[cue] = owner
                if set(entry.any_ft_cues) & set(entry.any_cb_cues):
                    ft_dups.append(f"{owner} callback cue equals primary cue")
                # Also catch exact duplication where cb_ cue was replaced by ft_ cue on callback line
                cb_line_cues = re.findall(
                    r"(?:Callback|回收|錯題回收)[^\n]*?`?([a-zA-Z0-9_\uac00-\ud7a3\-]+\.mp4)`?",
                    entry.raw_text,
                    re.IGNORECASE,
                )
                for c in cb_line_cues:
                    if c in entry.any_ft_cues:
                        ft_dups.append(f"{owner} callback line reuses primary cue {c}")

        self.assertEqual(beat_dups + ft_dups, [], f"Duplicate/colliding .mp4 Video Cue IDs: {beat_dups + ft_dups}")

    def test_f05_b3_h3_presets_and_stage_moods_strict_enum(self) -> None:
        issues: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            if not beat.gm_stage_moods:
                issues.append(f"{bid}: missing valid Stage Mood (normal/flashback/magic)")
            if not beat.gm_h3_presets:
                issues.append(f"{bid}: missing valid H3 Preset (warm/blush/shock/magic/idle)")
            for m in beat.gm_stage_moods:
                if m not in qa_parser.VALID_STAGE_MOODS:
                    issues.append(f"{bid}: invalid stage mood '{m}'")
            for p in beat.gm_h3_presets:
                if p not in qa_parser.VALID_H3_PRESETS:
                    issues.append(f"{bid}: invalid H3 preset '{p}'")
        self.assertEqual(issues, [], f"Stage Mood / H3 Preset enum violations: {issues}")

    def test_f05_b4_zero_hud_or_gm_metadata_leak_in_player_summaries(self) -> None:
        leak_re = re.compile(
            r"(?:(?<!\d)\+10\b|(?<!\d)\+3\b|(?<!\d)\+7\b|(?<!\d)\+1\b|Affinity|好感度|remainingPts|Shared\s+Base\s+Delta|Stage\s+Mood|H3\s+Preset|Yonsei\s+Unit|TOPIK\s+Level|[a-z0-9_]+\.mp4)",
            re.IGNORECASE,
        )
        leaks: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            m = leak_re.search(beat.summary_text)
            if m:
                leaks.append(f"{bid} summary leaked '{m.group(0)}'")
        self.assertEqual(leaks, [], f"Player-facing 【速讀劇情摘要】 leaked HUD/GM metadata: {leaks}")

    def test_f05_b5_zero_affinity_hud_leak_in_dialogue_blocks(self) -> None:
        # Per PROJECT.md § Interface Contracts §1, inline .mp4 cues, speaker names, register tags,
        # and [[gloss]] ARE permitted in 【Dialogue-First 演出劇本】, while numeric HUD/Affinity/GM metadata are forbidden.
        leak_re = re.compile(
            r"(?:(?<!\d)\+10\b|(?<!\d)\+3\b|(?<!\d)\+7\b|Affinity|好感度\s*[+\d]|remainingPts|Shared\s+Base\s+Delta|Stage\s+Mood|H3\s+Preset)",
            re.IGNORECASE,
        )
        leaks: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            m = leak_re.search(beat.dialogue_text)
            if m:
                leaks.append(f"{bid} dialogue leaked '{m.group(0)}'")
        self.assertEqual(leaks, [], f"【Dialogue-First 演出劇本】 leaked numeric HUD/Affinity metadata: {leaks}")

    def test_f05_b6_gloss_tokens_well_formed_and_bounded(self) -> None:
        bad: list[str] = []
        for lineno, line in enumerate(self.doc.lines, start=1):
            if "[[]]" in line:
                bad.append(f"L{lineno}: empty [[]]")
            opens = line.count("[[")
            closes = line.count("]]")
            if opens != closes:
                bad.append(f"L{lineno}: unbalanced [[ ({opens}) vs ]] ({closes})")
        for g in self.doc.gloss_tokens:
            if not (1 <= len(g.raw) <= 45):
                bad.append(f"L{g.line_no}: out-of-bounds gloss token length ({len(g.raw)}): {g.raw[:30]}")
        self.assertEqual(bad, [], f"Malformed [[gloss]] tokens found: {bad[:10]}")


# ===========================================================================
# F06 — Scarcity-Driven Affinity Economy & Strict Max-2 LI Cap (6 tests)
# ===========================================================================


class TestF06Boundaries(RooftopTier2Base):
    def test_f06_b1_combinatorial_969_exact_counts_zero_triple_li(self) -> None:
        econ = qa_parser.enumerate_affinity_economy(base=20, slots=16, slot_pts=10, threshold=100)
        self.assertEqual(econ["total"], 969)
        by_w = econ["by_winners"]
        assert isinstance(by_w, dict)
        self.assertEqual(by_w[4], 0, "Quad-LI must be mathematically impossible (0/969)")
        self.assertEqual(by_w[3], 0, "Triple-LI must be mathematically impossible (0/969)")
        self.assertEqual(by_w[2], 6, "Exactly 6 Double-LI compositions (8,8,0,0 permutations)")
        self.assertEqual(by_w[1], 648, "Exactly 648 Single-LI compositions")
        self.assertEqual(by_w[0], 315, "Exactly 315 No-LI compositions")
        self.assertEqual(econ["single_with_runnerup_70"], 228)
        self.assertEqual(econ["single_without_runnerup_70"], 420)
        self.assertEqual(econ["double_ending_ids"], sorted(qa_parser.CANONICAL_DOUBLE_ENDINGS))

    def test_f06_b2_exact_20_main_beats_and_3_3_4_3_4_3_distribution(self) -> None:
        ids_in_order = [bid for bid, _ in self.doc.beat_occurrences]
        expected = [f"B{n:02d}" for n in range(1, 21)]
        self.assertEqual(ids_in_order, expected, f"Main Beat IDs must be exact contiguous B01..B20 without gaps/dups; got {ids_in_order}")
        per_act = [len(self.doc.acts[a].beat_ids) for a in range(1, 7)]
        self.assertEqual(per_act, [3, 3, 4, 3, 4, 3], f"Expected Act beat distribution [3,3,4,3,4,3], got {per_act}")

    def test_f06_b3_exact_16_freetime_slots_and_3_3_3_3_3_1_distribution(self) -> None:
        ids_in_order = [sid for sid, _ in self.doc.ft_slot_occurrences]
        expected = [f"FT-{n:02d}" for n in range(1, 17)]
        self.assertEqual(ids_in_order, expected, f"FT Slot IDs must be exact contiguous FT-01..FT-16 without gaps/dups; got {ids_in_order}")
        per_act = [len(self.doc.acts[a].slot_ids) for a in range(1, 7)]
        self.assertEqual(per_act, [3, 3, 3, 3, 3, 1], f"Expected Act slot distribution [3,3,3,3,3,1], got {per_act}")

    def test_f06_b4_capped_redemption_3_plus_7_hard_ceiling_10(self) -> None:
        econ = qa_parser.enumerate_affinity_economy()
        self.assertTrue(econ["capped_redemption_ok"], "Mistake-recycling formula violated +10/slot hard ceiling")
        breaches: list[str] = []
        for sid, slot in sorted(self.doc.ft_slots.items()):
            for li_id, entry in sorted(slot.li_entries.items()):
                if entry.pass_points is not None and entry.pass_points != 10:
                    breaches.append(f"{sid}:{li_id} pass_points={entry.pass_points}")
                if entry.mistake_points is not None and entry.mistake_points != 3:
                    breaches.append(f"{sid}:{li_id} mistake_points={entry.mistake_points}")
                if entry.callback_points is not None and entry.callback_points != 7:
                    breaches.append(f"{sid}:{li_id} callback_points={entry.callback_points}")
                if entry.max_points is not None and entry.max_points > 10:
                    breaches.append(f"{sid}:{li_id} max_points={entry.max_points} > 10")
                if (
                    entry.mistake_points is not None
                    and entry.callback_points is not None
                    and entry.mistake_points + entry.callback_points > 10
                ):
                    breaches.append(
                        f"{sid}:{li_id} mistake({entry.mistake_points})+cb({entry.callback_points}) > 10"
                    )
        self.assertEqual(breaches, [], f"Free-Time Slot redemption ceiling breaches detected: {breaches}")

    def test_f06_b5_exact_64_ft_li_options_and_64_ft_callbacks(self) -> None:
        total_opts = sum(len(s.li_entries) for s in self.doc.ft_slots.values())
        self.assertEqual(total_opts, 64, f"Expected exact 64 Free-Time LI options (16×4), got {total_opts}")
        cb_cues = {c for s in self.doc.ft_slots.values() for e in s.li_entries.values() for c in e.cb_cues}
        self.assertGreaterEqual(len(cb_cues), 64, f"Expected >= 64 distinct canonical cb_<NN>_<li_id>_*.mp4 cues, got {len(cb_cues)}")

    def test_f06_b6_ft16_and_predawn_callback_precede_finale(self) -> None:
        ft16 = self.doc.ft_slots["FT-16"]
        pd = self.doc.pre_dawn_window
        ch22 = self.doc.chapters[22]
        ch24 = self.doc.chapters[24]
        self.assertIsNotNone(pd, "Missing Act 6 Ch. 21 Pre-Dawn Callback Window")
        assert pd is not None
        self.assertLess(ft16.start_offset, pd.start_offset, "Pre-Dawn Callback Window must follow FT-16")
        self.assertLess(pd.start_offset, ch22.start_offset, "Pre-Dawn Callback Window must precede Ch. 22 Siege")
        self.assertLess(ch22.start_offset, ch24.start_offset, "Ch. 22 Siege must precede Ch. 24 Endings")


# ===========================================================================
# F07 — Acts 1–2 Pure Daily-Life Comedy & Beginner Korean (5 tests)
# ===========================================================================


class TestF07Boundaries(RooftopTier2Base):
    def test_f07_b1_acts1_2_exact_chapter_beat_slot_bounds(self) -> None:
        self.assertEqual(self.doc.acts[1].chapter_nums, [1, 2, 3, 4])
        self.assertEqual(self.doc.acts[2].chapter_nums, [5, 6, 7, 8])
        self.assertEqual(self.doc.acts[1].beat_ids, ["B01", "B02", "B03"])
        self.assertEqual(self.doc.acts[2].beat_ids, ["B04", "B05", "B06"])
        self.assertEqual(self.doc.acts[1].slot_ids, ["FT-01", "FT-02", "FT-03"])
        self.assertEqual(self.doc.acts[2].slot_ids, ["FT-04", "FT-05", "FT-06"])

    def test_f07_b2_acts1_2_player_summaries_zero_magic_conspiracy_spoilers(self) -> None:
        spoiler_re = re.compile(r"(?:言靈|언령|契約局|계약국|結界公會|결계\s*길드|百年壽命|緊急封印契約)")
        spoilers: list[str] = []
        for bid in ("B01", "B02", "B03", "B04", "B05", "B06"):
            m = spoiler_re.search(self.doc.beats[bid].summary_text)
            if m:
                spoilers.append(f"{bid} summary spoiled '{m.group(0)}'")
        self.assertEqual(spoilers, [], f"Acts 1–2 Player summaries spoiled Act 3+ urban-fantasy twist: {spoilers}")

    def test_f07_b3_acts1_2_dialogues_contain_authentic_hangul(self) -> None:
        for bid in ("B01", "B02", "B03", "B04", "B05", "B06"):
            cnt = self.doc.beats[bid].hangul_count
            self.assertGreaterEqual(cnt, 20, f"{bid} dialogue must have >= 20 Hangul syllables (got {cnt})")
        for sid in ("FT-01", "FT-02", "FT-03", "FT-04", "FT-05", "FT-06"):
            total_h = sum(e.hangul_count for e in self.doc.ft_slots[sid].li_entries.values())
            self.assertGreaterEqual(total_h, 20, f"{sid} must have >= 20 Hangul syllables (got {total_h})")

    def test_f07_b4_b01_opening_respects_amnesia_and_beginner_korean(self) -> None:
        b01 = self.doc.beats["B01"]
        self.assertIsNotNone(re.search(r"(?:옥탑방|屋塔房)", b01.raw_text))
        self.assertIsNotNone(re.search(r"(?:失憶|記憶|想不起來)", b01.raw_text))
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP01", b01.raw_text)
            or qa_parser.check_blueprint_checkpoint("CP02", b01.raw_text),
            "B01 must model beginner Korean (-입니다/입니까? or -아/어요)",
        )

    def test_f07_b5_act2_indirect_quote_boundary_excludes_act3_shock_quotes(self) -> None:
        shock_re = re.compile(r"(?:-?다니요\??|-?단\s*말이에요\??|-?는다면서요\??)")
        leaks: list[str] = []
        for bid in ("B04", "B05", "B06"):
            tg = self.doc.beats[bid].gm_target_grammar or ""
            m = shock_re.search(tg)
            if m:
                leaks.append(f"{bid}: {m.group(0)}")
        self.assertEqual(leaks, [], f"Act 3 emotional shock quotes leaked into Act 2 GM Target Grammar: {leaks}")


# ===========================================================================
# F08 — Organic Muffled Memory Flashbacks (Zero (?) Policy) (5 tests)
# ===========================================================================


class TestF08Boundaries(RooftopTier2Base):
    def test_f08_b1_strict_zero_forbidden_question_paren_marker(self) -> None:
        tok = qa_parser.FORBIDDEN_QMARK_TOKEN
        hits: list[str] = []
        for lineno, line in enumerate(self.doc.lines, start=1):
            if tok in line:
                hits.append(f"L{lineno}: {line.strip()[:80]}")
        self.assertEqual(hits, [], f"Forbidden question-paren marker found (Zero Policy violated): {hits}")

    def test_f08_b2_exact_4_muffled_flashbacks_in_acts1_2_zero_clear(self) -> None:
        for fb_id in ("FB-M1", "FB-M2", "FB-M3", "FB-M4"):
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing {fb_id}")
            assert fb is not None
            self.assertIn(fb.act_num, (1, 2), f"{fb_id} must occur in Acts 1–2, got Act {fb.act_num}")
        clear_in_acts12 = [
            f"{m.fb_id}@L{m.line_no}"
            for m in self.doc.all_flashback_mentions
            if m.kind == "clear" and m.act_num in (1, 2)
        ]
        self.assertEqual(clear_in_acts12, [], f"Clear flashbacks FB-C* must NOT fire in Acts 1–2: {clear_in_acts12}")

    def test_f08_b3_exact_4_clear_flashbacks_in_acts3_5_placement(self) -> None:
        expected_act = {"FB-C1": 3, "FB-C2": 3, "FB-C3": 4, "FB-C4": 5}
        for fb_id, exp_act in expected_act.items():
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing active clear flashback {fb_id}")
            assert fb is not None
            self.assertEqual(fb.act_num, exp_act, f"{fb_id} must occur in Act {exp_act}, got Act {fb.act_num}")

    def test_f08_b4_muffled_flashbacks_fragmented_with_hangul_and_ellipsis(self) -> None:
        for fb_id in ("FB-M1", "FB-M2", "FB-M3", "FB-M4"):
            fb = self.require_fb(fb_id)
            self.assertTrue(fb.korean_lines, f"{fb_id} must contain Hangul whisper line")
            self.assertIsNotNone(re.search(r"(?:…|\.{3})", fb.raw_text), f"{fb_id} muffled echo must use ellipsis")
            self.assertLessEqual(len(fb.raw_text), 800, f"{fb_id} muffled block should stay concise (<= 800 chars)")

    def test_f08_b5_four_flashbacks_distinct_li_and_trigger_objects(self) -> None:
        lis = [self.require_fb(f"FB-M{i}").li_id for i in range(1, 5)]
        self.assertEqual(set(lis), set(qa_parser.CANONICAL_LIS), f"FB-M1..M4 must map 1-to-1 to 4 distinct LIs; got {lis}")


# ===========================================================================
# F09 — Dialogue-First Learning Loop & Non-Blocking Mistake Recycling (5 tests)
# ===========================================================================


class TestF09Boundaries(RooftopTier2Base):
    def test_f09_b1_all_20_beats_min_3_korean_dialogue_turns_before_choice(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertIn("dialogue", beat.section_offsets, f"{bid} missing dialogue block")
            self.assertIn("choice", beat.section_offsets, f"{bid} missing choice block")
            self.assertLess(
                beat.section_offsets["dialogue"],
                beat.section_offsets["choice"],
                f"{bid} must place Dialogue-First strictly before Pivotal Choice",
            )
            self.assertGreaterEqual(beat.dialogue_turns, 3, f"{bid} must have >= 3 Korean dialogue turns (got {beat.dialogue_turns})")

    def test_f09_b2_all_20_beats_have_pass_and_mistake_branches(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertTrue(beat.has_pass_branch, f"{bid} missing Pass branch")
            self.assertTrue(beat.has_mistake_branch, f"{bid} missing Mistake branch")

    def test_f09_b3_zero_blocking_game_over_or_forced_scene_repeat(self) -> None:
        blocking_re = re.compile(r"(?:Game\s+Over|重玩本場景|必須答對才能繼續|強制重試同一場景)", re.IGNORECASE)
        hits: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            m = blocking_re.search(beat.choice_text)
            if m:
                hits.append(f"{bid}: {m.group(0)}")
        self.assertEqual(hits, [], f"Blocking Game Over / forced repeat detected: {hits}")

    def test_f09_b4_all_callback_cues_distinct_from_parent_cues(self) -> None:
        issues: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            overlap = set(beat.main_cues) & set(beat.callback_cues)
            if overlap:
                issues.append(f"{bid}: {sorted(overlap)}")
        for sid, slot in sorted(self.doc.ft_slots.items()):
            for li_id, entry in sorted(slot.li_entries.items()):
                overlap = set(entry.ft_cues) & set(entry.cb_cues)
                if overlap:
                    issues.append(f"{sid}:{li_id}: {sorted(overlap)}")
                if not entry.cb_cues:
                    issues.append(f"{sid}:{li_id}: missing canonical cb_{slot.num:02d}_{li_id}_*.mp4")
        self.assertEqual(issues, [], f"Callback cue collisions or missing cb_* cues: {issues}")

    def test_f09_b5_main_beat_callbacks_remaining_pts_strictly_zero(self) -> None:
        bad: list[str] = []
        for bid, beat in sorted(self.doc.beats.items()):
            if beat.choice_remaining_pts != 0:
                bad.append(f"{bid}: remainingPts={beat.choice_remaining_pts}")
            if re.search(r"remainingPts\s*[：:=]\s*[1-9]", beat.choice_text, re.IGNORECASE):
                bad.append(f"{bid}: non-zero remainingPts in Main Beat choice")
        self.assertEqual(bad, [], f"Main Beat callbacks must have remainingPts: 0: {bad}")


# ===========================================================================
# F10 — Act 3 Urban-Fantasy Pivot & Unmuffled Reminiscence (5 tests)
# ===========================================================================


class TestF10Boundaries(RooftopTier2Base):
    def test_f10_b1_act3_exact_chapter_beat_slot_bounds(self) -> None:
        act3 = self.doc.acts[3]
        self.assertEqual(act3.chapter_nums, [9, 10, 11, 12])
        self.assertEqual(act3.beat_ids, ["B07", "B08", "B09", "B10"])
        self.assertEqual(act3.slot_ids, ["FT-07", "FT-08", "FT-09"])

    def test_f10_b2_frozen_rain_pivot_bounded_strictly_in_act3(self) -> None:
        acts12_summaries = "\n".join(
            self.doc.beats[f"B0{i}"].summary_text for i in range(1, 7) if f"B0{i}" in self.doc.beats
        )
        self.assertIsNone(
            re.search(r"(?:雨滴(?:在空中)?凍結|暴雨停滯|雨水凝結半空)", acts12_summaries),
            "Frozen-rain pivot must NOT occur in Acts 1–2",
        )
        self.assertIsNotNone(
            re.search(r"(?:雨|暴雨).*(?:凍結|停滯|靜止|凝結|懸停)|(?:凍結|停滯|靜止|凝結|懸停).*(?:雨|雨滴)", self.doc.acts[3].clean_text),
            "Frozen-rain pivot must occur in Act 3",
        )

    def test_f10_b3_act3_payoffs_minjun_doyun_only(self) -> None:
        self.assertEqual(self.require_fb("FB-C1").act_num, 3)
        self.assertEqual(self.require_fb("FB-C2").act_num, 3)
        wrong = [m.fb_id for m in self.doc.all_flashback_mentions if m.act_num == 3 and m.fb_id in ("FB-C3", "FB-C4")]
        self.assertEqual(wrong, [], f"FB-C3/FB-C4 must NOT appear in Act 3: {wrong}")

    def test_f10_b4_act3_core_grammar_present_inside_act3_script(self) -> None:
        act3_raw = self.doc.acts[3].raw_text
        for cp_id in ("CP13", "CP14", "CP15", "CP17", "CP18", "CP19", "CP20"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act3_raw), f"Act 3 missing {cp_id}")

    def test_f10_b5_zero_ending_ids_in_act3(self) -> None:
        act3_txt = self.doc.acts[3].raw_text
        found = [eid for eid in qa_parser.CANONICAL_ENDINGS if eid in act3_txt]
        self.assertEqual(found, [], f"Ending IDs must NOT appear in Act 3: {found}")


# ===========================================================================
# F11 — Act 4 Bureau/Guild Intrigue, Idioms & Persuasion (5 tests)
# ===========================================================================


class TestF11Boundaries(RooftopTier2Base):
    def test_f11_b1_act4_exact_chapter_beat_slot_bounds(self) -> None:
        act4 = self.doc.acts[4]
        self.assertEqual(act4.chapter_nums, [13, 14, 15, 16])
        self.assertEqual(act4.beat_ids, ["B11", "B12", "B13"])
        self.assertEqual(act4.slot_ids, ["FT-10", "FT-11", "FT-12"])

    def test_f11_b2_taehyun_fb_c3_bounded_strictly_in_act4(self) -> None:
        c3 = self.doc.flashbacks["FB-C3"]
        self.assertEqual(c3.act_num, 4)
        self.assertIn(c3.ch_num, (14, 15))

    def test_f11_b3_act4_core_grammar_present_inside_act4_script(self) -> None:
        act4_raw = self.doc.acts[4].raw_text
        for cp_id in ("CP24", "CP25", "CP26", "CP27"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act4_raw), f"Act 4 missing {cp_id}")

    def test_f11_b4_act4_idioms_gwanyongeo_present_in_act4(self) -> None:
        act4_clean = self.doc.acts[4].clean_text
        idiom_hits = set(
            re.findall(
                r"(?:발이\s*넓|눈이\s*높|손이\s*크|귀가\s*얇|입이\s*무겁|입이\s*가볍|발을\s*끊|눈을\s*감|속이\s*타|손을\s*잡|마음을\s*먹|눈에\s*띄|발목을\s*잡|등을\s*돌리|입을\s*다물)",
                act4_clean,
            )
        )
        self.assertGreaterEqual(len(idiom_hits), 2, f"Act 4 must deploy >= 2 Korean idioms (관용어), found {idiom_hits}")
        self.assertIsNotNone(re.search(r"(?:미신|迷信|凶兆|徵兆|夢兆)", act4_clean), "Act 4 missing Unit 7 미신 omen lore")

    def test_f11_b5_yeonwoo_fb_c4_not_premature_in_act4(self) -> None:
        premature = [m.line_no for m in self.doc.all_flashback_mentions if m.act_num == 4 and m.fb_id == "FB-C4"]
        self.assertEqual(premature, [], f"FB-C4 must be held for Act 5, found in Act 4 at lines {premature}")


# ===========================================================================
# F12 — Act 5 Crisis, Sealed Ledger & TOPIK II Q51–53 Confessions (5 tests)
# ===========================================================================


class TestF12Boundaries(RooftopTier2Base):
    def test_f12_b1_act5_exact_chapter_beat_slot_bounds(self) -> None:
        act5 = self.doc.acts[5]
        self.assertEqual(act5.chapter_nums, [17, 18, 19, 20])
        self.assertEqual(act5.beat_ids, ["B14", "B15", "B16", "B17"])
        self.assertEqual(act5.slot_ids, ["FT-13", "FT-14", "FT-15"])

    def test_f12_b2_yeonwoo_fb_c4_bounded_strictly_in_act5(self) -> None:
        c4 = self.doc.flashbacks["FB-C4"]
        self.assertEqual(c4.act_num, 5)
        self.assertIn(c4.ch_num, (18, 19))

    def test_f12_b3_act5_plain_style_and_topik_q51_53_in_act5(self) -> None:
        act5_raw = self.doc.acts[5].raw_text
        for cp_id in ("CP29", "CP31", "CP32"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act5_raw), f"Act 5 missing {cp_id}")
        self.assertIsNotNone(
            qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act5_topik_q51_53"].search(self.doc.acts[5].clean_text),
            "Act 5 missing TOPIK II Q51–53 formal completions",
        )

    def test_f12_b4_act5_proverbs_sokdam_deployed_in_act5(self) -> None:
        act5_clean = self.doc.acts[5].clean_text
        self.assertIsNotNone(re.search(r"말이\s*씨가\s*된다", act5_clean), "Act 5 must deploy 속담 '말이 씨가 된다'")
        extra_proverbs = re.findall(
            r"(?:낮말은\s*새가|가는\s*말이\s*고와야|등잔\s*밑이\s*어둡|천\s*리\s*길도|소\s*잃고\s*외양간|백지장도\s*맞들면|돌다리도\s*두들겨|호랑이도\s*제\s*말|시작이\s*반|고생\s*끝에\s*낙)",
            act5_clean,
        )
        self.assertGreaterEqual(len(set(extra_proverbs)), 1, "Act 5 must deploy at least 1 additional Korean proverb beyond 말이 씨가 된다")

    def test_f12_b5_doyun_crisis_never_removes_doyun_from_slots_or_act6(self) -> None:
        for sid in ("FT-13", "FT-14", "FT-15", "FT-16"):
            self.assertIn("doyun", self.doc.ft_slots[sid].li_entries, f"Doyun must remain selectable in {sid}")
        self.assertIn("single_doyun", self.doc.endings)


# ===========================================================================
# F13 — Act 6 Climax, Four-Pillar Contract Rewrite & Climax Standoff (5 tests)
# ===========================================================================


class TestF13Boundaries(RooftopTier2Base):
    def test_f13_b1_act6_exact_chapter_beat_slot_bounds(self) -> None:
        act6 = self.doc.acts[6]
        self.assertEqual(act6.chapter_nums, [21, 22, 23, 24])
        self.assertEqual(act6.beat_ids, ["B18", "B19", "B20"])
        self.assertEqual(act6.slot_ids, ["FT-16"])

    def test_f13_b2_act6_literary_connectors_and_sajaseongeo_in_act6(self) -> None:
        act6_clean = self.doc.acts[6].clean_text
        self.assertIn("진퇴양난", act6_clean, "Act 6 must deploy 사자성어 진퇴양난")
        for key in ("act6_geonman", "act6_ttareumida", "act6_jirado", "act6_eumyroseo"):
            self.assertIsNotNone(qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS[key].search(act6_clean), f"Act 6 missing {key}")

    def test_f13_b3_b20_completes_20_of_20_before_standoff_and_ch24(self) -> None:
        b20 = self.doc.beats["B20"]
        self.assertEqual(b20.gm_cumulative_num, 20, f"B20 must report cumulative 20/20, got {b20.gm_cumulative_num}")
        self.assertEqual(b20.gm_cumulative_den, 20)
        self.assertLess(b20.end_offset, self.doc.chapters[24].start_offset, "B20 must complete before Ch. 24")

    def test_f13_b4_standoff_covers_6_pairs_zero_triple_standoff(self) -> None:
        st = self.doc.standoff_section
        self.assertIsNotNone(st, "Missing Act 6 Climax Standoff section")
        assert st is not None
        for eid in qa_parser.CANONICAL_DOUBLE_ENDINGS:
            self.assertIn(eid, st.raw_text, f"Standoff missing pair link {eid}")
        self.assertIsNone(
            re.search(r"triple_[a-z]+_[a-z]+_[a-z]+", st.raw_text),
            "Standoff must NEVER define a triple-LI route",
        )

    def test_f13_b5_standoff_dual_resolution_single_or_double(self) -> None:
        st = self.doc.standoff_section
        self.assertIsNotNone(st)
        assert st is not None
        self.assertIsNotNone(re.search(r"(?:果斷選擇|單一結局|選擇其中一人|single_)", st.raw_text), "Standoff must support decisive single-LI choice")
        self.assertIsNotNone(re.search(r"(?:不願放手|兩人都不放手|雙人結局|兩難|indecisive|double_)", st.raw_text, re.IGNORECASE), "Standoff must support indecisive double-LI choice")


# ===========================================================================
# F14 — All 11 Unlockable Endings, Runner-Up Blessings & NG+ (5 tests)
# ===========================================================================


class TestF14Boundaries(RooftopTier2Base):
    def test_f14_b1_exact_11_canonical_ending_ids_in_ch24(self) -> None:
        self.assertEqual(
            set(self.doc.endings.keys()),
            set(qa_parser.CANONICAL_ENDINGS),
            f"Ch. 24 must contain exact 11 canonical Ending IDs; missing={set(qa_parser.CANONICAL_ENDINGS) - set(self.doc.endings.keys())}",
        )

    def test_f14_b2_zero_reversed_non_alphabetical_double_ending_ids(self) -> None:
        raw = self.doc.raw_text
        found = [rid for rid in qa_parser.REVERSED_DOUBLE_ENDINGS if rid in raw]
        self.assertEqual(found, [], f"Non-alphabetical reversed Double-LI Ending IDs detected: {found}")

    def test_f14_b3_every_ending_substantial_non_stub_prose(self) -> None:
        short: list[str] = []
        for eid in qa_parser.CANONICAL_ENDINGS:
            end = self.doc.endings.get(eid)
            if end is None:
                short.append(f"{eid}: MISSING")
                continue
            cjk_cnt = len(qa_parser.CJK_CHAR_RE.findall(end.raw_text))
            if cjk_cnt < 100:
                short.append(f"{eid}: {cjk_cnt} CJK chars < 100")
        self.assertEqual(short, [], f"Ending subsections below 100-CJK-char substance boundary: {short}")

    def test_f14_b4_no_li_ending_dual_variant_even_spread_and_near_miss(self) -> None:
        txt = self.require_ending("none_found_family").raw_text
        self.assertIsNotNone(re.search(r"(?:4/4/4/4|60|均分|平均分配|even-spread)", txt, re.IGNORECASE))
        self.assertIsNotNone(re.search(r"(?:7/7/2/0|90|差一步|擦肩|near-miss|惜敗)", txt, re.IGNORECASE))

    def test_f14_b5_runner_up_blessing_70_threshold_and_ng_plus_boundary(self) -> None:
        ru = self.doc.runner_up_section
        ng = self.doc.ng_plus_section
        self.assertIsNotNone(ru, "Missing Runner-Up Blessing section")
        self.assertIsNotNone(ng, "Missing NG+ / 11-Ending Gallery section")
        assert ru is not None and ng is not None
        self.assertIsNotNone(re.search(r"(?:>=\s*70|≥\s*70|70\s*以上|70\+)", ru.raw_text))
        self.assertIsNotNone(re.search(r"(?:New\s*Game\+|NG\+|二周目)", ng.raw_text, re.IGNORECASE))
        self.assertIsNotNone(re.search(r"TOPIK", ng.raw_text, re.IGNORECASE))


# ===========================================================================
# F15 — Master Speed-Proofread Assembly, TC Purity & Zero Placeholders (5 tests)
# ===========================================================================


class TestF15Boundaries(RooftopTier2Base):
    def test_f15_b1_zero_simplified_chinese_leaks_whole_document(self) -> None:
        violations = qa_parser.detect_simplified_chinese(self.doc.raw_text)
        preview = [f"L{v['line']}:{v['col']} '{v['char']}' ({v['codepoint']}) in «{v['context']}»" for v in violations[:12]]
        self.assertEqual(violations, [], f"Simplified Chinese leaks detected ({len(violations)} total): {preview}")

    def test_f15_b2_sc_detector_zero_fp_and_true_positive_self_check(self) -> None:
        # 1. Zero false positives on Taiwan TC + Korean Hanja + Hangul + genuine homographs + pixel-twins
        safe_corpus = (
            "《屋塔房的言語》河敏俊 徐道允 姜泰賢 白延宇 厚岩洞 境界別墅 縫隙咖啡館 百年書庫 "
            "進退兩難 同苦同樂 一片丹心 姜台后干面里系制表余松范采云著裡裏么丰藏返适种胜据筑 "
            "着温黄户强却内册丢叙冲况净凉减凑没别宫吕吴兑悦脱税蜕抛剥静虚嘘彦禄刹厦卧猫猪烟兹摇遥瑶谣争挣睁狰横凛删匀咏哟够奥晋渊滚秃舆荫葱 "
            "옥탑방의 말 하민준 서도윤 강태현 백연우 진퇴양난 -건만"
        )
        fp = qa_parser.detect_simplified_chinese(safe_corpus)
        self.assertEqual(fp, [], f"SC detector produced false positives on safe Taiwan TC corpus: {fp}")

        # 2. 100% recall on strictly Simplified-only characters (including archaic-Big5 SC chars!)
        must_catch = "复异气机极听体万与简这说们为进国语韩门开关时间觉现实发启凭厨叠娱妆夹颊侠狭峡挟陕脚决"
        caught_chars = {v["char"] for v in qa_parser.detect_simplified_chinese(must_catch)}
        missed = [c for c in must_catch if c not in caught_chars]
        self.assertEqual(missed, [], f"SC detector FAILED to catch strictly Simplified characters: {missed}")

    def test_f15_b3_zero_placeholders_todos_or_truncation_markers(self) -> None:
        stub_re = re.compile(r"(?:\b(?:TODO|TBD|FIXME|XXX)\b|待補|待寫|待完成|略去|（略）|\(略\)|此處省略|\[INSERT)", re.IGNORECASE)
        hits: list[str] = []
        for lineno, line in enumerate(self.doc.lines, start=1):
            m = stub_re.search(line)
            if m:
                hits.append(f"L{lineno}: '{m.group(0)}'")
        self.assertEqual(hits, [], f"Placeholder/TODO/truncation markers found: {hits}")

    def test_f15_b4_utf8_integrity_no_mojibake_balanced_code_fences(self) -> None:
        self.assertNotIn("\ufffd", self.doc.raw_text, "UTF-8 replacement character U+FFFD (mojibake) found")
        self.assertNotIn("\x00", self.doc.raw_text, "Null byte found in document")
        self.assertEqual(self.doc.unbalanced_fence_count, 0, "Unbalanced triple-backtick code fences detected")

    def test_f15_b5_master_toc_and_zero_empty_leaf_sections(self) -> None:
        self.assertIsNotNone(self.doc.h1_title, "Missing top-level H1 title")
        self.assertTrue(self.doc.toc_text.strip(), "Missing TOC")
        empty_leaves: list[str] = []
        for bid, beat in self.doc.beats.items():
            if len(beat.raw_text.strip()) < 80:
                empty_leaves.append(bid)
        for sid, slot in self.doc.ft_slots.items():
            if len(slot.raw_text.strip()) < 80:
                empty_leaves.append(sid)
        for eid, end in self.doc.endings.items():
            if len(end.raw_text.strip()) < 80:
                empty_leaves.append(eid)
        self.assertEqual(empty_leaves, [], f"Empty/stub leaf sections detected: {empty_leaves}")


if __name__ == "__main__":
    unittest.main()
