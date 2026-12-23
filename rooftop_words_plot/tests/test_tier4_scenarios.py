"""Tier 4 — Real-World Playthrough & Production-Readiness Scenarios (`test_tier4_scenarios.py`).

Implements a deterministic PlaythroughSimulator running directly over the parsed
master Markdown document (`qa_parser.ParsedDocument`) plus 15 end-to-end scenarios
(>= 10 required) covering all 11 canonical endings, Pre-Dawn Callback redemption,
Runner-Up Blessings, mistake-farming anti-exploit, and production readiness.
"""

from __future__ import annotations

import re
import unittest
from dataclasses import dataclass, field

import qa_parser


@dataclass(slots=True)
class SlotDecision:
    li_id: str
    outcome: str = "pass"  # "pass" | "mistake"
    callback_outcomes: tuple[str, ...] = ("pass",)
    defer_to_predawn: bool = False


@dataclass(slots=True)
class MistakeQueueItem:
    slot_id: str
    li_id: str
    remaining_pts: int
    ft_cue: str
    cb_cue: str
    callback_outcomes: tuple[str, ...]
    defer_to_predawn: bool


@dataclass(slots=True)
class PlaythroughPlan:
    ft_decisions: dict[str, SlotDecision]
    beat_outcomes: dict[str, str] = field(default_factory=dict)
    standoff_choice: str = "indecisive"  # "indecisive" | "choose_li1" | "choose_li2"


@dataclass(slots=True)
class PlaythroughResult:
    affinity: dict[str, int]
    slot_awarded: dict[str, int]
    base_awarded: dict[str, int]
    unlocked_flashbacks: list[str]
    played_cues: list[str]
    redeemed_callbacks: list[tuple[str, str, str]]
    predawn_redeemed: list[str]
    standoff_triggered: bool
    standoff_pair: tuple[str, str] | None
    resolved_ending_id: str
    no_li_variant: str | None
    runner_up_blessings: list[str]
    ng_plus_unlocked: bool


