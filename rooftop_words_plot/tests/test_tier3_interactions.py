"""Tier 3 — Cross-Feature Pairwise Interaction Suite (`test_tier3_interactions.py`).

Implements 26 pairwise interaction tests (>= 20 required) verifying contracts that
span two or more Feature Inventory items across Acts 1–6 and Chapter 24.
"""

from __future__ import annotations

import re
import unittest

import qa_parser


class RooftopTier3Base(unittest.TestCase):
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
# Group A: Flashback 1-to-1 Cross-Links (5 tests)
# ===========================================================================


class TestGroupAFlashbackCrossLinks(RooftopTier3Base):
    def test_t3_01_fb_minjun_m1_to_c1_crosslink(self) -> None:
        m1 = self.doc.flashbacks.get("FB-M1")
        c1 = self.doc.flashbacks.get("FB-C1")
        self.assertIsNotNone(m1, "Missing active FB-M1")
        self.assertIsNotNone(c1, "Missing active FB-C1")
        assert m1 is not None and c1 is not None
        self.assertEqual((m1.act_num, m1.ch_num, m1.kind, m1.li_id), (1, 3, "muffled", "minjun"))
        self.assertEqual(c1.act_num, 3)
        self.assertIn(c1.ch_num, (10, 11))
        self.assertEqual((c1.kind, c1.li_id), ("clear", "minjun"))
        self.assertLess(m1.start_offset, c1.start_offset)

        m1_clean = qa_parser.strip_gloss_markers(m1.raw_text)
        self.assertIsNotNone(re.search(r"(?:鑰匙圈|吊飾|結界牌|符牌|燙傷|傷疤|燒傷|키링|결계|화상)", m1_clean))
        self.assertIsNotNone(re.search(r"(?:혼자|약속)", m1_clean))

        c1_clean = qa_parser.strip_gloss_markers(c1.raw_text)
        self.assertIsNotNone(re.search(r"(?:結界公會|결계\s*길드|結界奔走者|결계\s*주자|處決|結界)", c1_clean))
        c1_scope = self.doc.beats[c1.beat_id].raw_text if c1.beat_id in self.doc.beats else c1.raw_text
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP13", c1_scope)
            or qa_parser.check_blueprint_checkpoint("CP14", c1_scope),
            "FB-C1 beat must pair with Act 3 reminiscence grammar (-더라 / -곤 하다)",
        )

    def test_t3_02_fb_doyun_m2_to_c2_crosslink(self) -> None:
        m2 = self.doc.flashbacks.get("FB-M2")
        c2 = self.doc.flashbacks.get("FB-C2")
        self.assertIsNotNone(m2, "Missing active FB-M2")
        self.assertIsNotNone(c2, "Missing active FB-C2")
        assert m2 is not None and c2 is not None
        self.assertEqual((m2.act_num, m2.ch_num, m2.kind, m2.li_id), (2, 5, "muffled", "doyun"))
        self.assertEqual((c2.act_num, c2.ch_num, c2.kind, c2.li_id), (3, 12, "clear", "doyun"))
        self.assertLess(m2.start_offset, c2.start_offset)

        m2_clean = qa_parser.strip_gloss_markers(m2.raw_text)
        self.assertIsNotNone(re.search(r"(?:馬克杯|陶杯|裂痕|金繼|金補|金繕|머그|燒紙|焦紙)", m2_clean))
        self.assertIsNotNone(re.search(r"(?:봉인|살아요|잊혀|미안해요)", m2_clean))

        c2_clean = qa_parser.strip_gloss_markers(c2.raw_text)
        self.assertIsNotNone(re.search(r"(?:守帳人|장부지기|緊急封印|긴급\s*봉인|午夜|代價|隱藏)", c2_clean))

    def test_t3_03_fb_taehyun_m3_to_c3_crosslink(self) -> None:
        m3 = self.doc.flashbacks.get("FB-M3")
        c3 = self.doc.flashbacks.get("FB-C3")
        self.assertIsNotNone(m3, "Missing active FB-M3")
        self.assertIsNotNone(c3, "Missing active FB-C3")
        assert m3 is not None and c3 is not None
        self.assertEqual((m3.act_num, m3.ch_num, m3.kind, m3.li_id), (2, 7, "muffled", "taehyun"))
        self.assertEqual(c3.act_num, 4)
        self.assertIn(c3.ch_num, (14, 15))
        self.assertEqual((c3.kind, c3.li_id), ("clear", "taehyun"))
        self.assertLess(m3.start_offset, c3.start_offset)

        m3_clean = qa_parser.strip_gloss_markers(m3.raw_text)
        self.assertIsNotNone(re.search(r"(?:袖扣|커프스|焦痕|燒焦|火漆|封蠟|樓梯間)", m3_clean))
        self.assertIsNotNone(re.search(r"(?:서류|숨기겠습니다|도망치십시오)", m3_clean))

        c3_clean = qa_parser.strip_gloss_markers(c3.raw_text)
        self.assertIsNotNone(re.search(r"(?:契約局|계약국|逮捕|檔案|公文|燒毀|銷毀|서류)", c3_clean))
        # Check Act 4 beat or flashback links with -는 바람에 or -는 척하다
        c3_scope = self.doc.beats[c3.beat_id].raw_text if c3.beat_id in self.doc.beats else c3.raw_text
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP24", c3_scope)
            or qa_parser.check_blueprint_checkpoint("CP26", c3_scope),
            "FB-C3 beat must link with Act 4 grammar (-는 바람에 / -는 척하다)",
        )

    def test_t3_04_fb_yeonwoo_m4_to_c4_crosslink(self) -> None:
        m4 = self.doc.flashbacks.get("FB-M4")
        c4 = self.doc.flashbacks.get("FB-C4")
        self.assertIsNotNone(m4, "Missing active FB-M4")
        self.assertIsNotNone(c4, "Missing active FB-C4")
        assert m4 is not None and c4 is not None
        self.assertEqual((m4.act_num, m4.ch_num, m4.kind, m4.li_id), (2, 8, "muffled", "yeonwoo"))
        self.assertEqual(c4.act_num, 5)
        self.assertIn(c4.ch_num, (18, 19))
        self.assertEqual((c4.kind, c4.li_id), ("clear", "yeonwoo"))
        self.assertLess(m4.start_offset, c4.start_offset)

        m4_clean = qa_parser.strip_gloss_markers(m4.raw_text)
        self.assertIsNotNone(re.search(r"(?:雨|天窗|玻璃|符紙|符咒|부적|泡麵|收據)", m4_clean))
        self.assertIsNotNone(re.search(r"(?:이름|사라지기|이쪽으로)", m4_clean))

        c4_clean = qa_parser.strip_gloss_markers(c4.raw_text)
        self.assertIsNotNone(re.search(r"(?:百年|100\s*年|100년|靈魂|境界|경계|拉回|償還)", c4_clean))
        c4_scope = self.doc.beats[c4.beat_id].raw_text if c4.beat_id in self.doc.beats else c4.raw_text
        self.assertTrue(
            qa_parser.check_blueprint_checkpoint("CP29", c4_scope)
            or qa_parser.check_blueprint_checkpoint("CP31", c4_scope),
            "FB-C4 beat must link with Act 5 grammar (-ㄴ다/는다 / -기 마련이다)",
        )

    def test_t3_05_flashback_bijection_and_gm_mood_sync(self) -> None:
        m_lis = [self.require_fb(f"FB-M{i}").li_id for i in range(1, 5)]
        c_lis = [self.require_fb(f"FB-C{i}").li_id for i in range(1, 5)]
        self.assertEqual(m_lis, list(qa_parser.CANONICAL_LIS), f"FB-M1..M4 bijection broken: {m_lis}")
        self.assertEqual(c_lis, list(qa_parser.CANONICAL_LIS), f"FB-C1..C4 bijection broken: {c_lis}")

        for i in range(1, 5):
            self.assertIn(self.require_fb(f"FB-M{i}").act_num, (1, 2))
            self.assertIn(self.require_fb(f"FB-C{i}").act_num, (3, 4, 5))

        for bid, beat in sorted(self.doc.beats.items()):
            if beat.flashback_text:
                self.assertNotIn(
                    qa_parser.FORBIDDEN_QMARK_TOKEN,
                    beat.flashback_text,
                    f"{bid} flashback block contains forbidden question-paren token",
                )
                self.assertTrue(
                    "flashback" in beat.gm_stage_moods or "magic" in beat.gm_stage_moods,
                    f"{bid} has 【記憶碎片觸發】 but GM Stage Mood ({beat.gm_stage_moods}) lacks flashback/magic",
                )


