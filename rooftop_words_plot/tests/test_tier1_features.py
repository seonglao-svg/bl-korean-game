"""Tier 1 — Feature Coverage Verification Suite (`test_tier1_features.py`).

Covers all 15 items in PROJECT.md § Feature Inventory with 5 distinct, genuine
requirement-driven tests per feature (15 × 5 = 75 tests).
"""

from __future__ import annotations

import re
import unittest

import qa_parser


class RooftopTier1Base(unittest.TestCase):
    doc: qa_parser.ParsedDocument

    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = qa_parser.get_document()

    def assertRegexAny(self, text: str, pattern: str, msg: str) -> None:
        self.assertIsNotNone(re.search(pattern, text, re.IGNORECASE), msg)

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

    def require_ending(self, eid: str) -> qa_parser.ParsedEnding:
        end = self.doc.endings.get(eid)
        self.assertIsNotNone(end, f"Missing Ending {eid}")
        assert end is not None
        return end


# ===========================================================================
# F01 — Unified Pre-Story (The Night of the Broken Clause) & 5 Magic Rules
# ===========================================================================


class TestF01PreStoryAndMagicRules(RooftopTier1Base):
    def test_f01_01_night_of_broken_clause_premise(self) -> None:
        wb = self.doc.world_bible_text
        full = self.doc.raw_text
        self.assertRegexAny(
            wb,
            r"(?:破約之夜|Broken\s+Clause|禁忌契約|毀約之夜)",
            "World Bible must establish The Night of the Broken Clause / forbidden contract premise.",
        )
        self.assertRegexAny(
            full,
            r"(?:無所屬言靈師|무소속\s*언령사)",
            "Document must identify protagonist's pre-story role as 無所屬言靈師 (무소속 언령사).",
        )
        self.assertRegexAny(
            wb,
            r"(?:記憶.*封印|封印.*記憶|失憶)",
            "Pre-story must establish sealed memories.",
        )
        self.assertRegexAny(
            wb,
            r"(?:韓語.*封印|語言.*封印|流利度.*封印|韓語能力)",
            "Pre-story must establish sealed Korean fluency.",
        )

    def test_f01_02_all_four_lis_interlocked_in_prestory(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(
            wb, r"(?:結界公會|결계\s*길드|結界奔走者|결계\s*주자)", "Pre-story must include Minjun's Ward Guild rescue."
        )
        self.assertRegexAny(
            wb, r"(?:緊急封印契約|긴급\s*봉인\s*계약서|守帳人|장부지기)", "Pre-story must include Doyun's Emergency Seal & toll."
        )
        self.assertRegexAny(
            wb, r"(?:契約局|계약국).*(?:逮捕|銷毀|燒毀|檔案|公文)", "Pre-story must include Taehyun burning the Bureau arrest file."
        )
        self.assertRegexAny(
            wb, r"(?:百年|100\s*年|100년).*(?:靈魂|境界|時間|壽命|代價|拉回)", "Pre-story must include Yeonwoo's 100-year soul stake."
        )

    def test_f01_03_eonryeong_and_threshold_house_rules(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"(?:언령|言靈|Word-Soul)", "World Bible must define 언령 (Word-Soul).")
        self.assertRegexAny(wb, r"(?:경계의\s*옥탑방|境界屋塔房|Threshold\s+House)", "World Bible must define Threshold House.")
        self.assertRegexAny(wb, r"(?:共鳴|Resonance)", "World Bible must define Resonance Alignment / Act 3 Resonance Spike.")
        self.assertRegexAny(wb, r"(?:隱蔽|Concealment|隱藏結界|隱形)", "World Bible must define Threshold Concealment rule.")

    def test_f01_04_four_register_pillars_and_korean_only_rule(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(
            wb,
            r"(?:四語階|四支柱|Four-Register|契約支柱|四種語階)",
            "World Bible must define the Four-Register Contract Pillars magic rule.",
        )
        self.assertRegexAny(
            wb,
            r"(?:純韓語|Korean-Only|魂器|Soul-Vessel|只說韓語|僅能.*韓語)",
            "World Bible must define the Soul-Vessel Korean-Only magic rule.",
        )

    def test_f01_05_breaking_vs_rewriting_contract_rule(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(
            wb,
            r"(?:毀約|破壞契約|Breaking).*(?:重寫|改寫|Rewriting)|(?:重寫|改寫|Rewriting).*(?:毀約|破壞契約|Breaking)",
            "World Bible must define the 5th magic rule: Breaking vs. Rewriting a contract.",
        )


# ===========================================================================
# F02 — Canonical Cast, Visual Continuity & Proper-Noun Glossary
# ===========================================================================


class TestF02CanonicalCastVisualsAndGlossary(RooftopTier1Base):
    def test_f02_01_canonical_title_and_location_names(self) -> None:
        text = self.doc.raw_text
        required = [
            ("屋塔房的言語", r"屋塔房的言語"),
            ("옥탑방의 말", r"옥탑방의\s*말"),
            ("厚岩洞 / 후암동", r"厚岩洞.*후암동|후암동.*厚岩洞"),
            ("N서울타워 / 南山首爾塔", r"N서울타워|南山首爾塔"),
            ("境界別墅 / 경계빌라", r"境界別墅.*경계빌라|경계빌라.*境界別墅"),
            ("境界屋塔房 / 경계의 옥탑방", r"境界屋塔房.*경계의\s*옥탑방|경계의\s*옥탑방.*境界屋塔房"),
            ("縫隙咖啡館 / 카페 틈", r"縫隙咖啡館.*카페\s*틈|카페\s*틈.*縫隙咖啡館"),
            ("百年書庫 / 백년서고", r"百年書庫.*백년서고|백년서고.*百年書庫"),
        ]
        for label, pat in required:
            self.assertRegexAny(text, pat, f"Missing canonical proper noun: {label}")

    def test_f02_02_minjun_canonical_profile_and_visuals(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIn("河敏俊", wb, "World Bible missing 河敏俊")
        self.assertIn("하민준", wb, "World Bible missing 하민준")
        self.assertRegexAny(wb, r"(?:동갑|同齡)", "Minjun profile missing 동갑 / 同齡")
        self.assertIn("반말", wb, "Minjun profile missing 반말")
        self.assertRegexAny(wb, r"(?:連帽衫|帽T|hoodie|奶油|琥珀)", "Minjun profile missing visual motif")
        self.assertRegexAny(wb, r"(?:結界奔走者|결계\s*주자|Ward-Runner)", "Minjun profile missing Ward-Runner lore")

    def test_f02_03_doyun_canonical_profile_and_visuals(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIn("徐道允", wb, "World Bible missing 徐道允")
        self.assertIn("서도윤", wb, "World Bible missing 서도윤")
        self.assertRegexAny(wb, r"(?:형|哥)", "Doyun profile missing 형")
        self.assertIn("해요체", wb, "Doyun profile missing 해요체")
        self.assertRegexAny(wb, r"(?:亞麻|圍裙|linen|apron|森林綠|深青)", "Doyun profile missing visual motif")
        self.assertRegexAny(wb, r"(?:守帳人|장부지기|Ledger\s+Keeper)", "Doyun profile missing Ledger Keeper lore")

    def test_f02_04_taehyun_canonical_profile_and_visuals(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIn("姜泰賢", wb, "World Bible missing 姜泰賢")
        self.assertIn("강태현", wb, "World Bible missing 강태현")
        self.assertRegexAny(wb, r"(?:대표님|代表)", "Taehyun profile missing 대표님")
        self.assertIn("하십시오체", wb, "Taehyun profile missing 하십시오체")
        self.assertIn("높임말", wb, "Taehyun profile missing 높임말")
        self.assertRegexAny(wb, r"(?:銀框|眼鏡|西裝|glasses|suit|袖扣)", "Taehyun profile missing visual motif")
        self.assertRegexAny(wb, r"(?:契約局長|계약국|Contract\s+Bureau)", "Taehyun profile missing Contract Bureau lore")

    def test_f02_05_yeonwoo_canonical_profile_and_protagonist_pov(self) -> None:
        wb = self.doc.world_bible_text
        self.assertIn("白延宇", wb, "World Bible missing 白延宇")
        self.assertIn("백연우", wb, "World Bible missing 백연우")
        self.assertRegexAny(wb, r"(?:미스터리|神祕|神秘)", "Yeonwoo profile missing 미스터리")
        self.assertIn("문어체", wb, "Yeonwoo profile missing 문어체")
        self.assertIn("해라체", wb, "Yeonwoo profile missing 해라체")
        self.assertRegexAny(wb, r"(?:銀灰|韓服|매듭\s*단추|黃銅油燈|油燈|lantern)", "Yeonwoo profile missing visual motif")
        self.assertRegexAny(wb, r"(?:「你」|第二人稱|\[이름\]\s*씨)", "World Bible missing male 2nd-person POV 「你」")


# ===========================================================================
# F03 — 12-Volume Yonsei 1-1..6-2 & TOPIK 1–6 Master Curriculum Spine
# ===========================================================================


class TestF03YonseiTopikCurriculumSpine(RooftopTier1Base):
    def test_f03_01_all_6_acts_and_24_chapters_present(self) -> None:
        self.assertEqual(sorted(self.doc.acts.keys()), [1, 2, 3, 4, 5, 6], "Must contain exact Acts 1..6")
        self.assertEqual(
            sorted(self.doc.chapters.keys()),
            list(range(1, 25)),
            "Must contain exact Chapters 1..24",
        )
        for act_num, expected_chs in qa_parser.EXPECTED_CHAPTERS_PER_ACT.items():
            self.assertEqual(
                tuple(self.doc.acts[act_num].chapter_nums),
                expected_chs,
                f"Act {act_num} must contain chapters {expected_chs}",
            )

    def test_f03_02_all_12_yonsei_half_books_and_topik_1_to_6_mapped(self) -> None:
        expected_books = [f"{a}-{h}" for a in range(1, 7) for h in (1, 2)]
        found_books = [self.doc.chapters[c].half_book for c in range(1, 25)]
        for book in expected_books:
            self.assertEqual(
                found_books.count(book),
                2,
                f"Yonsei half-book {book} must map to exactly 2 chapters (found {found_books.count(book)})",
            )
        for ch_num in range(1, 25):
            expected_topik = (ch_num - 1) // 4 + 1
            self.assertEqual(
                self.doc.chapters[ch_num].topik_level,
                expected_topik,
                f"Chapter {ch_num} must align with TOPIK {expected_topik}",
            )

    def test_f03_03_all_33_blueprint_checkpoints_in_assigned_acts(self) -> None:
        missing: list[str] = []
        for cp in qa_parser.BLUEPRINT_33_CHECKPOINTS:
            act = self.doc.acts.get(cp.act_num)
            if act is None or not qa_parser.check_blueprint_checkpoint(cp.cp_id, act.raw_text):
                missing.append(f"{cp.cp_id} ({cp.label}) in Act {cp.act_num}")
        self.assertEqual(missing, [], f"Missing Blueprint §5 checkpoints in assigned Acts: {missing}")

    def test_f03_04_topik_writing_and_lexical_tiers_cataloged(self) -> None:
        full = self.doc.raw_text
        self.assertRegexAny(full, r"(?:Q51|51\s*[~–\-]\s*53|51\s*[~–\-]\s*54)", "Missing TOPIK II Q51–54 writing targets")
        self.assertIn("관용어", full, "Missing 관용어 (idioms) tier")
        self.assertIn("속담", full, "Missing 속담 (proverbs) tier")
        self.assertIn("사자성어", full, "Missing 사자성어 (four-character idioms) tier")
        self.assertRegexAny(full, r"(?:800|1,?500|2,?000|10,?635|NIKL)", "Missing TOPIK/NIKL vocabulary progression")

    def test_f03_05_yonsei_cross_reference_and_mistake_bank(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"연세\s*한국어", "World Bible must reference Classic 연세 한국어")
        self.assertRegexAny(wb, r"(?:새\s*연세한국어|60\s*(?:單元|課|units))", "World Bible must cross-reference 새 연세한국어 or 60-unit spine")
        self.assertRegexAny(wb, r"(?:오답\s*노트|Mistake\s+Queue|錯題佇列|錯題庫|易錯)", "World Bible must document Mistake Queue / error-trap bank")


# ===========================================================================
# F04 — 4-Register Progressive Scaffolding Matrix
# ===========================================================================


class TestF04FourRegisterScaffolding(RooftopTier1Base):
    def test_f04_01_all_four_registers_mapped_to_lis(self) -> None:
        wb = self.doc.world_bible_text
        for reg in ("반말", "해요체", "하십시오체", "높임말", "문어체", "해라체"):
            self.assertIn(reg, wb, f"World Bible missing speech register {reg}")

    def test_f04_02_all_four_lis_active_in_every_act(self) -> None:
        for act_num in range(1, 7):
            act = self.doc.acts.get(act_num)
            self.assertIsNotNone(act, f"Missing Act {act_num}")
            assert act is not None
            for li_id, aliases in qa_parser.LI_ALIASES.items():
                self.assertTrue(
                    any(a in act.raw_text for a in aliases),
                    f"LI '{li_id}' missing from Act {act_num} (all 4 LIs/registers must stay active)",
                )

    def test_f04_03_beginner_guardrails_documented_for_acts_1_2(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(
            wb,
            r"(?:Mirror\s+Rule|鏡像法則|Micro-Epigram|微格言|Dual-Echo|雙重回聲|初級護欄|護欄)",
            "World Bible must document Acts 1–2 Beginner Guardrails (Mirror / Micro-Epigram / Dual-Echo).",
        )

    def test_f04_04_intermediate_register_tension_in_acts_3_4(self) -> None:
        act3_4 = (self.doc.acts[3].clean_text if 3 in self.doc.acts else "") + "\n" + (
            self.doc.acts[4].clean_text if 4 in self.doc.acts else ""
        )
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP17", act3_4),
            "Acts 3–4 must deploy polite boundary hedging (곤란할 것 같은데요).",
        )
        self.assertRegexAny(act3_4, r"하십시오체", "Acts 3–4 must feature formal register tension.")

    def test_f04_05_act6_full_code_switching_and_taehyun_mal_noki(self) -> None:
        act6 = self.doc.acts.get(6)
        self.assertIsNotNone(act6, "Missing Act 6")
        assert act6 is not None
        self.assertRegexAny(
            act6.raw_text,
            r"(?:語階切換|四語階|code-switching|四種語階|語階轉換)",
            "Act 6 must feature full 4-register code-switching.",
        )
        self.assertRegexAny(
            act6.raw_text,
            r"(?:말\s*놓기|改說平語|放下敬語|하십시오체\s*[→\-–>]+\s*반말)",
            "Act 6 must include Taehyun's 말 놓기 (formal-to-casual) payoff.",
        )


# ===========================================================================
# F05 — Player Mode vs. Game Master Mode Separation & MiniMax H3 Schema
# ===========================================================================


class TestF05PlayerVsGMAndMiniMaxSchema(RooftopTier1Base):
    def test_f05_01_player_vs_gm_mode_contract_specified(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"Player\s*Mode", "World Bible must specify Player Mode.")
        self.assertRegexAny(wb, r"(?:Game\s*Master|GM\s*製作註記|GM\s*Mode)", "World Bible must specify Game Master Mode.")
        self.assertRegexAny(wb, r"(?:完全隱藏|隱藏|zero\s+numbers|不顯示)", "World Bible must specify hidden numbers/HUD in Player Mode.")
        self.assertRegexAny(wb, r"(?:MiniMax\s*H3|H3\s*Preset)", "World Bible must document MiniMax H3 cutscene schema.")

    def test_f05_02_all_20_beats_have_required_template_blocks(self) -> None:
        self.assertEqual(len(self.doc.beats), 20, f"Expected 20 Main Beats, found {len(self.doc.beats)}")
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.doc.beats.get(bid)
            self.assertIsNotNone(beat, f"Missing Beat {bid}")
            assert beat is not None
            self.assertTrue(beat.summary_text, f"{bid} missing 【速讀劇情摘要】")
            self.assertTrue(beat.dialogue_text, f"{bid} missing 【Dialogue-First 演出劇本】")
            self.assertTrue(beat.choice_text, f"{bid} missing 【關鍵韓語抉擇點】")
            self.assertTrue(beat.gm_note_text, f"{bid} missing > [!NOTE] GM 製作註記")

    def test_f05_03_gm_notes_have_all_mandatory_fields(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.doc.beats.get(bid)
            self.assertIsNotNone(beat, f"Missing Beat {bid}")
            assert beat is not None
            self.assertIsNotNone(beat.gm_yonsei_unit, f"{bid} GM Note missing Yonsei Unit")
            self.assertIsNotNone(beat.gm_topik_level, f"{bid} GM Note missing TOPIK Level")
            self.assertIsNotNone(beat.gm_target_grammar, f"{bid} GM Note missing Target Grammar")
            self.assertIsNotNone(beat.gm_culture_note, f"{bid} GM Note missing Culture Note")
            self.assertIsNotNone(beat.gm_stage_mood_raw, f"{bid} GM Note missing Stage Mood & H3 Preset")
            self.assertIsNotNone(beat.gm_shared_base_raw, f"{bid} GM Note missing Shared Base Delta")
            self.assertTrue(beat.gm_video_cues, f"{bid} GM Note missing Video Cue IDs")

    def test_f05_04_all_5_minimax_h3_presets_deployed(self) -> None:
        used_presets: set[str] = set()
        for beat in self.doc.beats.values():
            used_presets.update(beat.gm_h3_presets)
        missing = qa_parser.VALID_H3_PRESETS - used_presets
        self.assertEqual(
            missing,
            set(),
            f"All 5 MiniMax H3 presets must be deployed across beats; missing: {sorted(missing)}",
        )

    def test_f05_05_inline_gloss_and_video_cues_deployed_across_acts(self) -> None:
        for act_num in range(1, 7):
            gloss_cnt = sum(1 for g in self.doc.gloss_tokens if g.act_num == act_num)
            cue_cnt = sum(
                1
                for vc in self.doc.video_cues
                if vc.act_num == act_num and not vc.is_schema_pattern and vc.is_valid_ascii
            )
            self.assertGreaterEqual(
                gloss_cnt, 10, f"Act {act_num} must contain >= 10 [[gloss]] tokens (found {gloss_cnt})"
            )
            self.assertGreaterEqual(
                cue_cnt, 8, f"Act {act_num} must contain >= 8 valid .mp4 Video Cue IDs (found {cue_cnt})"
            )


# ===========================================================================
# F06 — Scarcity-Driven Affinity Economy & Strict Max-2 LI Cap
# ===========================================================================


class TestF06ScarcityAffinityEconomy(RooftopTier1Base):
    def test_f06_01_20_main_beats_and_act_distribution(self) -> None:
        expected_ids = [f"B{n:02d}" for n in range(1, 21)]
        self.assertEqual(sorted(self.doc.beats.keys()), expected_ids, "Must have exact Main Beats B01–B20")
        for act_num, expected_cnt in qa_parser.EXPECTED_BEATS_PER_ACT.items():
            actual = len(self.doc.acts[act_num].beat_ids) if act_num in self.doc.acts else 0
            self.assertEqual(actual, expected_cnt, f"Act {act_num} expected {expected_cnt} Main Beats, got {actual}")

    def test_f06_02_16_free_time_slots_and_act_distribution(self) -> None:
        expected_ids = [f"FT-{n:02d}" for n in range(1, 17)]
        self.assertEqual(sorted(self.doc.ft_slots.keys()), expected_ids, "Must have exact Free-Time Slots FT-01–FT-16")
        for act_num, expected_cnt in qa_parser.EXPECTED_SLOTS_PER_ACT.items():
            actual = len(self.doc.acts[act_num].slot_ids) if act_num in self.doc.acts else 0
            self.assertEqual(actual, expected_cnt, f"Act {act_num} expected {expected_cnt} FT Slots, got {actual}")

    def test_f06_03_threshold_100_and_max_2_li_cap_documented(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"100", "World Bible must document Ending threshold 100")
        self.assertRegexAny(wb, r"(?:20\s*\+\s*8\s*[×x*]\s*10|8\s*(?:個|次)?\s*(?:自由時間|Free-Time|時段))", "Must document 20 + 8×10 = 100 math")
        self.assertRegexAny(wb, r"(?:最多\s*2\s*位|Max-2|至多\s*2\s*位|0\s*/\s*969|雙\s*LI\s*上限)", "Must document Strict Max-2 LI Cap")

    def test_f06_04_capped_mistake_redemption_3_plus_7_ceiling(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"\+3", "World Bible must document +3 immediate mistake affinity")
        self.assertRegexAny(wb, r"\+7", "World Bible must document +7 capped callback redemption")
        self.assertRegexAny(wb, r"(?:\+10|上限\s*10|天花板|hard\s+ceiling|Capped\s+Scaffolded)", "World Bible must document +10 hard ceiling / Capped Scaffolded Re-Queue")
        self.assertRegexAny(wb, r"remainingPts\s*[：:=]?\s*0", "World Bible must document Main Beat remainingPts: 0")

    def test_f06_05_act1_scarcity_foreshadowing_and_predawn_window(self) -> None:
        act1 = self.doc.acts.get(1)
        self.assertIsNotNone(act1, "Missing Act 1")
        assert act1 is not None
        self.assertRegexAny(
            act1.raw_text,
            r"(?:一個晚上|只能陪|有限|時間不多|無法分身|稀缺|抉擇|同一時間)",
            "Act 1 must include diegetic scarcity foreshadowing.",
        )
        self.assertIsNotNone(
            self.doc.pre_dawn_window,
            "Act 6 Ch. 21 must include the Pre-Dawn Callback Window section.",
        )


# ===========================================================================
# F07 — Acts 1–2 Pure Daily-Life Comedy & Beginner Korean
# ===========================================================================


class TestF07Acts1And2DailyComedy(RooftopTier1Base):
    def test_f07_01_acts_1_2_structure_and_rooftop_opening(self) -> None:
        act1 = self.doc.acts.get(1)
        act2 = self.doc.acts.get(2)
        self.assertIsNotNone(act1)
        self.assertIsNotNone(act2)
        assert act1 is not None and act2 is not None
        self.assertEqual(act1.beat_ids, ["B01", "B02", "B03"])
        self.assertEqual(act2.beat_ids, ["B04", "B05", "B06"])
        self.assertEqual(act1.slot_ids, ["FT-01", "FT-02", "FT-03"])
        self.assertEqual(act2.slot_ids, ["FT-04", "FT-05", "FT-06"])
        b01 = self.doc.beats.get("B01")
        self.assertIsNotNone(b01)
        assert b01 is not None
        self.assertRegexAny(b01.raw_text, r"(?:옥탑방|屋塔房)", "B01 must open on the Seoul rooftop")
        self.assertRegexAny(b01.raw_text, r"(?:記憶|失憶|想不起來|醒來)", "B01 must establish waking up with missing memories")

    def test_f07_02_act1_ramyeon_cafe_and_taehyun_banmal_comedy(self) -> None:
        act1_txt = self.doc.acts[1].clean_text
        self.assertRegexAny(act1_txt, r"(?:라면|泡麵|拉麵)", "Act 1 must include ramyeon cooking comedy")
        self.assertRegexAny(act1_txt, r"(?:카페\s*틈|縫隙咖啡館|咖啡)", "Act 1 must include downstairs café shift")
        self.assertRegexAny(act1_txt, r"(?:강태현|姜泰賢)", "Act 1 must include Taehyun")
        self.assertRegexAny(act1_txt, r"(?:반말|平語)", "Act 1 must include accidental 반말 comedy with Taehyun")

    def test_f07_03_act1_yonsei_1_topics_coverage(self) -> None:
        act1_txt = self.doc.acts[1].clean_text
        for domain in ("act1_numbers_time", "act1_shopping", "act1_transport", "act1_phone", "act1_weather"):
            pat = qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS[domain]
            self.assertIsNotNone(pat.search(act1_txt), f"Act 1 missing Yonsei 1 topical domain: {domain}")

    def test_f07_04_act2_clinic_zero_trauma_and_ward_office_clues(self) -> None:
        act2_txt = self.doc.acts[2].clean_text
        self.assertRegexAny(act2_txt, r"(?:병원|의사|診所|醫院|檢查)", "Act 2 must include clinic/hospital visit")
        self.assertRegexAny(act2_txt, r"(?:無腦傷|沒有外傷|沒有腦震盪|無外傷|正常|zero\s+head\s+trauma)", "Act 2 clinic must drop 'zero head trauma' clue")
        self.assertRegexAny(act2_txt, r"(?:구청|區廳|戶政|住民中心|신분증|身分證|證件)", "Act 2 must include Ward Office / missing ID clue")

    def test_f07_05_act2_indirect_quotation_relay_and_errands(self) -> None:
        act2_txt = self.doc.acts[2].raw_text
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP11", act2_txt),
            "Act 2 must deploy indirect quotation (-다고/라고/자고 하다).",
        )
        self.assertRegexAny(act2_txt, r"(?:跑腿|採買|傳話|轉達|지하철|地鐵|심부름)", "Act 2 must feature neighborhood errands & message relay")


# ===========================================================================
# F08 — Organic Muffled Memory Flashbacks (Zero (?) Policy)
# ===========================================================================


class TestF08OrganicMemoryFlashbacks(RooftopTier1Base):
    def test_f08_01_all_4_muffled_flashbacks_in_acts_1_2(self) -> None:
        expected = {
            "FB-M1": (1, 3),
            "FB-M2": (2, 5),
            "FB-M3": (2, 7),
            "FB-M4": (2, 8),
        }
        for fb_id, (exp_act, exp_ch) in expected.items():
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing active flashback {fb_id} in Acts 1–2")
            assert fb is not None
            self.assertEqual(fb.act_num, exp_act, f"{fb_id} must be in Act {exp_act}, got Act {fb.act_num}")
            self.assertEqual(fb.ch_num, exp_ch, f"{fb_id} must be in Ch. {exp_ch}, got Ch. {fb.ch_num}")
            self.assertRegexAny(fb.raw_text, r"(?:muffled|模糊|悶響|低語)", f"{fb_id} must indicate muffled state")

    def test_f08_02_muffled_flashbacks_canonical_objects_and_whispers(self) -> None:
        checks = {
            "FB-M1": (r"(?:鑰匙圈|吊飾|結界牌|符牌|燙傷|傷疤|키링|화상)", r"(?:혼자|약속)"),
            "FB-M2": (r"(?:馬克杯|陶杯|裂痕|金繼|金補|金繕|머그|焦紙|燒紙)", r"(?:봉인|살아요|잊혀|미안해요)"),
            "FB-M3": (r"(?:袖扣|커프스|焦痕|燒焦|火漆|封蠟|樓梯間)", r"(?:서류|숨기겠습니다|도망치십시오)"),
            "FB-M4": (r"(?:雨|天窗|玻璃|符紙|符咒|부적|泡麵|收據)", r"(?:이름|사라지기|이쪽으로)"),
        }
        for fb_id, (obj_pat, echo_pat) in checks.items():
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing {fb_id}")
            assert fb is not None
            cleaned = qa_parser.strip_gloss_markers(fb.raw_text)
            self.assertRegexAny(cleaned, obj_pat, f"{fb_id} missing canonical physical trigger object")
            self.assertRegexAny(cleaned, echo_pat, f"{fb_id} missing canonical muffled Korean whisper")

    def test_f08_03_all_4_unmuffled_flashbacks_in_acts_3_5(self) -> None:
        expected = {
            "FB-C1": (3, {10, 11}),
            "FB-C2": (3, {12}),
            "FB-C3": (4, {14, 15}),
            "FB-C4": (5, {18, 19}),
        }
        for fb_id, (exp_act, exp_chs) in expected.items():
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing active unmuffled flashback {fb_id}")
            assert fb is not None
            self.assertEqual(fb.act_num, exp_act, f"{fb_id} must be in Act {exp_act}, got Act {fb.act_num}")
            self.assertIn(fb.ch_num, exp_chs, f"{fb_id} must be in Chapters {exp_chs}, got Ch. {fb.ch_num}")
            self.assertEqual(fb.li_id, fb.canonical_li_id, f"{fb_id} must map to LI '{fb.canonical_li_id}', got '{fb.li_id}'")
            self.assertRegexAny(fb.raw_text, r"(?:clear|清晰|解封|澄澈)", f"{fb_id} must indicate clear/unmuffled state")

    def test_f08_04_unmuffled_flashbacks_hook_a_payoffs(self) -> None:
        payoffs = {
            "FB-C1": r"(?:結界公會|결계\s*길드|處決|結界|奔走者|결계\s*주자)",
            "FB-C2": r"(?:緊急封印|긴급\s*봉인|守帳人|장부지기|午夜|代價)",
            "FB-C3": r"(?:契約局|계약국|逮捕|燒毀|銷毀|檔案|公文|서류)",
            "FB-C4": r"(?:百年|100\s*年|100년|靈魂|境界|경계|拉回)",
        }
        for fb_id, pat in payoffs.items():
            fb = self.doc.flashbacks.get(fb_id)
            self.assertIsNotNone(fb, f"Missing {fb_id}")
            assert fb is not None
            self.assertRegexAny(fb.raw_text, pat, f"{fb_id} missing Hook A backstory payoff")

    def test_f08_05_flashback_blocks_use_canonical_heading_and_lore_term(self) -> None:
        fb_beats = [b for b in self.doc.beats.values() if b.flashback_text]
        self.assertGreaterEqual(len(fb_beats), 8, f"Expected >= 8 beats with 【記憶碎片觸發】 (4 muffled + 4 clear), got {len(fb_beats)}")
        self.assertIn("기억의 조각", self.doc.raw_text, "Document must use canonical Korean lore term 기억의 조각")


# ===========================================================================
# F09 — Dialogue-First Learning Loop & Non-Blocking Mistake Recycling
# ===========================================================================


class TestF09DialogueFirstAndMistakeRecycling(RooftopTier1Base):
    def test_f09_01_all_20_beats_have_multiturn_korean_dialogue(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertGreaterEqual(beat.dialogue_turns, 2, f"{bid} must have >= 2 multi-turn Korean dialogue lines")
            self.assertGreaterEqual(len(beat.gloss_tokens), 1, f"{bid} must have >= 1 [[gloss]] token in dialogue")
            self.assertGreaterEqual(len(qa_parser.CJK_CHAR_RE.findall(beat.dialogue_text)), 10, f"{bid} dialogue missing Traditional Chinese translations")

    def test_f09_02_all_20_beats_have_pass_and_mistake_branches(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertTrue(beat.has_pass_branch, f"{bid} missing Natural Korean Pass branch")
            self.assertTrue(beat.has_mistake_branch, f"{bid} missing Mistake branch")

    def test_f09_03_all_20_beats_have_brand_new_callback_hooks(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            pat = re.compile(rf"^cb_main_{n:02d}_[a-z0-9_]+\.mp4$")
            matched = [c for c in beat.callback_cues if pat.match(c)]
            self.assertTrue(matched, f"{bid} missing canonical callback cue cb_main_{n:02d}_*.mp4")
            self.assertEqual(beat.choice_remaining_pts, 0, f"{bid} Main Beat callback must specify remainingPts: 0")

    def test_f09_04_all_16_ft_slots_have_4_li_dialogue_and_ft_cues(self) -> None:
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            for li_id in qa_parser.CANONICAL_LIS:
                entry = slot.li_entries.get(li_id)
                self.assertIsNotNone(entry, f"{sid} missing LI option '{li_id}'")
                assert entry is not None
                self.assertGreaterEqual(entry.dialogue_turns, 2, f"{sid}/{li_id} needs >= 2 Korean dialogue lines")
                self.assertGreaterEqual(len(entry.gloss_tokens), 1, f"{sid}/{li_id} needs >= 1 [[gloss]] token")
                self.assertTrue(entry.ft_cues, f"{sid}/{li_id} missing canonical ft_{n:02d}_{li_id}_*.mp4 cue")

    def test_f09_05_all_64_ft_options_have_pass_mistake_and_cb_cues(self) -> None:
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            for li_id in qa_parser.CANONICAL_LIS:
                entry = slot.li_entries.get(li_id)
                self.assertIsNotNone(entry, f"{sid} missing LI option '{li_id}'")
                assert entry is not None
                self.assertTrue(entry.has_pass_reaction, f"{sid}/{li_id} missing Pass reaction")
                self.assertTrue(entry.has_mistake_reaction, f"{sid}/{li_id} missing Mistake reaction")
                self.assertTrue(entry.cb_cues, f"{sid}/{li_id} missing canonical cb_{n:02d}_{li_id}_*.mp4 callback cue")


# ===========================================================================
# F10 — Act 3 Urban-Fantasy Pivot & Unmuffled Reminiscence
# ===========================================================================


class TestF10Act3FantasyPivotAndReminiscence(RooftopTier1Base):
    def test_f10_01_act3_structure_and_curriculum_alignment(self) -> None:
        act3 = self.doc.acts[3]
        self.assertEqual(act3.chapter_nums, [9, 10, 11, 12])
        self.assertEqual(act3.beat_ids, ["B07", "B08", "B09", "B10"])
        self.assertEqual(act3.slot_ids, ["FT-07", "FT-08", "FT-09"])
        self.assertEqual([self.doc.chapters[c].half_book for c in (9, 10, 11, 12)], ["3-1", "3-1", "3-2", "3-2"])

    def test_f10_02_frozen_rain_stormy_night_pivot(self) -> None:
        act3_txt = self.doc.acts[3].clean_text
        self.assertRegexAny(act3_txt, r"(?:暴雨|大雨|雨滴|雨水).*(?:凍結|停滯|靜止|凝結|懸停)|(?:凍結|停滯|靜止|凝結|懸停).*(?:雨|雨滴)", "Act 3 must depict frozen rain mid-air twist")
        self.assertRegexAny(act3_txt, r"(?:언령|言靈)", "Act 3 must reveal 언령 (Word-Soul)")
        self.assertRegexAny(act3_txt, r"(?:경계의\s*옥탑방|境界屋塔房)", "Act 3 must reveal Threshold House")

    def test_f10_03_act3_emotional_quotation_confrontations(self) -> None:
        act3_raw = self.doc.acts[3].raw_text
        for cp_id in ("CP18", "CP19", "CP20"):
            self.assertTrue(
                qa_parser.check_blueprint_checkpoint(cp_id, act3_raw),
                f"Act 3 missing emotional quotation checkpoint {cp_id}",
            )

    def test_f10_04_act3_reminiscence_and_boundary_hedging(self) -> None:
        act3_raw = self.doc.acts[3].raw_text
        for cp_id in ("CP13", "CP14", "CP15", "CP16", "CP17", "CP21", "CP22", "CP23"):
            self.assertTrue(
                qa_parser.check_blueprint_checkpoint(cp_id, act3_raw),
                f"Act 3 missing reminiscence/hedging/connector checkpoint {cp_id}",
            )

    def test_f10_05_act3_minjun_and_doyun_unmuffled_reveals(self) -> None:
        c1 = self.doc.flashbacks.get("FB-C1")
        c2 = self.doc.flashbacks.get("FB-C2")
        self.assertIsNotNone(c1, "Act 3 missing FB-C1 (Minjun unmuffled reveal)")
        self.assertIsNotNone(c2, "Act 3 missing FB-C2 (Doyun unmuffled reveal)")
        assert c1 is not None and c2 is not None
        self.assertEqual(c1.act_num, 3)
        self.assertEqual(c2.act_num, 3)


# ===========================================================================
# F11 — Act 4 Bureau/Guild Intrigue, Idioms & Persuasion
# ===========================================================================


class TestF11Act4BureauIntrigueAndIdioms(RooftopTier1Base):
    def test_f11_01_act4_structure_and_curriculum_alignment(self) -> None:
        act4 = self.doc.acts[4]
        self.assertEqual(act4.chapter_nums, [13, 14, 15, 16])
        self.assertEqual(act4.beat_ids, ["B11", "B12", "B13"])
        self.assertEqual(act4.slot_ids, ["FT-10", "FT-11", "FT-12"])
        self.assertEqual([self.doc.chapters[c].half_book for c in (13, 14, 15, 16)], ["4-1", "4-1", "4-2", "4-2"])

    def test_f11_02_act4_bureau_audit_and_ward_guild_hunt(self) -> None:
        act4_txt = self.doc.acts[4].clean_text
        self.assertRegexAny(
            act4_txt,
            r"(?:契約局|계약국)[\s\S]{0,60}(?:稽查|審查|Audit|調查)|(?:稽查|審查|Audit|調查)[\s\S]{0,60}(?:契約局|계약국)",
            "Act 4 must feature Contract Bureau Audit",
        )
        self.assertRegexAny(
            act4_txt,
            r"(?:結界公會|결계\s*길드)[\s\S]{0,60}(?:追獵|追捕|獵捕|獵手|圍捕|追蹤|hunt)|(?:追獵|追捕|獵捕|獵手|圍捕|追蹤|hunt)[\s\S]{0,60}(?:結界公會|결계\s*길드)",
            "Act 4 must feature Ward Guild hunt",
        )

    def test_f11_03_act4_seoul_anomaly_media_and_misin_omen_lore(self) -> None:
        act4_txt = self.doc.acts[4].clean_text
        self.assertIsNotNone(
            qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act4_media"].search(act4_txt),
            "Act 4 must include Seoul anomaly media/news reading",
        )
        self.assertRegexAny(act4_txt, r"(?:미신|迷信|凶兆|徵兆|夢兆|預兆)", "Act 4 must include Unit 7 미신 omen/dream lore")

    def test_f11_04_act4_taehyun_burned_warrant_reveal(self) -> None:
        c3 = self.doc.flashbacks.get("FB-C3")
        self.assertIsNotNone(c3, "Act 4 missing FB-C3 (Taehyun burned-warrant reveal)")
        assert c3 is not None
        self.assertEqual(c3.act_num, 4)
        self.assertRegexAny(c3.raw_text, r"(?:逮捕|燒毀|銷毀|檔案|公文|서류)", "FB-C3 must reveal burned arrest warrant")

    def test_f11_05_act4_nuance_grammar_idioms_and_sino_korean(self) -> None:
        act4_raw = self.doc.acts[4].raw_text
        for cp_id in ("CP24", "CP25", "CP26", "CP27", "CP28"):
            self.assertTrue(
                qa_parser.check_blueprint_checkpoint(cp_id, act4_raw),
                f"Act 4 missing Yonsei 4 checkpoint {cp_id}",
            )
        act4_clean = self.doc.acts[4].clean_text
        self.assertIsNotNone(
            qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act4_sino_korean"].search(act4_clean),
            "Act 4 must include Sino-Korean roots (한자어)",
        )
        self.assertIsNotNone(
            qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act4_persuasion"].search(act4_clean),
            "Act 4 must include persuasion discourse (설득/說服)",
        )


# ===========================================================================
# F12 — Act 5 Crisis, Sealed Ledger & TOPIK II Q51–53 Confessions
# ===========================================================================


class TestF12Act5CrisisSealedLedgerAndQ51_53(RooftopTier1Base):
    def test_f12_01_act5_structure_and_curriculum_alignment(self) -> None:
        act5 = self.doc.acts[5]
        self.assertEqual(act5.chapter_nums, [17, 18, 19, 20])
        self.assertEqual(act5.beat_ids, ["B14", "B15", "B16", "B17"])
        self.assertEqual(act5.slot_ids, ["FT-13", "FT-14", "FT-15"])
        self.assertEqual([self.doc.chapters[c].half_book for c in (17, 18, 19, 20)], ["5-1", "5-1", "5-2", "5-2"])

    def test_f12_02_act5_doyun_concealment_toll_collapse(self) -> None:
        act5_txt = self.doc.acts[5].clean_text
        self.assertRegexAny(act5_txt, r"(?:徐道允|서도윤).*(?:倒下|昏倒|崩潰|支撐不住|透支)|(?:倒下|昏倒|崩潰|透支).*(?:徐道允|서도윤)", "Act 5 must depict Doyun collapsing from daily concealment toll")
        self.assertRegexAny(act5_txt, r"(?:午夜|代價|隱蔽|守帳)", "Act 5 must tie Doyun's collapse to the midnight concealment toll")

    def test_f12_03_act5_yeonwoo_sealed_ledger_and_100_year_reveal(self) -> None:
        act5_txt = self.doc.acts[5].clean_text
        self.assertRegexAny(act5_txt, r"(?:封印帳簿|帳簿|Sealed\s+Ledger|장부)", "Act 5 must feature Yeonwoo opening the Sealed Ledger")
        c4 = self.doc.flashbacks.get("FB-C4")
        self.assertIsNotNone(c4, "Act 5 missing FB-C4 (Yeonwoo 100-year reveal)")
        assert c4 is not None
        self.assertEqual(c4.act_num, 5)
        self.assertRegexAny(c4.raw_text, r"(?:百年|100\s*年|100년)", "FB-C4 must reveal Yeonwoo's 100-year soul stake")

    def test_f12_04_act5_plain_style_proverbs_and_formal_grammar(self) -> None:
        act5_raw = self.doc.acts[5].raw_text
        for cp_id in ("CP29", "CP30", "CP31", "CP32"):
            self.assertTrue(
                qa_parser.check_blueprint_checkpoint(cp_id, act5_raw),
                f"Act 5 missing Yonsei 5 checkpoint {cp_id}",
            )

    def test_f12_05_act5_topik_q51_53_petitions_and_confessions(self) -> None:
        act5_clean = self.doc.acts[5].clean_text
        self.assertIsNotNone(
            qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act5_topik_q51_53"].search(act5_clean),
            "Act 5 must incorporate TOPIK II Q51–53 formal completions/petitions",
        )
        self.assertRegexAny(act5_clean, r"(?:告白|傾訴|表白|心意|請願|宣言)", "Act 5 must feature high-stakes confessions/Word-Soul declarations")


# ===========================================================================
# F13 — Act 6 Climax, Four-Pillar Contract Rewrite & Climax Standoff
# ===========================================================================


class TestF13Act6ClimaxRewriteAndStandoff(RooftopTier1Base):
    def test_f13_01_act6_structure_and_ft16_placement(self) -> None:
        act6 = self.doc.acts[6]
        self.assertEqual(act6.chapter_nums, [21, 22, 23, 24])
        self.assertEqual(act6.beat_ids, ["B18", "B19", "B20"])
        self.assertEqual(act6.slot_ids, ["FT-16"])
        ft16 = self.doc.ft_slots["FT-16"]
        self.assertEqual(ft16.ch_num, 21, f"FT-16 must be in Ch. 21, found Ch. {ft16.ch_num}")

    def test_f13_02_act6_dawn_siege_and_high_tribunal_debate(self) -> None:
        act6_txt = self.doc.acts[6].clean_text
        self.assertRegexAny(act6_txt, r"(?:黎明|拂曉|圍城|圍攻|Siege)", "Act 6 Ch. 22 must depict Dawn Bureau/Guild Siege")
        self.assertRegexAny(act6_txt, r"(?:最高審判庭|審判庭|High\s+Tribunal|法庭|辯論)", "Act 6 Ch. 23 must depict High Tribunal debate")

    def test_f13_03_act6_four_pillar_contract_rewrite(self) -> None:
        act6_txt = self.doc.acts[6].clean_text
        self.assertRegexAny(act6_txt, r"(?:四支柱|四語階|Four-Pillar).*(?:重寫|改寫|契約)|(?:契約重寫|重寫契約)", "Act 6 must resolve crisis via Four-Pillar Contract Rewrite")

    def test_f13_04_act6_sajaseongeo_and_literary_grammar(self) -> None:
        act6_raw = self.doc.acts[6].raw_text
        act6_clean = self.doc.acts[6].clean_text
        self.assertTrue(qa_parser.check_blueprint_checkpoint("CP33", act6_raw), "Act 6 missing 사자성어 checkpoint")
        for key in ("act6_geonman", "act6_ttareumida", "act6_jirado", "act6_eumyroseo"):
            self.assertIsNotNone(
                qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS[key].search(act6_clean),
                f"Act 6 missing F13 literary grammar form: {key}",
            )

    def test_f13_05_act6_climax_standoff_six_pair_mechanic(self) -> None:
        standoff = self.doc.standoff_section
        self.assertIsNotNone(standoff, "Act 6 must contain Climax Standoff section (진퇴양난)")
        assert standoff is not None
        self.assertRegexAny(standoff.raw_text, r"(?:진퇴양난|進退兩難)", "Climax Standoff must reference 진퇴양난")
        for eid in qa_parser.CANONICAL_DOUBLE_ENDINGS:
            self.assertIn(eid, standoff.raw_text, f"Climax Standoff must cross-link {eid}")


# ===========================================================================
# F14 — All 11 Unlockable Endings, Runner-Up Blessings & NG+
# ===========================================================================


class TestF14All11EndingsAndNGPlus(RooftopTier1Base):
    def test_f14_01_all_4_single_li_endings_in_ch24(self) -> None:
        for eid in qa_parser.CANONICAL_SINGLE_ENDINGS:
            self.assertIn(eid, self.doc.endings, f"Missing Single-LI ending section: {eid}")
        taehyun_end = self.doc.endings["single_taehyun"].raw_text
        self.assertRegexAny(taehyun_end, r"(?:말\s*놓기|Clause\s+Voided|條款作廢|平語|반말)", "single_taehyun must include 말 놓기 / Clause Voided payoff")

    def test_f14_02_all_6_double_li_endings_in_ch24(self) -> None:
        for eid in qa_parser.CANONICAL_DOUBLE_ENDINGS:
            self.assertIn(eid, self.doc.endings, f"Missing Double-LI ending section: {eid}")

    def test_f14_03_no_li_found_family_dual_variants(self) -> None:
        self.assertIn("none_found_family", self.doc.endings, "Missing none_found_family ending section")
        txt = self.doc.endings["none_found_family"].raw_text
        self.assertRegexAny(txt, r"(?:平均分配|均分|even-spread|4/4/4/4|60)", "none_found_family must cover even-spread variant")
        self.assertRegexAny(txt, r"(?:差一步|擦肩|near-miss|90|未達\s*100|惜敗)", "none_found_family must cover near-miss variant")

    def test_f14_04_dignified_runner_up_blessing_ge_70(self) -> None:
        ru = self.doc.runner_up_section
        self.assertIsNotNone(ru, "Missing Dignified Runner-Up Blessing section in Ch. 24")
        assert ru is not None
        self.assertRegexAny(ru.raw_text, r"(?:>=\s*70|≥\s*70|70\s*以上|70\+|達\s*70)", "Runner-Up Blessing must specify >= 70 threshold")

    def test_f14_05_11_ending_gallery_and_ng_plus(self) -> None:
        ng = self.doc.ng_plus_section
        self.assertIsNotNone(ng, "Missing 11-Ending Gallery & New Game+ section in Ch. 24")
        assert ng is not None
        self.assertRegexAny(ng.raw_text, r"(?:11.*結局|結局畫廊|結局圖鑑|11-Ending\s+Gallery)", "Missing 11-Ending Gallery")
        self.assertRegexAny(ng.raw_text, r"(?:New\s*Game\+|NG\+|二周目)", "Missing New Game+ / NG+")
        self.assertRegexAny(ng.raw_text, r"(?:TOPIK|熟練度|學習進度|文法掌握)", "NG+ must preserve TOPIK mastery")


# ===========================================================================
# F15 — Master Speed-Proofread Assembly & Production Readiness
# ===========================================================================


class TestF15MasterAssemblyAndSpeedProofread(RooftopTier1Base):
    def test_f15_01_top_header_and_navigable_toc(self) -> None:
        self.assertIsNotNone(self.doc.h1_title, "Document must start with a top-level H1 title")
        assert self.doc.h1_title is not None
        self.assertRegexAny(self.doc.h1_title, r"(?:屋塔房的言語|옥탑방의\s*말|Rooftop\s+Words)", "H1 title must contain canonical game title")
        toc = self.doc.toc_text
        self.assertTrue(toc.strip(), "Document must contain a navigable TOC")
        for act_num in range(1, 7):
            self.assertRegexAny(toc, rf"Act\s*{act_num}", f"TOC must reference Act {act_num}")
        self.assertRegexAny(toc, r"(?:世界觀|World\s*Bible|系統)", "TOC must reference World Bible / Systems")
        self.assertRegexAny(toc, r"(?:11\s*結局|結局|Endings)", "TOC must reference 11 Endings")

    def test_f15_02_monotonic_section_order_world_bible_to_ch24(self) -> None:
        for a in range(1, 7):
            self.assertIn(a, self.doc.acts, f"Missing Act {a}")
        act_lines = [self.doc.acts[a].start_line for a in range(1, 7)]
        self.assertEqual(act_lines, sorted(act_lines), "Acts 1..6 must appear in strictly ascending order")
        for c in range(1, 25):
            self.assertIn(c, self.doc.chapters, f"Missing Chapter {c}")
        ch_lines = [self.doc.chapters[c].start_line for c in range(1, 25)]
        self.assertEqual(ch_lines, sorted(ch_lines), "Chapters 1..24 must appear in strictly ascending order")
        beat_lines = [self.require_beat(f"B{n:02d}").start_line for n in range(1, 21)]
        self.assertEqual(beat_lines, sorted(beat_lines), "Beats B01..B20 must appear in strictly ascending order")
        ft_lines = [self.require_slot(f"FT-{n:02d}").start_line for n in range(1, 17)]
        self.assertEqual(ft_lines, sorted(ft_lines), "Free-Time Slots FT-01..FT-16 must appear in strictly ascending order")

    def test_f15_03_traditional_chinese_speed_proofread_summaries(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            cjk_cnt = len(qa_parser.CJK_CHAR_RE.findall(beat.summary_text))
            self.assertGreaterEqual(
                cjk_cnt, 30, f"{bid} 【速讀劇情摘要】 must have >= 30 Traditional Chinese chars (got {cjk_cnt})"
            )

    def test_f15_04_complete_production_video_cue_coverage(self) -> None:
        main_cues = {c for b in self.doc.beats.values() for c in b.main_cues}
        cb_main = {c for b in self.doc.beats.values() for c in b.callback_cues if c.startswith("cb_main_")}
        ft_cues = {c for s in self.doc.ft_slots.values() for e in s.li_entries.values() for c in e.ft_cues}
        cb_ft = {c for s in self.doc.ft_slots.values() for e in s.li_entries.values() for c in e.cb_cues}
        self.assertGreaterEqual(len(main_cues), 20, f"Expected >= 20 main beat cues, got {len(main_cues)}")
        self.assertGreaterEqual(len(cb_main), 20, f"Expected >= 20 cb_main_* cues, got {len(cb_main)}")
        self.assertGreaterEqual(len(ft_cues), 64, f"Expected >= 64 ft_* cues, got {len(ft_cues)}")
        self.assertGreaterEqual(len(cb_ft), 64, f"Expected >= 64 cb_<NN>_* cues, got {len(cb_ft)}")

    def test_f15_05_production_reference_checklists_present(self) -> None:
        wb = self.doc.world_bible_text
        self.assertRegexAny(wb, r"(?:專有名詞|角色|Glossary|Cast)", "Missing Cast/Proper-Noun reference checklist")
        self.assertRegexAny(wb, r"(?:延世|Yonsei).*(?:1-1|課綱|Curriculum)", "Missing 12-Volume Yonsei 1–6 Curriculum Map")
        self.assertRegexAny(wb, r"(?:好感經濟|Affinity|16\s*(?:個|次)?\s*(?:自由時間|Free-Time|時段))", "Missing 16-Slot Economy Spec")
        self.assertRegexAny(self.doc.raw_text, r"(?:11\s*結局|結局矩陣|Ending)", "Missing 11-Ending Matrix")


if __name__ == "__main__":
    unittest.main()
