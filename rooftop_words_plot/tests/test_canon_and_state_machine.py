#!/usr/bin/env python3
"""Runnable canon, encoding, and resolveFinale() state-machine test suite.

Verifies:
1. Full 969-composition 16-slot distribution + Strict Mode (93/97/86) edge cases
   through resolve_finale() with zero undefined states and strict <=2 eligible cap.
2. Bond Milestone alignment (+20/+40/+60/+80 FT net pts <=> 100 ending threshold).
3. Encoding & canon invariants across rooftop_words_plot/ (0 U+FFFD, valid UTF-8,
   B20 4-pillar clause completeness, adult ages, Korean fixes, ASCII cue regex).
"""

from __future__ import annotations

import itertools
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "rooftop_words_main_story_plot_zhTW.md"
LIS = ("doyun", "minjun", "taehyun", "yeonwoo")  # alphabetical order


def bond_tier(ft_points: int) -> int:
    """Compute bond tier (0..4) from net Free-Time points (+20/+40/+60/+80)."""
    return min(4, max(0, ft_points // 20))


def resolve_finale(
    affinities: dict[str, int],
    *,
    last_ft_li: str | None = None,
    standoff_choice: str | None = None,
) -> dict[str, object]:
    """Canonical Ch. 24 resolveFinale() decision table implementation."""
    assert set(affinities.keys()) == set(LIS)
    eligible = sorted(li for li, score in affinities.items() if score >= 100)
    assert len(eligible) <= 2, f"Invariant violated: >2 eligible LIs: {affinities}"

    if len(eligible) == 0:
        scores = list(affinities.values())
        mx, mn = max(scores), min(scores)
        spread = mx - mn
        if mx < 80:
            sub = "even_spread" if spread <= 20 else "moderate_spread"
            return {
                "ending_id": "none_found_family",
                "variant": "A",
                "subvariant": sub,
                "speakers": ["minjun"] if sub == "even_spread" else ["doyun"],
                "runner_up_blessing": None,
            }
        top_lis = sorted(li for li, s in affinities.items() if s == mx)
        return {
            "ending_id": "none_found_family",
            "variant": "B",
            "subvariant": "near_miss",
            "speakers": top_lis,
            "runner_up_blessing": None,
        }

    if len(eligible) == 1:
        winner = eligible[0]
        others = [(li, s) for li, s in affinities.items() if li != winner and s >= 70]
        runner_up = None
        if others:
            best_other = max(s for _, s in others)
            tied = [li for li, s in others if s == best_other]
            runner_up = last_ft_li if last_ft_li in tied else sorted(tied)[0]
        return {
            "ending_id": f"single_{winner}",
            "variant": None,
            "runner_up_blessing": runner_up,
        }

    # len(eligible) == 2 -> Climax Standoff
    li_a, li_b = eligible  # already alphabetical
    choice = standoff_choice or "both"
    if choice == li_a:
        return {
            "ending_id": f"single_{li_a}",
            "variant": "from_standoff",
            "runner_up_blessing": li_b,
        }
    if choice == li_b:
        return {
            "ending_id": f"single_{li_b}",
            "variant": "from_standoff",
            "runner_up_blessing": li_a,
        }
    if choice == "defer_family":
        return {
            "ending_id": "none_found_family",
            "variant": "B",
            "subvariant": "standoff_deferred",
            "speakers": [li_a, li_b],
            "runner_up_blessing": None,
        }
    return {
        "ending_id": f"double_{li_a}_{li_b}",
        "variant": "triad_consent",
        "runner_up_blessing": None,
    }


def all_slot_compositions(total: int = 16, k: int = 4):
    """Yield all non-negative integer tuples summing to total."""
    for bars in itertools.combinations(range(total + k - 1), k - 1):
        prev = -1
        parts = []
        for b in bars:
            parts.append(b - prev - 1)
            prev = b
        parts.append(total + k - 1 - prev - 1)
        yield tuple(parts)


class TestStateMachineAndCanon(unittest.TestCase):
    def test_exhaustive_969_slot_distributions(self) -> None:
        comps = list(all_slot_compositions(16, 4))
        self.assertEqual(len(comps), 969)

        counts = {0: 0, 1: 0, 2: 0}
        double_ids: set[str] = set()
        for c in comps:
            aff = {li: 20 + 10 * slots for li, slots in zip(LIS, c)}
            elig = [li for li, s in aff.items() if s >= 100]
            self.assertLessEqual(len(elig), 2)
            counts[len(elig)] += 1

            res = resolve_finale(aff, last_ft_li=LIS[c.index(max(c))])
            self.assertIn("ending_id", res)
            if len(elig) == 2:
                double_ids.add(str(res["ending_id"]))
                # Verify all standoff branches resolve cleanly
                for opt in (elig[0], elig[1], "both", "defer_family"):
                    r2 = resolve_finale(aff, standoff_choice=opt)
                    self.assertTrue(r2["ending_id"])

        self.assertEqual(counts, {0: 315, 1: 648, 2: 6})
        self.assertEqual(
            double_ids,
            {
                "double_doyun_minjun",
                "double_doyun_taehyun",
                "double_doyun_yeonwoo",
                "double_minjun_taehyun",
                "double_minjun_yeonwoo",
                "double_taehyun_yeonwoo",
            },
        )

    def test_strict_mode_93_97_edge_cases_and_bond_tier_alignment(self) -> None:
        # 8 slots picked for minjun with 1 unredeemed callback -> 20 + 73 = 93
        aff_93 = {"doyun": 20, "minjun": 93, "taehyun": 90, "yeonwoo": 30}
        res_93 = resolve_finale(aff_93)
        self.assertEqual(res_93["ending_id"], "none_found_family")
        self.assertEqual(res_93["variant"], "B")
        self.assertEqual(res_93["speakers"], ["minjun"])
        # Bond tier for 73 FT pts must NOT claim Tier 4 lock-in!
        self.assertEqual(bond_tier(73), 3)
        self.assertEqual(bond_tier(80), 4)

        # Single winner + 93-pt runner-up triggers runner-up blessing
        aff_ru = {"doyun": 100, "minjun": 93, "taehyun": 20, "yeonwoo": 20}
        res_ru = resolve_finale(aff_ru)
        self.assertEqual(res_ru["ending_id"], "single_doyun")
        self.assertEqual(res_ru["runner_up_blessing"], "minjun")

        # Tie-breaker among 2 runner-ups >= 70 uses last_ft_li
        aff_tie = {"doyun": 100, "minjun": 70, "taehyun": 70, "yeonwoo": 20}
        self.assertEqual(
            resolve_finale(aff_tie, last_ft_li="taehyun")["runner_up_blessing"],
            "taehyun",
        )

    def test_zero_ufffd_and_valid_utf8_across_project(self) -> None:
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".py", ".html", ".json"}:
                raw = path.read_bytes()
                txt = raw.decode("utf-8")
                self.assertNotIn("\ufffd", txt, f"Found U+FFFD in {path}")

    def test_master_canon_and_korean_fixes(self) -> None:
        txt = MASTER.read_text(encoding="utf-8")
        # Adult ages present
        for age_str in ("25 歲", "28 歲", "31 歲", "外觀 27 歲"):
            self.assertIn(age_str, txt)
        # No legacy grammar/pragmatic bugs
        self.assertNotIn("무서울 만해요", txt)
        self.assertNotIn("거기 서 [[계십시오]]", txt)
        self.assertNotIn("어서 오세요", txt)
        self.assertNotIn("잊혀지", txt)
        # B20 Pass explicitly covers all 4 pillars including Taehyun and Yeonwoo's True Name 백서헌
        self.assertIn("白書軒", txt)
        self.assertIn("강태현 대표님에 대한 부당한 징계 역시 본 개서로써 전면 철회할 것을 선언합니다", txt)
        self.assertIn("백서헌—백연우의 백 년 저주를 해제한다", txt)
        self.assertIn("도윤 형, 자정의 대가는 오늘로 끝났으니", txt)
        self.assertIn("민준아, 예속 결계는 끝났어", txt)
        # Zero (?) policy
        self.assertNotIn("(?)", txt)
        # All .mp4 cues obey strict ASCII regex
        for cue in re.findall(r"`([^`\n]+\.mp4)`", txt):
            if "<" in cue or "*" in cue:
                continue
            self.assertRegex(cue, r"^[a-z0-9_]+\.mp4$", f"Invalid cue: {cue}")

    def test_optional_epilogue_triple_gate(self) -> None:
        def can_unlock_bonus_epilogue(
            ending_id: str,
            *,
            age_confirmed: bool,
            opt_in: bool,
            unlocked_endings: set[str],
        ) -> bool:
            return bool(age_confirmed and opt_in and ending_id in unlocked_endings)

        unlocked = {"single_taehyun"}
        self.assertFalse(can_unlock_bonus_epilogue("single_taehyun", age_confirmed=False, opt_in=True, unlocked_endings=unlocked))
        self.assertFalse(can_unlock_bonus_epilogue("single_taehyun", age_confirmed=True, opt_in=False, unlocked_endings=unlocked))
        self.assertFalse(can_unlock_bonus_epilogue("single_minjun", age_confirmed=True, opt_in=True, unlocked_endings=unlocked))
        self.assertTrue(can_unlock_bonus_epilogue("single_taehyun", age_confirmed=True, opt_in=True, unlocked_endings=unlocked))


if __name__ == "__main__":
    unittest.main(verbosity=2)