# ===========================================================================
# Group B: Free-Time Slot 4-LI Completeness, Distinctness & Callbacks (5 tests)
# ===========================================================================


class TestGroupBFreeTimeInteractions(RooftopTier3Base):
    def test_t3_06_all_16_ft_slots_4_li_completeness_and_registers(self) -> None:
        expected_reg = {
            "minjun": {"반말"},
            "doyun": {"해요체"},
            "taehyun": {"하십시오체", "높임말", "말 놓기"},
            "yeonwoo": {"문어체", "해라체"},
        }
        self.assertEqual(len(self.doc.ft_slots), 16)
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            self.assertEqual(set(slot.li_entries.keys()), set(qa_parser.CANONICAL_LIS), f"{sid} missing LI(s)")
            for li_id in qa_parser.CANONICAL_LIS:
                entry = slot.li_entries[li_id]
                self.assertTrue(
                    set(entry.register_mentions) & expected_reg[li_id],
                    f"{sid}:{li_id} missing expected register tag ({expected_reg[li_id]}), got {entry.register_mentions}",
                )

    def test_t3_07_ft_slot_distinct_hooks_korean_dialogue_and_prompts(self) -> None:
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            norm_hooks: set[str] = set()
            for li_id in qa_parser.CANONICAL_LIS:
                self.assertIn(li_id, slot.li_entries, f"{sid} missing LI '{li_id}'")
                entry = slot.li_entries[li_id]
                norm = re.sub(r"\s+", " ", entry.hook_text).strip()
                self.assertTrue(norm, f"{sid}:{li_id} missing evening hook")
                norm_hooks.add(norm)
                self.assertGreaterEqual(entry.dialogue_turns, 2, f"{sid}:{li_id} needs >= 2 Korean dialogue lines")
                self.assertGreaterEqual(len(entry.gloss_tokens), 1, f"{sid}:{li_id} needs >= 1 [[gloss]] token")
                self.assertTrue(entry.has_pivotal_prompt, f"{sid}:{li_id} missing pivotal Korean prompt")
            self.assertEqual(len(norm_hooks), 4, f"{sid} 4 LI evening hooks are not pairwise distinct")

    def test_t3_08_ft_slot_primary_and_callback_cues_distinct_and_unique(self) -> None:
        all_seen: dict[str, str] = {}
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            for li_id in qa_parser.CANONICAL_LIS:
                self.assertIn(li_id, slot.li_entries, f"{sid} missing LI '{li_id}'")
                entry = slot.li_entries[li_id]
                owner = f"{sid}:{li_id}"
                self.assertTrue(entry.ft_cues, f"{owner} missing primary cue ft_{n:02d}_{li_id}_*.mp4")
                self.assertTrue(entry.cb_cues, f"{owner} missing callback cue cb_{n:02d}_{li_id}_*.mp4")
                self.assertTrue(
                    set(entry.ft_cues).isdisjoint(set(entry.cb_cues)),
                    f"{owner} callback cue equals primary cue",
                )
                for cue in entry.ft_cues + entry.cb_cues:
                    self.assertNotIn(cue, all_seen, f"Duplicate FT/CB cue {cue} in {owner} and {all_seen.get(cue)}")
                    all_seen[cue] = owner
        self.assertGreaterEqual(len(all_seen), 128, f"Expected >= 128 globally unique FT+CB cues, got {len(all_seen)}")

    def test_t3_09_ft_slot_redemption_ceiling_consistent_across_64_entries(self) -> None:
        for n in range(1, 17):
            sid = f"FT-{n:02d}"
            slot = self.require_slot(sid)
            for li_id in qa_parser.CANONICAL_LIS:
                self.assertIn(li_id, slot.li_entries, f"{sid} missing LI '{li_id}'")
                entry = slot.li_entries[li_id]
                owner = f"{sid}:{li_id}"
                self.assertEqual(entry.pass_points, 10, f"{owner} Pass points must be +10 (got {entry.pass_points})")
                self.assertEqual(entry.mistake_points, 3, f"{owner} Mistake points must be +3 (got {entry.mistake_points})")
                self.assertEqual(entry.callback_points, 7, f"{owner} Callback points must be +7 (got {entry.callback_points})")
                self.assertEqual(
                    (entry.mistake_points or 0) + (entry.callback_points or 0),
                    10,
                    f"{owner} mistake + callback must equal 10",
                )
                if entry.max_points is not None:
                    self.assertLessEqual(entry.max_points, 10, f"{owner} max_points exceeds 10 ({entry.max_points})")

    def test_t3_10_ft_slot_act_distribution_and_predawn_window_linkage(self) -> None:
        expected_slots_by_act = {
            1: ["FT-01", "FT-02", "FT-03"],
            2: ["FT-04", "FT-05", "FT-06"],
            3: ["FT-07", "FT-08", "FT-09"],
            4: ["FT-10", "FT-11", "FT-12"],
            5: ["FT-13", "FT-14", "FT-15"],
            6: ["FT-16"],
        }
        for act_num, exp in expected_slots_by_act.items():
            self.assertEqual(self.doc.acts[act_num].slot_ids, exp, f"Act {act_num} FT slots mismatch")
        pd = self.doc.pre_dawn_window
        self.assertIsNotNone(pd, "Missing Act 6 Ch. 21 Pre-Dawn Callback Window")
        assert pd is not None
        ft16 = self.doc.ft_slots["FT-16"]
        ch22 = self.doc.chapters[22]
        self.assertLess(ft16.start_offset, pd.start_offset)
        self.assertLess(pd.start_offset, ch22.start_offset)