class PlaythroughSimulator:
    """Executes an end-to-end playthrough directly against a ParsedDocument."""

    @staticmethod
    def _resolve_callback_item(
        item: MistakeQueueItem,
        affinity: dict[str, int],
        slot_awarded: dict[str, int],
        played_cues: list[str],
        redeemed_callbacks: list[tuple[str, str, str]],
    ) -> bool:
        assert item.cb_cue != item.ft_cue, f"Callback cue must differ from primary FT cue ({item.slot_id}:{item.li_id})"
        assert qa_parser.STRICT_MP4_RE.match(item.cb_cue), f"Invalid callback cue: {item.cb_cue}"
        played_cues.append(item.cb_cue)

        # Capped Scaffolded Re-Queue: at most 2 attempts (initial callback + 1 scaffolded retry)
        attempts = item.callback_outcomes[:2]
        redeemed = False
        for outcome in attempts:
            if outcome == "pass":
                gain = min(7, item.remaining_pts)
                affinity[item.li_id] += gain
                slot_awarded[item.slot_id] += gain
                item.remaining_pts = 0
                redeemed_callbacks.append((item.slot_id, item.li_id, item.cb_cue))
                redeemed = True
                break
        if not redeemed:
            item.remaining_pts = 0

        assert slot_awarded[item.slot_id] <= 10, (
            f"Hard anti-exploit ceiling breached on {item.slot_id}: awarded {slot_awarded[item.slot_id]} > 10"
        )
        return redeemed

    def run(self, doc: qa_parser.ParsedDocument, plan: PlaythroughPlan) -> PlaythroughResult:
        assert len(doc.beats) == 20, f"Playthrough requires 20 Main Beats, found {len(doc.beats)}"
        assert len(doc.ft_slots) == 16, f"Playthrough requires 16 Free-Time Slots, found {len(doc.ft_slots)}"
        assert set(plan.ft_decisions.keys()) == {f"FT-{n:02d}" for n in range(1, 17)}

        affinity: dict[str, int] = {li: 0 for li in qa_parser.CANONICAL_LIS}
        base_awarded: dict[str, int] = {li: 0 for li in qa_parser.CANONICAL_LIS}
        slot_awarded: dict[str, int] = {}
        mistake_queue: list[MistakeQueueItem] = []
        unlocked_flashbacks: list[str] = []
        played_cues: list[str] = []
        redeemed_callbacks: list[tuple[str, str, str]] = []
        predawn_redeemed: list[str] = []

        # Chronological timeline of Beats, FT Slots, and Pre-Dawn Callback Window
        events: list[tuple[int, str, str]] = []
        for bid, beat in doc.beats.items():
            events.append((beat.start_offset, "beat", bid))
        for sid, slot in doc.ft_slots.items():
            events.append((slot.start_offset, "ft", sid))
        assert doc.pre_dawn_window is not None, "Missing Act 6 Ch. 21 Pre-Dawn Callback Window"
        assert 22 in doc.chapters, "Missing Chapter 22"
        assert (
            doc.ft_slots["FT-16"].start_offset
            < doc.pre_dawn_window.start_offset
            < doc.chapters[22].start_offset
        ), "Pre-Dawn Callback Window must occur strictly between FT-16 and Ch. 22 Siege"
        events.append((doc.pre_dawn_window.start_offset, "predawn", "PREDAWN"))
        events.sort(key=lambda e: e[0])

        for _, kind, eid in events:
            if kind == "beat":
                beat = doc.beats[eid]
                assert beat.summary_text and beat.dialogue_text and beat.choice_text and beat.gm_note_text, (
                    f"{eid} incomplete 5-block template"
                )
                assert beat.dialogue_turns >= 2, f"{eid} has < 2 Korean dialogue turns"
                assert beat.main_cues, f"{eid} missing primary .mp4 cue"
                assert qa_parser.STRICT_MP4_RE.match(beat.main_cues[0]), f"{eid} invalid primary cue"
                played_cues.append(beat.main_cues[0])

                delta = beat.gm_shared_base_delta
                assert delta == 1, f"{eid} expected Shared Base Delta +1, got {delta}"
                for li in qa_parser.CANONICAL_LIS:
                    affinity[li] += delta
                    base_awarded[li] += delta
                    assert base_awarded[li] == beat.gm_cumulative_num, (
                        f"{eid} base counter drift: expected {base_awarded[li]}, GM says {beat.gm_cumulative_num}"
                    )

                if plan.beat_outcomes.get(eid) == "mistake":
                    assert beat.has_mistake_branch and beat.has_callback_hook and beat.callback_cues, (
                        f"{eid} missing mistake/callback hook"
                    )
                    assert beat.choice_remaining_pts == 0, f"{eid} Main Beat callback must award 0 Affinity"
                    played_cues.append(beat.callback_cues[0])

                if beat.flashback_text:
                    for m in re.finditer(r"\b(FB-[MC][1-4])\b", beat.flashback_text):
                        fb_id = m.group(1)
                        if fb_id not in unlocked_flashbacks:
                            unlocked_flashbacks.append(fb_id)

            elif kind == "ft":
                # 1. Flush non-deferred pending mistake-queue callbacks before current slot
                remaining_queue: list[MistakeQueueItem] = []
                for item in mistake_queue:
                    if item.defer_to_predawn:
                        remaining_queue.append(item)
                    else:
                        self._resolve_callback_item(
                            item, affinity, slot_awarded, played_cues, redeemed_callbacks
                        )
                mistake_queue = remaining_queue

                # 2. Execute current Free-Time Slot decision
                slot = doc.ft_slots[eid]
                decision = plan.ft_decisions[eid]
                assert decision.li_id in slot.li_entries, f"{eid} missing LI option '{decision.li_id}'"
                entry = slot.li_entries[decision.li_id]
                assert entry.ft_cues, f"{eid}:{decision.li_id} missing primary ft_*.mp4 cue"
                assert entry.cb_cues, f"{eid}:{decision.li_id} missing callback cb_*.mp4 cue"
                ft_cue = entry.ft_cues[0]
                cb_cue = entry.cb_cues[0]
                assert qa_parser.STRICT_MP4_RE.match(ft_cue), f"Invalid FT cue: {ft_cue}"
                assert qa_parser.STRICT_MP4_RE.match(cb_cue), f"Invalid CB cue: {cb_cue}"
                assert ft_cue != cb_cue, f"{eid}:{decision.li_id} callback cue reuses primary cue"
                played_cues.append(ft_cue)

                if decision.outcome == "pass":
                    affinity[decision.li_id] += 10
                    slot_awarded[eid] = 10
                else:
                    affinity[decision.li_id] += 3
                    slot_awarded[eid] = 3
                    mistake_queue.append(
                        MistakeQueueItem(
                            slot_id=eid,
                            li_id=decision.li_id,
                            remaining_pts=7,
                            ft_cue=ft_cue,
                            cb_cue=cb_cue,
                            callback_outcomes=decision.callback_outcomes,
                            defer_to_predawn=decision.defer_to_predawn,
                        )
                    )

            elif kind == "predawn":
                # Flush ALL remaining pending callbacks (including FT-16 mistakes) before Ch. 22 Siege
                for item in mistake_queue:
                    if self._resolve_callback_item(
                        item, affinity, slot_awarded, played_cues, redeemed_callbacks
                    ):
                        predawn_redeemed.append(item.slot_id)
                mistake_queue = []

        # Finale Gate (after B20)
        for li in qa_parser.CANONICAL_LIS:
            assert base_awarded[li] == 20, f"{li} shared base must equal 20, got {base_awarded[li]}"

        eligible = sorted([li for li, pts in affinity.items() if pts >= 100])
        assert len(eligible) <= 2, f"Strict Max-2 LI Cap violated! Eligible={eligible}, affinity={affinity}"

        standoff_triggered = False
        standoff_pair: tuple[str, str] | None = None
        no_li_variant: str | None = None
        winners: set[str]

        if len(eligible) == 2:
            standoff_triggered = True
            standoff_pair = (eligible[0], eligible[1])
            assert doc.standoff_section is not None, "2 LIs >= 100 but Act 6 Climax Standoff section missing"
            expected_double_id = f"double_{eligible[0]}_{eligible[1]}"
            assert expected_double_id in doc.standoff_section.raw_text, (
                f"Climax Standoff missing cross-link to {expected_double_id}"
            )
            if plan.standoff_choice == "indecisive":
                resolved_ending_id = expected_double_id
                winners = set(eligible)
            elif plan.standoff_choice == "choose_li1":
                resolved_ending_id = f"single_{eligible[0]}"
                winners = {eligible[0]}
            elif plan.standoff_choice == "choose_li2":
                resolved_ending_id = f"single_{eligible[1]}"
                winners = {eligible[1]}
            else:
                raise ValueError(f"Unknown standoff_choice: {plan.standoff_choice}")
        elif len(eligible) == 1:
            resolved_ending_id = f"single_{eligible[0]}"
            winners = {eligible[0]}
        else:
            resolved_ending_id = "none_found_family"
            winners = set()
            no_li_variant = "near_miss" if max(affinity.values()) >= 80 else "even_spread"

        assert resolved_ending_id in doc.endings, f"Resolved ending '{resolved_ending_id}' missing from Ch. 24 endings"

        runner_up_blessings = sorted(
            [li for li, pts in affinity.items() if li not in winners and pts >= 70]
        )
        if runner_up_blessings:
            assert doc.runner_up_section is not None, "Runner-Up Blessing triggered (>= 70) but section missing"
            assert re.search(r"70", doc.runner_up_section.raw_text), "Runner-Up Blessing missing 70 threshold"
            for ru_li in runner_up_blessings:
                assert any(a in doc.runner_up_section.raw_text for a in qa_parser.LI_ALIASES[ru_li]), (
                    f"Runner-Up Blessing section missing LI '{ru_li}'"
                )

        return PlaythroughResult(
            affinity=affinity,
            slot_awarded=slot_awarded,
            base_awarded=base_awarded,
            unlocked_flashbacks=unlocked_flashbacks,
            played_cues=played_cues,
            redeemed_callbacks=redeemed_callbacks,
            predawn_redeemed=predawn_redeemed,
            standoff_triggered=standoff_triggered,
            standoff_pair=standoff_pair,
            resolved_ending_id=resolved_ending_id,
            no_li_variant=no_li_variant,
            runner_up_blessings=runner_up_blessings,
            ng_plus_unlocked=doc.ng_plus_section is not None,
        )