# ===========================================================================
# Group C: Main Beat Dialogue-First Ordering, GM Isolation & Base Counter (5 tests)
# ===========================================================================


class TestGroupCMainBeatInteractions(RooftopTier3Base):
    def test_t3_11_all_20_beats_enforce_strict_dialogue_first_order(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            for req in ("summary", "dialogue", "choice", "gm_note"):
                self.assertIn(req, beat.section_offsets, f"{bid} missing block '{req}'")
            offs = beat.section_offsets
            self.assertLess(offs["summary"], offs["dialogue"], f"{bid}: summary must precede dialogue")
            self.assertLess(offs["dialogue"], offs["choice"], f"{bid}: dialogue must precede choice (Dialogue-First)")
            self.assertLess(offs["choice"], offs["gm_note"], f"{bid}: choice must precede GM Note")
            if "flashback" in offs:
                self.assertLess(offs["summary"], offs["flashback"], f"{bid}: flashback must follow summary")
                self.assertLess(offs["flashback"], offs["gm_note"], f"{bid}: flashback must precede GM Note")

    def test_t3_12_all_20_beats_korean_dialogue_gloss_precedes_pivotal_choice(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertGreaterEqual(beat.dialogue_turns, 2, f"{bid} needs >= 2 Hangul dialogue turns")
            self.assertGreaterEqual(len(beat.gloss_tokens), 1, f"{bid} needs >= 1 [[gloss]] token")
            self.assertTrue(beat.has_pass_branch and beat.has_mistake_branch and beat.has_callback_hook, f"{bid} missing Pass/Mistake/Callback")
            self.assertEqual(beat.choice_remaining_pts, 0, f"{bid} Main Beat callback must be remainingPts: 0")
            self.assertTrue(set(beat.main_cues).isdisjoint(set(beat.callback_cues)), f"{bid} callback reuses primary cue")

    def test_t3_13_all_20_beats_shared_base_cumulative_counter_1_to_20(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            self.assertEqual(beat.gm_shared_base_delta, 1, f"{bid} GM Note must specify Shared Base Delta: +1")
            self.assertEqual(
                (beat.gm_cumulative_num, beat.gm_cumulative_den),
                (n, 20),
                f"{bid} GM Note cumulative counter must be {n}/20, got {beat.gm_cumulative_num}/{beat.gm_cumulative_den}",
            )

    def test_t3_14_all_20_beats_gm_metadata_aligns_with_act_and_cues(self) -> None:
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            act_num = beat.act_num
            self.assertEqual(beat.gm_topik_level, act_num, f"{bid} GM TOPIK Level ({beat.gm_topik_level}) != Act {act_num}")
            self.assertIsNotNone(beat.gm_yonsei_unit, f"{bid} missing GM Yonsei Unit")
            assert beat.gm_yonsei_unit is not None
            self.assertIsNotNone(
                re.search(rf"(?:{act_num}-[12]|연세\s*한국어\s*{act_num}|延世\s*{act_num}|Yonsei\s*{act_num})", beat.gm_yonsei_unit, re.IGNORECASE),
                f"{bid} GM Yonsei Unit '{beat.gm_yonsei_unit}' does not align with Act {act_num}",
            )
            self.assertIn(beat.gm_stage_mood, qa_parser.VALID_STAGE_MOODS, f"{bid} invalid GM Stage Mood")
            self.assertTrue(beat.gm_h3_presets, f"{bid} missing GM H3 presets")
            self.assertTrue(set(beat.gm_h3_presets).issubset(qa_parser.VALID_H3_PRESETS))
            self.assertTrue(beat.main_cues, f"{bid} missing primary act{act_num}_b{n:02d}_*.mp4 cue")
            for cue in beat.all_cues:
                self.assertRegex(cue, qa_parser.STRICT_MP4_RE, f"{bid} non-ASCII/malformed cue: {cue}")
                m_act = re.match(r"^act([1-6])_b(\d{2})_", cue)
                if m_act:
                    self.assertEqual(int(m_act.group(1)), act_num, f"{bid} cue {cue} act mismatch")
                    self.assertEqual(int(m_act.group(2)), n, f"{bid} cue {cue} beat number mismatch")
                    self.assertIn(cue, beat.gm_video_cues, f"{bid} cue {cue} not listed in GM Note Video Cue IDs")

    def test_t3_15_main_beat_act_distribution_and_24_chapter_halfbook_spine(self) -> None:
        expected_beats = {
            1: ["B01", "B02", "B03"],
            2: ["B04", "B05", "B06"],
            3: ["B07", "B08", "B09", "B10"],
            4: ["B11", "B12", "B13"],
            5: ["B14", "B15", "B16", "B17"],
            6: ["B18", "B19", "B20"],
        }
        for act_num, exp in expected_beats.items():
            self.assertEqual(self.doc.acts[act_num].beat_ids, exp)
        self.assertLess(self.doc.beats["B20"].end_offset, self.doc.chapters[24].start_offset)
        prev_off = -1
        for ch_num in range(1, 25):
            ch = self.doc.chapters[ch_num]
            self.assertGreater(ch.start_offset, prev_off)
            prev_off = ch.start_offset
            act_num = (ch_num - 1) // 4 + 1
            hb = f"{act_num}-{1 if ((ch_num - 1) % 4) < 2 else 2}"
            self.assertEqual(ch.half_book, hb)


# ===========================================================================
# Group D: Cross-Act Tone Pivot, Grammar Escalation & Register Progression (6 tests)
# ===========================================================================


class TestGroupDCrossActProgression(RooftopTier3Base):
    def test_t3_16_acts_1_2_comedy_tone_coupled_with_yonsei_1_2_and_guardrails(self) -> None:
        acts12_raw = self.doc.acts[1].raw_text + "\n" + self.doc.acts[2].raw_text
        for cp_id in ("CP01", "CP02", "CP03", "CP04", "CP05"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, self.doc.acts[1].raw_text))
        for cp_id in ("CP06", "CP07", "CP08", "CP09", "CP10", "CP11"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, self.doc.acts[2].raw_text))
        for li_id, aliases in qa_parser.LI_ALIASES.items():
            self.assertTrue(any(a in acts12_raw for a in aliases), f"{li_id} absent in Acts 1–2")
        forbidden = re.compile(r"(?:-?건만|-\(으\)ㄹ\s*따름이다|사자성어)")
        for bid in ("B01", "B02", "B03", "B04", "B05", "B06"):
            self.assertIsNone(
                forbidden.search(qa_parser.strip_gloss_markers(self.doc.beats[bid].choice_text)),
                f"{bid} choice violated Acts 1–2 beginner guardrail",
            )

    def test_t3_17_act_3_frozen_rain_pivot_coupled_with_yonsei_3_grammar(self) -> None:
        act3_raw = self.doc.acts[3].raw_text
        for cp_id in ("CP13", "CP14", "CP15", "CP16", "CP17", "CP18", "CP19", "CP20"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act3_raw), f"Act 3 missing {cp_id}")
        b07_b08 = self.doc.beats["B07"].raw_text + "\n" + self.doc.beats["B08"].raw_text
        self.assertIsNotNone(
            re.search(r"(?:雨|暴雨).*(?:凍結|停滯|靜止|凝結|懸停)|(?:凍結|停滯|靜止|凝結|懸停).*(?:雨|雨滴)", b07_b08),
            "Frozen-Rain Pivot must occur in B07 or B08",
        )
        self.assertLess(self.require_beat("B07").start_offset, self.require_fb("FB-C2").start_offset)

    def test_t3_18_act_4_bureau_guild_intrigue_coupled_with_yonsei_4_idioms(self) -> None:
        act4_raw = self.doc.acts[4].raw_text
        act4_clean = self.doc.acts[4].clean_text
        self.assertIsNotNone(re.search(r"(?:契約局|계약국)", act4_clean))
        self.assertIsNotNone(re.search(r"(?:結界公會|결계\s*길드)", act4_clean))
        self.assertIsNotNone(re.search(r"(?:미신|迷信|凶兆|徵兆)", act4_clean))
        for cp_id in ("CP24", "CP25", "CP26", "CP27", "CP28"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act4_raw), f"Act 4 missing {cp_id}")
        self.assertEqual(self.doc.flashbacks["FB-C3"].act_num, 4)

    def test_t3_19_act_5_sealed_ledger_crisis_coupled_with_yonsei_5_proverbs_q51_53(self) -> None:
        act5_raw = self.doc.acts[5].raw_text
        act5_clean = self.doc.acts[5].clean_text
        self.assertIsNotNone(re.search(r"(?:徐道允|서도윤).*(?:倒下|昏倒|崩潰|透支)|(?:倒下|昏倒|崩潰|透支).*(?:徐道允|서도윤)", act5_clean))
        self.assertIsNotNone(re.search(r"(?:封印帳簿|帳簿|Sealed\s+Ledger|장부)", act5_clean))
        self.assertEqual(self.doc.flashbacks["FB-C4"].act_num, 5)
        for cp_id in ("CP29", "CP30", "CP31", "CP32"):
            self.assertTrue(qa_parser.check_blueprint_checkpoint(cp_id, act5_raw), f"Act 5 missing {cp_id}")
        self.assertIsNotNone(qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS["act5_topik_q51_53"].search(act5_clean))

    def test_t3_20_act_6_four_pillar_rewrite_coupled_with_yonsei_6_sajaseongeo(self) -> None:
        act6_beats = "\n".join(self.doc.beats[bid].raw_text for bid in ("B18", "B19", "B20"))
        act6_clean = self.doc.acts[6].clean_text
        self.assertTrue(qa_parser.check_blueprint_checkpoint("CP33", self.doc.acts[6].raw_text))
        for key in ("act6_geonman", "act6_ttareumida", "act6_jirado", "act6_eumyroseo"):
            self.assertIsNotNone(qa_parser.SUPPLEMENTAL_CURRICULUM_PATTERNS[key].search(act6_clean))
        for li_id, aliases in qa_parser.LI_ALIASES.items():
            self.assertTrue(any(a in act6_beats for a in aliases), f"LI '{li_id}' missing from Act 6 climax beats B18–B20")

    def test_t3_21_taehyun_cross_act_register_arc_scandal_to_mal_nohgi(self) -> None:
        act1_txt = self.doc.acts[1].clean_text
        self.assertIsNotNone(re.search(r"(?:강태현|姜泰賢)", act1_txt))
        self.assertIsNotNone(re.search(r"반말", act1_txt))
        self.assertIsNotNone(re.search(r"(?:하십시오체|높임말)", act1_txt))
        taehyun_end = self.doc.endings["single_taehyun"].raw_text
        self.assertIsNotNone(
            re.search(r"(?:말\s*놓기|改說平語|放下敬語|Clause\s+Voided|하십시오체.*반말)", taehyun_end, re.IGNORECASE),
            "single_taehyun must complete Taehyun's Act 1→Act 6 formal-to-casual linguistic arc",
        )