def _build_plan_from_counts(
    m: int,
    d: int,
    t: int,
    y: int,
    *,
    overrides: dict[str, SlotDecision] | None = None,
    beat_outcomes: dict[str, str] | None = None,
    standoff_choice: str = "indecisive",
) -> PlaythroughPlan:
    assert m + d + t + y == 16
    order = ["minjun"] * m + ["doyun"] * d + ["taehyun"] * t + ["yeonwoo"] * y
    decisions = {f"FT-{i:02d}": SlotDecision(li_id=li) for i, li in enumerate(order, start=1)}
    if overrides:
        decisions.update(overrides)
    return PlaythroughPlan(
        ft_decisions=decisions,
        beat_outcomes=beat_outcomes or {},
        standoff_choice=standoff_choice,
    )


class TestTier4PlaythroughScenarios(unittest.TestCase):
    doc: qa_parser.ParsedDocument
    sim: PlaythroughSimulator

    @classmethod
    def setUpClass(cls) -> None:
        cls.doc = qa_parser.get_document()
        cls.sim = PlaythroughSimulator()

    def test_t4_01_single_minjun_playthrough(self) -> None:
        plan = _build_plan_from_counts(10, 2, 2, 2)
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 120, "doyun": 40, "taehyun": 40, "yeonwoo": 40})
        self.assertIn("FB-M1", res.unlocked_flashbacks)
        self.assertIn("FB-C1", res.unlocked_flashbacks)
        self.assertFalse(res.standoff_triggered)
        self.assertEqual(res.resolved_ending_id, "single_minjun")
        self.assertEqual(res.runner_up_blessings, [])

    def test_t4_02_single_doyun_playthrough(self) -> None:
        plan = _build_plan_from_counts(3, 9, 2, 2)
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 50, "doyun": 110, "taehyun": 40, "yeonwoo": 40})
        self.assertIn("FB-M2", res.unlocked_flashbacks)
        self.assertIn("FB-C2", res.unlocked_flashbacks)
        self.assertEqual(res.resolved_ending_id, "single_doyun")
        self.assertEqual(res.runner_up_blessings, [])

    def test_t4_03_single_taehyun_playthrough_with_mal_nohgi(self) -> None:
        plan = _build_plan_from_counts(4, 2, 8, 2)
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 60, "doyun": 40, "taehyun": 100, "yeonwoo": 40})
        self.assertIn("FB-M3", res.unlocked_flashbacks)
        self.assertIn("FB-C3", res.unlocked_flashbacks)
        self.assertEqual(res.resolved_ending_id, "single_taehyun")
        self.assertRegex(
            self.doc.endings["single_taehyun"].raw_text,
            r"(?:말\s*놓기|Clause\s+Voided|條款作廢|平語|반말)",
        )

    def test_t4_04_single_yeonwoo_playthrough(self) -> None:
        # Interleave Yeonwoo across Acts 1-6 (2/4/2/8 = 40/60/40/100), including FT-04
        plan = _build_plan_from_counts(
            2,
            4,
            2,
            8,
            overrides={
                "FT-04": SlotDecision(li_id="yeonwoo"),
                "FT-09": SlotDecision(li_id="doyun"),
            },
        )
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 40, "doyun": 60, "taehyun": 40, "yeonwoo": 100})
        self.assertIn("FB-M4", res.unlocked_flashbacks)
        self.assertIn("FB-C4", res.unlocked_flashbacks)
        self.assertEqual(res.resolved_ending_id, "single_yeonwoo")
        self.assertEqual(res.runner_up_blessings, [])

    def test_t4_05_double_doyun_minjun_with_mistake_and_predawn_redemption(self) -> None:
        plan = _build_plan_from_counts(
            8,
            8,
            0,
            0,
            overrides={
                "FT-03": SlotDecision(li_id="minjun", outcome="mistake", callback_outcomes=("pass",)),
                "FT-16": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",), defer_to_predawn=True),
            },
            standoff_choice="indecisive",
        )
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.slot_awarded["FT-03"], 10)
        self.assertEqual(res.slot_awarded["FT-16"], 10)
        self.assertIn("FT-16", res.predawn_redeemed)
        self.assertEqual(res.affinity, {"minjun": 100, "doyun": 100, "taehyun": 20, "yeonwoo": 20})
        self.assertTrue(res.standoff_triggered)
        self.assertEqual(res.standoff_pair, ("doyun", "minjun"))
        self.assertEqual(res.resolved_ending_id, "double_doyun_minjun")

    def test_t4_06_double_minjun_taehyun_playthrough(self) -> None:
        plan = _build_plan_from_counts(8, 0, 8, 0, standoff_choice="indecisive")
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.standoff_pair, ("minjun", "taehyun"))
        self.assertEqual(res.resolved_ending_id, "double_minjun_taehyun")
        end_txt = self.doc.endings["double_minjun_taehyun"].raw_text
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["minjun"]))
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["taehyun"]))

    def test_t4_07_double_minjun_yeonwoo_playthrough(self) -> None:
        plan = _build_plan_from_counts(8, 0, 0, 8, standoff_choice="indecisive")
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.standoff_pair, ("minjun", "yeonwoo"))
        self.assertEqual(res.resolved_ending_id, "double_minjun_yeonwoo")
        end_txt = self.doc.endings["double_minjun_yeonwoo"].raw_text
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["minjun"]))
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["yeonwoo"]))

    def test_t4_08_double_doyun_taehyun_playthrough(self) -> None:
        plan = _build_plan_from_counts(0, 8, 8, 0, standoff_choice="indecisive")
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.standoff_pair, ("doyun", "taehyun"))
        self.assertEqual(res.resolved_ending_id, "double_doyun_taehyun")
        end_txt = self.doc.endings["double_doyun_taehyun"].raw_text
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["doyun"]))
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["taehyun"]))

    def test_t4_09_double_doyun_yeonwoo_playthrough(self) -> None:
        plan = _build_plan_from_counts(0, 8, 0, 8, standoff_choice="indecisive")
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.standoff_pair, ("doyun", "yeonwoo"))
        self.assertEqual(res.resolved_ending_id, "double_doyun_yeonwoo")
        end_txt = self.doc.endings["double_doyun_yeonwoo"].raw_text
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["doyun"]))
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["yeonwoo"]))

    def test_t4_10_double_taehyun_yeonwoo_playthrough(self) -> None:
        plan = _build_plan_from_counts(0, 0, 8, 8, standoff_choice="indecisive")
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.standoff_pair, ("taehyun", "yeonwoo"))
        self.assertEqual(res.resolved_ending_id, "double_taehyun_yeonwoo")
        end_txt = self.doc.endings["double_taehyun_yeonwoo"].raw_text
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["taehyun"]))
        self.assertTrue(any(a in end_txt for a in qa_parser.LI_ALIASES["yeonwoo"]))

    def test_t4_11_double_standoff_decisive_choice_and_100pt_runner_up(self) -> None:
        plan = _build_plan_from_counts(8, 8, 0, 0, standoff_choice="choose_li1")
        res = self.sim.run(self.doc, plan)
        self.assertTrue(res.standoff_triggered)
        self.assertEqual(res.standoff_pair, ("doyun", "minjun"))
        self.assertEqual(res.resolved_ending_id, "single_doyun")
        self.assertEqual(res.runner_up_blessings, ["minjun"])

    def test_t4_12_no_li_even_spread_found_family_and_ng_plus(self) -> None:
        plan = _build_plan_from_counts(4, 4, 4, 4)
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 60, "doyun": 60, "taehyun": 60, "yeonwoo": 60})
        self.assertFalse(res.standoff_triggered)
        self.assertEqual(res.resolved_ending_id, "none_found_family")
        self.assertEqual(res.no_li_variant, "even_spread")
        self.assertEqual(res.runner_up_blessings, [])
        self.assertTrue(res.ng_plus_unlocked)
        self.assertRegex(self.doc.endings["none_found_family"].raw_text, r"(?:4/4/4/4|60|均分|平均分配|even-spread)")

    def test_t4_13_no_li_near_miss_found_family_variant(self) -> None:
        plan = _build_plan_from_counts(7, 7, 2, 0)
        res = self.sim.run(self.doc, plan)
        self.assertEqual(res.affinity, {"minjun": 90, "doyun": 90, "taehyun": 40, "yeonwoo": 20})
        self.assertFalse(res.standoff_triggered)
        self.assertEqual(res.resolved_ending_id, "none_found_family")
        self.assertEqual(res.no_li_variant, "near_miss")
        self.assertRegex(self.doc.endings["none_found_family"].raw_text, r"(?:7/7/2/0|90|差一步|擦肩|near-miss|惜敗)")

    def test_t4_14_high_runner_up_single_li_and_mistake_farming_anti_exploit(self) -> None:
        # Run A: High Runner-Up Single-LI (8/2/6/0 -> 100/40/80/20)
        plan_a = _build_plan_from_counts(8, 2, 6, 0)
        res_a = self.sim.run(self.doc, plan_a)
        self.assertEqual(res_a.resolved_ending_id, "single_minjun")
        self.assertEqual(res_a.runner_up_blessings, ["taehyun"])

        # Run B: Mistake-Farming Anti-Exploit (8/7/1/0 with mistakes on ALL 20 beats + ALL 7 Doyun slots)
        all_beat_mistakes = {f"B{n:02d}": "mistake" for n in range(1, 21)}
        overrides = {
            "FT-09": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",)),
            "FT-10": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("mistake", "pass")),  # scaffolded retry
            "FT-11": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("mistake", "mistake")),  # failed retry -> +3 only
            "FT-12": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",)),
            "FT-13": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",)),
            "FT-14": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",)),
            "FT-15": SlotDecision(li_id="doyun", outcome="mistake", callback_outcomes=("pass",), defer_to_predawn=True),
        }
        plan_b = _build_plan_from_counts(8, 7, 1, 0, overrides=overrides, beat_outcomes=all_beat_mistakes)
        res_b = self.sim.run(self.doc, plan_b)
        self.assertEqual(res_b.base_awarded, {"minjun": 20, "doyun": 20, "taehyun": 20, "yeonwoo": 20})
        self.assertEqual(res_b.slot_awarded["FT-10"], 10)  # scaffolded retry caps at +10
        self.assertEqual(res_b.slot_awarded["FT-11"], 3)   # failed 2nd retry gets +3 only
        self.assertEqual(res_b.affinity["doyun"], 83)      # 20 + 6*10 + 3 = 83 (< 100!)
        self.assertLess(res_b.affinity["doyun"], 100)
        self.assertEqual(res_b.resolved_ending_id, "single_minjun")
        self.assertEqual(res_b.runner_up_blessings, ["doyun"])
        econ = qa_parser.enumerate_affinity_economy()
        self.assertEqual(econ["by_winners"][3], 0)  # type: ignore[index]

    def test_t4_15_speed_proofread_usability_and_cutscene_production_readiness(self) -> None:
        # (a) Speed-proofread usability
        self.assertIsNotNone(self.doc.h1_title)
        self.assertTrue(self.doc.toc_text.strip())
        self.assertEqual(len(self.doc.chapters), 24)
        self.assertEqual(len(self.doc.beats), 20)
        self.assertNotIn(qa_parser.FORBIDDEN_QMARK_TOKEN, self.doc.raw_text)
        self.assertEqual(qa_parser.detect_simplified_chinese(self.doc.raw_text), [])
        self.assertIsNone(re.search(r"(?:\bTODO\b|\bTBD\b|\bFIXME\b|待補|待寫)", self.doc.raw_text, re.IGNORECASE))
        for n in range(1, 21):
            bid = f"B{n:02d}"
            self.assertGreaterEqual(len(qa_parser.CJK_CHAR_RE.findall(self.doc.beats[bid].summary_text)), 30)

        # (b) Cutscene production readiness: >= 168 unique valid ASCII .mp4 cues + complete GM specs
        main_cues = {c for b in self.doc.beats.values() for c in b.main_cues}
        cb_main = {c for b in self.doc.beats.values() for c in b.callback_cues if c.startswith("cb_main_")}
        ft_cues = {c for s in self.doc.ft_slots.values() for e in s.li_entries.values() for c in e.ft_cues}
        cb_ft = {c for s in self.doc.ft_slots.values() for e in s.li_entries.values() for c in e.cb_cues}
        manifest = main_cues | cb_main | ft_cues | cb_ft
        self.assertGreaterEqual(len(main_cues), 20)
        self.assertGreaterEqual(len(cb_main), 20)
        self.assertGreaterEqual(len(ft_cues), 64)
        self.assertGreaterEqual(len(cb_ft), 64)
        self.assertGreaterEqual(len(manifest), 168)

        bad_cues = [vc.token for vc in self.doc.video_cues if not vc.is_schema_pattern and not vc.is_valid_ascii]
        self.assertEqual(bad_cues, [], f"Invalid .mp4 cues in production manifest: {bad_cues}")

        for bid, beat in self.doc.beats.items():
            self.assertTrue(
                beat.gm_yonsei_unit and beat.gm_topik_level and beat.gm_culture_note and beat.gm_h3_presets,
                f"{bid} incomplete GM production metadata",
            )


if __name__ == "__main__":
    unittest.main()