# ===========================================================================
# Group E: Climax Standoff ↔ 11 Endings ↔ Runner-Up & Player/GM (5 tests)
# ===========================================================================


class TestGroupEEndingAndBoundaryCrossLinks(RooftopTier3Base):
    def test_t3_22_climax_standoff_links_all_6_pairs_to_double_and_single_endings(self) -> None:
        st = self.doc.standoff_section
        self.assertIsNotNone(st, "Missing Act 6 Climax Standoff section")
        assert st is not None
        self.assertLessEqual(st.end_offset, self.doc.chapters[24].start_offset + 5)
        for eid in qa_parser.CANONICAL_DOUBLE_ENDINGS:
            self.assertIn(eid, st.raw_text, f"Standoff does not cross-link {eid}")
            self.assertIn(eid, self.doc.endings, f"Standoff target {eid} missing from Ch. 24 endings")
        self.assertIsNotNone(re.search(r"(?:single_|單一結局|選擇其中一人)", st.raw_text))

    def test_t3_23_all_10_romance_endings_bind_exact_canonical_lis_and_themes(self) -> None:
        for eid in qa_parser.CANONICAL_SINGLE_ENDINGS:
            self.assertIn(eid, self.doc.endings)
            end = self.doc.endings[eid]
            li_id = end.li_ids[0]
            self.assertTrue(
                any(a in end.raw_text for a in qa_parser.LI_ALIASES[li_id]),
                f"{eid} does not name canonical LI {li_id}",
            )
        double_bodies: set[str] = set()
        for eid in qa_parser.CANONICAL_DOUBLE_ENDINGS:
            self.assertIn(eid, self.doc.endings, f"Missing double ending {eid}")
            end = self.doc.endings[eid]
            for li_id in end.li_ids:
                self.assertTrue(
                    any(a in end.raw_text for a in qa_parser.LI_ALIASES[li_id]),
                    f"{eid} must name both paired LIs (missing {li_id})",
                )
            double_bodies.add(re.sub(r"\s+", " ", end.raw_text).strip())
        self.assertEqual(len(double_bodies), 6, "All 6 Double-LI endings must have unique narrative content")

    def test_t3_24_no_li_ending_dual_variants_coupled_with_gallery_and_ng_plus(self) -> None:
        noli = self.doc.endings.get("none_found_family")
        self.assertIsNotNone(noli, "Missing none_found_family")
        assert noli is not None
        self.assertIsNotNone(re.search(r"(?:4/4/4/4|60|均分|平均分配|even-spread)", noli.raw_text, re.IGNORECASE))
        self.assertIsNotNone(re.search(r"(?:7/7/2/0|90|差一步|擦肩|near-miss|未達\s*100)", noli.raw_text, re.IGNORECASE))
        self.assertIsNotNone(self.doc.ng_plus_section, "Missing 11-Ending Gallery + NG+ section")
        assert self.doc.ng_plus_section is not None
        self.assertIsNotNone(re.search(r"(?:NG\+|New\s*Game\+|二周目)", self.doc.ng_plus_section.raw_text, re.IGNORECASE))

    def test_t3_25_runner_up_blessing_threshold_linked_to_single_routes(self) -> None:
        ru = self.doc.runner_up_section
        self.assertIsNotNone(ru, "Missing Dignified Runner-Up Blessing section")
        assert ru is not None
        self.assertIsNotNone(re.search(r"(?:>=\s*70|≥\s*70|70\s*以上|70\+)", ru.raw_text))
        for li_id, aliases in qa_parser.LI_ALIASES.items():
            self.assertTrue(
                any(a in ru.raw_text for a in aliases),
                f"Runner-Up Blessing section must cover all 4 LIs (missing {li_id})",
            )

    def test_t3_26_player_vs_gm_boundary_across_all_20_beats(self) -> None:
        summary_leak = re.compile(
            r"(?:Affinity|好感度|remainingPts|(?<!\d)\+10\b|(?<!\d)\+3\b|(?<!\d)\+7\b|Shared\s+Base|Stage\s+Mood|H3\s+Preset|Yonsei\s+Unit|TOPIK\s+Level|[a-z0-9_]+\.mp4)",
            re.IGNORECASE,
        )
        dialogue_leak = re.compile(
            r"(?:Affinity|好感度\s*[+\d]|remainingPts|(?<!\d)\+10\b|(?<!\d)\+3\b|(?<!\d)\+7\b|Shared\s+Base|Stage\s+Mood|H3\s+Preset)",
            re.IGNORECASE,
        )
        for n in range(1, 21):
            bid = f"B{n:02d}"
            beat = self.require_beat(bid)
            m_s = summary_leak.search(beat.summary_text)
            self.assertIsNone(m_s, f"{bid} summary leaked '{m_s.group(0) if m_s else ''}'")
            m_d = dialogue_leak.search(beat.dialogue_text)
            self.assertIsNone(m_d, f"{bid} dialogue leaked '{m_d.group(0) if m_d else ''}'")
            self.assertIsNotNone(beat.gm_yonsei_unit, f"{bid} GM Note missing Yonsei Unit")
            self.assertIsNotNone(beat.gm_topik_level, f"{bid} GM Note missing TOPIK Level")
            self.assertIsNotNone(beat.gm_target_grammar, f"{bid} GM Note missing Target Grammar")
            self.assertIsNotNone(beat.gm_culture_note, f"{bid} GM Note missing Culture Note")
            self.assertIsNotNone(beat.gm_stage_mood, f"{bid} GM Note missing Stage Mood")
            self.assertTrue(beat.gm_h3_presets, f"{bid} GM Note missing H3 Preset")
            self.assertEqual(beat.gm_shared_base_delta, 1, f"{bid} GM Note missing Shared Base Delta +1")
            self.assertTrue(beat.gm_video_cues, f"{bid} GM Note missing Video Cue IDs")


if __name__ == "__main__":
    unittest.main()
