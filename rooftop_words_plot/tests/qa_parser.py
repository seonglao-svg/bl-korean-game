"""Shared opaque-box Markdown parser, SC/TC auditor, curriculum matcher, and
combinatorial Affinity Economy engine for the Rooftop Words E2E QA Suite.

Pure Python 3.12 standard library only (zero third-party dependencies).
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

# ---------------------------------------------------------------------------
# Canonical Registries & Constants (derived strictly from Blueprint v2.2 & PROJECT.md)
# ---------------------------------------------------------------------------

CANONICAL_LIS: tuple[str, ...] = ("minjun", "doyun", "taehyun", "yeonwoo")

LI_ALIASES: dict[str, tuple[str, ...]] = {
    "minjun": ("하민준", "河敏俊", "Ha Minjun", "minjun"),
    "doyun": ("서도윤", "徐道允", "Seo Doyun", "doyun"),
    "taehyun": ("강태현", "姜泰賢", "Kang Taehyun", "taehyun"),
    "yeonwoo": ("백연우", "白延宇", "Baek Yeonwoo", "yeonwoo"),
}

FB_NUM_TO_LI: dict[str, str] = {
    "1": "minjun",
    "2": "doyun",
    "3": "taehyun",
    "4": "yeonwoo",
}

CANONICAL_SINGLE_ENDINGS: tuple[str, ...] = (
    "single_minjun",
    "single_doyun",
    "single_taehyun",
    "single_yeonwoo",
)

CANONICAL_DOUBLE_ENDINGS: tuple[str, ...] = (
    "double_doyun_minjun",
    "double_minjun_taehyun",
    "double_minjun_yeonwoo",
    "double_doyun_taehyun",
    "double_doyun_yeonwoo",
    "double_taehyun_yeonwoo",
)

REVERSED_DOUBLE_ENDINGS: tuple[str, ...] = (
    "double_minjun_doyun",
    "double_taehyun_minjun",
    "double_yeonwoo_minjun",
    "double_taehyun_doyun",
    "double_yeonwoo_doyun",
    "double_yeonwoo_taehyun",
)

CANONICAL_NO_LI_ENDING: str = "none_found_family"

CANONICAL_ENDINGS: tuple[str, ...] = (
    CANONICAL_SINGLE_ENDINGS + CANONICAL_DOUBLE_ENDINGS + (CANONICAL_NO_LI_ENDING,)
)

DOUBLE_ENDING_PAIRS: dict[str, tuple[str, str]] = {
    "double_doyun_minjun": ("doyun", "minjun"),
    "double_minjun_taehyun": ("minjun", "taehyun"),
    "double_minjun_yeonwoo": ("minjun", "yeonwoo"),
    "double_doyun_taehyun": ("doyun", "taehyun"),
    "double_doyun_yeonwoo": ("doyun", "yeonwoo"),
    "double_taehyun_yeonwoo": ("taehyun", "yeonwoo"),
}

EXPECTED_BEATS_PER_ACT: dict[int, int] = {1: 3, 2: 3, 3: 4, 4: 3, 5: 4, 6: 3}
EXPECTED_SLOTS_PER_ACT: dict[int, int] = {1: 3, 2: 3, 3: 3, 4: 3, 5: 3, 6: 1}
EXPECTED_CHAPTERS_PER_ACT: dict[int, tuple[int, int, int, int]] = {
    1: (1, 2, 3, 4),
    2: (5, 6, 7, 8),
    3: (9, 10, 11, 12),
    4: (13, 14, 15, 16),
    5: (17, 18, 19, 20),
    6: (21, 22, 23, 24),
}

VALID_STAGE_MOODS: frozenset[str] = frozenset({"normal", "flashback", "magic"})
VALID_H3_PRESETS: frozenset[str] = frozenset({"warm", "blush", "shock", "magic", "idle"})

STRICT_MP4_RE: re.Pattern[str] = re.compile(r"^[a-z0-9_]+\.mp4$")
GLOSS_TOKEN_RE: re.Pattern[str] = re.compile(r"\[\[([^\[\]\n]+?)\]\]")
HANGUL_RE: re.Pattern[str] = re.compile(r"[\uac00-\ud7a3]")
CJK_CHAR_RE: re.Pattern[str] = re.compile(r"[\u4e00-\u9fff]")

# Constructed dynamically so the forbidden 3-character marker is never printed verbatim.
FORBIDDEN_QMARK_TOKEN: str = "(" + "?" + ")"

# ---------------------------------------------------------------------------
# Precomposed Hangul Jongseong (Batchim) Character Classes
# ---------------------------------------------------------------------------


def _hangul_with_jongseong(jong_idx: int) -> str:
    chars: list[str] = []
    for cho in range(19):
        for jung in range(21):
            chars.append(chr(0xAC00 + (cho * 21 + jung) * 28 + jong_idx))
    return "".join(chars)


HANGUL_NIEN: str = _hangul_with_jongseong(4)   # ㄴ batchim (온, 된, 산, 잃은, 남긴...)
HANGUL_RIEUL: str = _hangul_with_jongseong(8)  # ㄹ batchim (갈, 할, 지킬, 될...)
HANGUL_MIEUM: str = _hangul_with_jongseong(16) # ㅁ batchim (함, 됨, 지킴, 선택함...)


def strip_gloss_markers(text: str) -> str:
    """Strip inline [[word|繁中]] gloss markup and lightweight Markdown emphasis
    so Korean grammar regexes match conjugated forms cleanly."""

    def _repl(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        return re.split(r"[|：:]", inner, maxsplit=1)[0].strip()

    cleaned = GLOSS_TOKEN_RE.sub(_repl, text)
    return re.sub(r"[*_`]+", "", cleaned)


# ---------------------------------------------------------------------------
# All 33 Blueprint §5 Grammar & Lexical Checkpoints
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CurriculumCheckpoint:
    cp_id: str
    act_num: int
    label: str
    patterns: tuple[re.Pattern[str], ...]  # ALL patterns in tuple must match


def _cp(cp_id: str, act_num: int, label: str, *raw_patterns: str) -> CurriculumCheckpoint:
    return CurriculumCheckpoint(
        cp_id=cp_id,
        act_num=act_num,
        label=label,
        patterns=tuple(re.compile(p) for p in raw_patterns),
    )


BLUEPRINT_33_CHECKPOINTS: tuple[CurriculumCheckpoint, ...] = (
    # Act 1 — Yonsei 1 (1-1 & 1-2) · TOPIK 1 (5 checkpoints)
    _cp("CP01", 1, "-입니다/입니까?", r"(?:입니다|입니까|-?입니다\s*/\s*-?입니까)"),
    _cp(
        "CP02",
        1,
        "-아/어요",
        r"(?:-?아\s*/\s*어요|[가-힣]+(?:아요|어요|해요|여요|예요|이에요|와요|워요|봐요|줘요|돼요)(?:[.!?…,\"'」』\s]|$))",
    ),
    _cp(
        "CP03",
        1,
        "에/에서",
        r"(?:에\s*/\s*에서|[가-힣]+에(?:\s|[.,!?…~]|$))",
        r"(?:에\s*/\s*에서|[가-힣]+에서(?:\s|[.,!?…~]|$))",
    ),
    _cp("CP04", 1, "주세요", r"(?:주세요|-?아/어\s*주세요)"),
    _cp("CP05", 1, "-(으)십시오", r"(?:-\(으\)십시오|[가-힣]+(?:십시오|으십시오|십쇼))"),
    # Act 2 — Yonsei 2 (2-1 & 2-2) · TOPIK 2 (7 checkpoints)
    _cp("CP06", 2, "-(으)ㄴ 지", rf"(?:-\(으\)ㄴ\s*지|[{HANGUL_NIEN}]\s+지(?:\s|$|[.,!?…]))"),
    _cp("CP07", 2, "-(으)려면", r"(?:-\(으\)려면|[가-힣]+(?:려면|으려면))"),
    _cp(
        "CP08",
        2,
        "-아야/어야 되다",
        r"(?:-?아야\s*/\s*어야\s*(?:되다|하다)|[가-힣]+(?:아야|어야|해야|여야|와야|워야|봐야|줘야)\s*(?:되|돼|됐|하|해|했))",
    ),
    _cp("CP09", 2, "-(으)ㄹ래요?", rf"(?:-\(으\)ㄹ래요\??|[{HANGUL_RIEUL}]래요|[{HANGUL_RIEUL}]래\?)"),
    _cp("CP10", 2, "-지요?", r"(?:-?지요\??|[가-힣]+(?:지요|죠)(?:\?|[.,!…\s]|$))"),
    _cp(
        "CP11",
        2,
        "-다고/라고/자고 하다",
        r"(?:-?다고\s*/\s*라고\s*/\s*자고\s*하다|[가-힣]+(?:다고|라고|자고|냐고)\s*(?:하|해|했|합|말|전|물)|[가-힣]+(?:대요|래요|재요|냬요))",
    ),
    _cp(
        "CP12",
        2,
        "basic honorifics",
        r"(?:높임말|존댓말|-\(으\)시-|주체\s*높임|계시|계세|드시|드세|잡수시|주무시|말씀하|말씀드리|께서|드리겠|드립니다|오세|가세|하세)",
    ),
    # Act 3 — Yonsei 3 (3-1 & 3-2) · TOPIK 3 (11 checkpoints)
    _cp("CP13", 3, "-더라", r"(?:-?더라(?:고|고요|요)?|[가-힣]+더라(?:고|고요|요)?(?:[.!?…,\"'」』\s]|$))"),
    _cp("CP14", 3, "-곤 하다", r"(?:-?곤\s*하다|[가-힣]+곤\s*(?:하|해|했|합|하더))"),
    _cp("CP15", 3, "-다가도", r"(?:-?다가도|[가-힣]+다가도)"),
    _cp("CP16", 3, "-고 해서", r"(?:-?고\s*해서|[가-힣]+고\s*해서)"),
    _cp("CP17", 3, "곤란할 것 같은데요", r"(?:곤란할\s*것\s*같은데요|곤란할\s*것\s*같|곤란한데요|곤란할\s*듯)"),
    _cp(
        "CP18",
        3,
        "-는다면서요?",
        rf"(?:-?\(?느\)?ㄴ?다면서요\??|(?:[가-힣]+는다|[{HANGUL_NIEN}]다|[가-힣]+이?라|[가-힣]+다)면서요?)",
    ),
    _cp("CP19", 3, "-다니요?", r"(?:-?다니요\??|[가-힣]+(?:다니요|라니요|자니요|냐니요|다니\?|라니\?))"),
    _cp(
        "CP20",
        3,
        "-단 말이에요?",
        r"(?:-?단\s*말이에요\??|[가-힣]*(?:단|란|잔|냔)\s*말(?:이에요|이야|입니까|인가요))",
    ),
    _cp("CP21", 3, "-는데", rf"(?:-?는데|[가-힣]+는데|[{HANGUL_NIEN}]데(?:\s|[.,!?…]|$))"),
    _cp("CP22", 3, "-거든", r"(?:-?거든(?:요)?|[가-힣]+거든(?:요)?(?:[.!?…,\"'」』\s]|$))"),
    _cp("CP23", 3, "-잖아요", r"(?:-?잖아요|[가-힣]+잖아요|[가-힣]+잖아(?:[.!?…,\"'」』\s]|$))"),
    # Act 4 — Yonsei 4 (4-1 & 4-2) · TOPIK 4 (5 checkpoints)
    _cp("CP24", 4, "-는 바람에", r"(?:-?는\s*바람에|[가-힣]+는\s*바람에)"),
    _cp(
        "CP25",
        4,
        "-(으)ㄹ 뿐만 아니라",
        rf"(?:-\(으\)ㄹ\s*뿐만\s*아니라|[{HANGUL_RIEUL}]\s*뿐만?\s*아니라|[가-힣]+뿐만\s*아니라)",
    ),
    _cp(
        "CP26",
        4,
        "-는 척하다",
        rf"(?:-?는\s*척하다|(?:[가-힣]+는|[{HANGUL_NIEN}]|[{HANGUL_RIEUL}])\s*척\s*(?:하|해|했|합|하지|하고|하는))",
    ),
    _cp(
        "CP27",
        4,
        "-는 셈이다",
        rf"(?:-?는\s*셈이다|(?:[가-힣]+는|[{HANGUL_NIEN}]|[{HANGUL_RIEUL}])\s*셈(?:이다|이에요|입니다|이야|이죠|이네요|이었다|이었어))",
    ),
    _cp(
        "CP28",
        4,
        "관용어",
        r"(?:관용어|慣用語|발이\s*넓|눈이\s*높|손이\s*크|귀가\s*얇|입이\s*무겁|입이\s*가볍|발을\s*끊|눈을\s*감|속이\s*타|손을\s*잡|마음을\s*먹|눈에\s*띄|발목을\s*잡|등을\s*돌리|입을\s*다물)",
    ),
    # Act 5 — Yonsei 5 (5-1 & 5-2) · TOPIK 5 (4 checkpoints)
    _cp(
        "CP29",
        5,
        "-ㄴ다/는다",
        rf"(?:-?ㄴ다\s*/\s*는다|[가-힣]+는다(?:[.!?…,\"'」』\s]|$)|[{HANGUL_NIEN}]다(?:[.!?…,\"'」』\s]|$))",
    ),
    _cp(
        "CP30",
        5,
        "속담",
        r"(?:속담|俗諺|諺語|말이\s*씨가\s*된다|낮말은\s*새가|가는\s*말이\s*고와야|등잔\s*밑이\s*어둡|천\s*리\s*길도|소\s*잃고\s*외양간|백지장도\s*맞들면|돌다리도\s*두들겨|호랑이도\s*제\s*말|시작이\s*반|고생\s*끝에\s*낙)",
    ),
    _cp(
        "CP31",
        5,
        "-기 마련이다",
        r"(?:-?기\s*마련이다|[가-힣]+기\s*마련(?:이다|이에요|입니다|이야|이죠|이거든|이었다))",
    ),
    _cp(
        "CP32",
        5,
        "-(으)ㄹ 뿐이다",
        rf"(?:-\(으\)ㄹ\s*뿐이다|[{HANGUL_RIEUL}]\s*뿐(?:이다|이에요|입니다|이야|이죠|이었다|이었어|이네))",
    ),
    # Act 6 — Yonsei 6 (6-1 & 6-2) · TOPIK 6 (1 checkpoint)
    _cp(
        "CP33",
        6,
        "사자성어",
        r"(?:사자성어|四字成語|진퇴양난|進退兩難|동고동락|同苦同樂|일편단심|一片丹心|고진감래|苦盡甘來|인과응보|因果應報|전화위복|轉禍爲福|결초보은|結草報恩|사면초가|四面楚歌|유비무환|有備無患|자승자박|自繩自縛|백년가약|百年佳約|이심전심|以心傳心|동병상련|同病相憐|절체절명|絕體絕命)",
    ),
)

CHECKPOINT_BY_ID: dict[str, CurriculumCheckpoint] = {cp.cp_id: cp for cp in BLUEPRINT_33_CHECKPOINTS}

SUPPLEMENTAL_CURRICULUM_PATTERNS: dict[str, re.Pattern[str]] = {
    "act1_numbers_time": re.compile(r"(?:시간|숫자|몇\s*시|\d+\s*시|\d+\s*분|원|點|時間|數字)"),
    "act1_shopping": re.compile(r"(?:쇼핑|얼마|사다|사고|사요|깎아|買|購物|便利商店|超市|편의점|마트)"),
    "act1_transport": re.compile(r"(?:교통|버스|지하철|역|公車|地鐵|交通|公車站)"),
    "act1_phone": re.compile(r"(?:전화|여보세요|통화|電話|來電)"),
    "act1_weather": re.compile(r"(?:날씨|비|맑|춥|덥|바람|天氣|下雨|晴)"),
    "act4_sino_korean": re.compile(r"(?:한자어|漢字語|漢字詞|漢字詞根)"),
    "act4_media": re.compile(r"(?:기사|보도|신문|뉴스|報導|新聞|媒體)"),
    "act4_persuasion": re.compile(r"(?:설득|說服|論證)"),
    "act5_topik_q51_53": re.compile(r"(?:Q51|Q52|Q53|51\s*[~–\-]\s*53|51\s*번|52\s*번|53\s*번)", re.IGNORECASE),
    "act6_geonman": re.compile(r"(?:-?건만|[가-힣]+건만)"),
    "act6_ttareumida": re.compile(rf"(?:-\(으\)ㄹ\s*따름이다|[{HANGUL_RIEUL}]\s*따름(?:이다|입니다|이에요|일\s*뿐))"),
    "act6_jirado": re.compile(rf"(?:-\(으\)ㄹ지라도|[{HANGUL_RIEUL}]지라도)"),
    "act6_eumyroseo": re.compile(rf"(?:-\(으\)ㅁ으로써|[{HANGUL_MIEUM}]으로써|음으로써)"),
}


def check_blueprint_checkpoint(cp_id: str, text: str) -> bool:
    """Return True if Blueprint §5 checkpoint `cp_id` matches `text` (gloss-stripped)."""
    cp = CHECKPOINT_BY_ID[cp_id]
    cleaned = strip_gloss_markers(text)
    return all(pat.search(cleaned) is not None for pat in cp.patterns)


# ---------------------------------------------------------------------------
# Zero-False-Positive Taiwan Traditional vs. Simplified Chinese Detector
# ---------------------------------------------------------------------------

# Strictly genuine Taiwan Traditional homographs (NO Simplified-only chars!).
HOMOGRAPH_ALLOWLIST: frozenset[str] = frozenset(
    "姜台后干面里系制表余松范采云著裡裏么丰藏返适种胜据筑"
)

# Strictly visually-identical Unicode pixel-twins / HK-TW orthographic variants outside CP950.
# Unmistakably Simplified characters (启, 凭, 厨, 叠, 娱, 妆, 夹, 颊, 侠, 狭, 峡, 挟, 陕,
# 脚, 决, 复, 异, 气, 机, 极, 听, 体, 万, 与) are INTENTIONALLY KEPT IN SIMPLIFIED_ONLY_CHARS.
TWIN_AND_VARIANT_EXCLUSIONS: frozenset[str] = frozenset(
    "着温黄户强却内册丢叙"
    "冲况净凉减凑"
    "没别宫吕吴兑悦脱税蜕抛剥静虚嘘彦禄刹厦卧猫猪烟兹摇遥瑶谣"
    "争挣睁狰"
    "横凛删匀咏哟够奥晋渊滚秃舆荫葱"
)

# Strictly Simplified-only characters that happen to exist as obsolete archaic Big5/CP950 glyphs
# and are NEVER valid modern Taiwan Traditional Chinese prose.
EXPLICIT_SIMPLIFIED_ADDITIONS: frozenset[str] = frozenset("复异气机极听体万与")

_FALLBACK_SC_CORE: str = (
    "复异气机极听体万与这说们为进国语韩门开关时间觉现实发简书会来东对无长车风飞马鱼鸟龙"
    "启凭厨叠娱妆夹颊侠狭峡挟陕脚决"
    "问见观视让请认识记词话读谁谈谢译计论设证评诉试诗诚该详误诸诺课调谋谨谱"
    "红约级纪线经结给统继续练细终组织综绿维编缓缘缩纵缝缠缴"
    "钱铁银锁错钟钢针钉锦键镇镜锋锐锅链销铭铸钻饭饮饰饱饼馆饿馋馅饶饲饯"
    "阳阴阵阶际陆陈险随隐难页顶项顺须顽顾顿预领颇频题颜额头"
    "买卖学点电爱梦声戏战应广场当张从众业两严个临丽举义乐习乡乱产亲亿仅"
    "传伤伦伪侣侦侧侨债倾偿储兰兴养兽写军农冻凯击创剧刘剂办务动劳势劝"
    "区医华协单历厉压厌参双变号图团处导将尔层属岁岛广归彻总担样权欢"
    "汉灭灯状独画礼积称稳竞笔蓝虽补装财责贤败货质贪贫购贯贴贵贷贸费贺资赏"
    "赛赞赢赵跃轨转轮软轻载较辅辆辈辉输辞边辽达迁过迈运还远违连迟迹选逊递"
    "逻遗邻郑释闪闭闯闲闷闹闻阅阔驱验骑骗骤鲁鲜鸡鸣鸭鹤麦齐齿"
)


def _build_simplified_only_chars() -> frozenset[str]:
    try:
        sc_set: set[str] = set()
        for hi in range(0xB0, 0xD8):
            for lo in range(0xA1, 0xFF):
                if hi == 0xD7 and lo > 0xF9:
                    continue
                try:
                    ch = bytes([hi, lo]).decode("gb2312")
                except UnicodeDecodeError:
                    continue
                if not ("\u4e00" <= ch <= "\u9fff"):
                    continue
                try:
                    ch.encode("cp950")
                    continue
                except UnicodeEncodeError:
                    pass
                try:
                    ch.encode("big5")
                    continue
                except UnicodeEncodeError:
                    pass
                sc_set.add(ch)
        sc_set |= EXPLICIT_SIMPLIFIED_ADDITIONS
        sc_set -= HOMOGRAPH_ALLOWLIST
        sc_set -= TWIN_AND_VARIANT_EXCLUSIONS
        return frozenset(sc_set)
    except LookupError:
        return (
            (frozenset(_FALLBACK_SC_CORE) | EXPLICIT_SIMPLIFIED_ADDITIONS)
            - HOMOGRAPH_ALLOWLIST
            - TWIN_AND_VARIANT_EXCLUSIONS
        )


SIMPLIFIED_ONLY_CHARS: frozenset[str] = _build_simplified_only_chars()
_URL_RE: re.Pattern[str] = re.compile(r"https?://[^\s)>`\"']+")
_INLINE_CODE_RE: re.Pattern[str] = re.compile(r"`[^`\n]+`")


def detect_simplified_chinese(text: str, *, skip_code_spans: bool = False) -> list[dict[str, object]]:
    """Detect unambiguous Simplified-Chinese-only character leaks.

    Returns list of dicts: {line, col, char, codepoint, context}.
    Automatically skips Hangul, ASCII, URLs, Taiwan Traditional Chinese,
    Korean Hanja, genuine Taiwan homographs, and visual pixel-twin variants.
    """
    violations: list[dict[str, object]] = []
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = _URL_RE.sub(lambda m: " " * len(m.group(0)), raw_line)
        if skip_code_spans:
            line = _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
        for col, ch in enumerate(line, start=1):
            if ch in SIMPLIFIED_ONLY_CHARS:
                lo = max(0, col - 11)
                hi = min(len(raw_line), col + 10)
                violations.append(
                    {
                        "line": lineno,
                        "col": col,
                        "char": ch,
                        "codepoint": f"U+{ord(ch):04X}",
                        "context": raw_line[lo:hi],
                    }
                )
    return violations


# ---------------------------------------------------------------------------
# Combinatorial Affinity Economy Engine
# ---------------------------------------------------------------------------


def enumerate_affinity_economy(
    base: int = 20,
    slots: int = 16,
    slot_pts: int = 10,
    threshold: int = 100,
    runner_up_threshold: int = 70,
) -> dict[str, object]:
    """Exhaustively enumerate all C(slots + 3, 3) integer compositions across 4 LIs."""
    by_winners: dict[int, int] = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
    double_compositions: list[tuple[int, int, int, int]] = []
    double_ending_ids: list[str] = []
    single_with_runnerup_70 = 0
    single_without_runnerup_70 = 0
    total = 0

    for a in range(slots + 1):
        for b in range(slots - a + 1):
            for c in range(slots - a - b + 1):
                d = slots - a - b - c
                total += 1
                affs = (
                    base + a * slot_pts,
                    base + b * slot_pts,
                    base + c * slot_pts,
                    base + d * slot_pts,
                )
                winners = [CANONICAL_LIS[i] for i, pts in enumerate(affs) if pts >= threshold]
                by_winners[len(winners)] += 1
                if len(winners) == 2:
                    double_compositions.append((a, b, c, d))
                    pair = tuple(sorted(winners))
                    double_ending_ids.append(f"double_{pair[0]}_{pair[1]}")
                elif len(winners) == 1:
                    other_pts = [pts for i, pts in enumerate(affs) if CANONICAL_LIS[i] != winners[0]]
                    if max(other_pts) >= runner_up_threshold:
                        single_with_runnerup_70 += 1
                    else:
                        single_without_runnerup_70 += 1

    # Anti-exploit check for +3 immediate + +7 capped redemption <= +10/slot
    capped_redemption_ok = True
    max_distributable = slots * slot_pts
    for k in range(slots + 1):
        for r in range(k + 1):
            pts = (slots - k) * slot_pts + k * 3 + r * 7
            if pts > max_distributable:
                capped_redemption_ok = False

    return {
        "total": total,
        "by_winners": by_winners,
        "double_compositions": double_compositions,
        "double_ending_ids": sorted(double_ending_ids),
        "single_with_runnerup_70": single_with_runnerup_70,
        "single_without_runnerup_70": single_without_runnerup_70,
        "capped_redemption_ok": capped_redemption_ok,
    }


# ---------------------------------------------------------------------------
# Parsed Document Data Model
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class VideoCue:
    token: str
    line_no: int
    act_num: int | None
    owner_id: str
    context_kind: str
    is_schema_pattern: bool
    is_valid_ascii: bool


@dataclass(slots=True)
class GlossToken:
    raw: str
    term: str
    gloss: str
    line_no: int
    act_num: int | None
    owner_id: str


@dataclass(slots=True)
class ParsedSection:
    title: str
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str


@dataclass(slots=True)
class ParsedBeat:
    beat_id: str
    num: int
    act_num: int
    ch_num: int
    title: str
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str
    section_order: list[str] = field(default_factory=list)
    section_offsets: dict[str, int] = field(default_factory=dict)
    summary_text: str = ""
    dialogue_text: str = ""
    choice_text: str = ""
    flashback_text: str | None = None
    gm_note_text: str = ""
    speakers: list[str] = field(default_factory=list)
    dialogue_turns: int = 0
    hangul_count: int = 0
    gloss_tokens: list[str] = field(default_factory=list)
    main_cues: list[str] = field(default_factory=list)
    callback_cues: list[str] = field(default_factory=list)
    all_cues: list[str] = field(default_factory=list)
    has_pass_branch: bool = False
    has_mistake_branch: bool = False
    has_callback_hook: bool = False
    choice_remaining_pts: int | None = None
    gm_yonsei_unit: str | None = None
    gm_topik_level: int | None = None
    gm_target_grammar: str | None = None
    gm_culture_note: str | None = None
    gm_stage_mood_raw: str | None = None
    gm_stage_mood: str | None = None
    gm_stage_moods: list[str] = field(default_factory=list)
    gm_h3_presets: list[str] = field(default_factory=list)
    gm_shared_base_raw: str | None = None
    gm_shared_base_delta: int | None = None
    gm_cumulative_num: int | None = None
    gm_cumulative_den: int | None = None
    gm_video_cues: list[str] = field(default_factory=list)
    gm_video_cues_raw: str | None = None


@dataclass(slots=True)
class ParsedFTEntry:
    slot_id: str
    slot_num: int
    li_id: str
    raw_text: str
    hook_text: str
    dialogue_turns: int
    hangul_count: int
    gloss_tokens: list[str]
    has_pivotal_prompt: bool
    register_mentions: list[str]
    has_pass_reaction: bool
    has_mistake_reaction: bool
    has_callback_hook: bool
    pass_points: int | None
    mistake_points: int | None
    callback_points: int | None
    max_points: int | None
    ft_cues: list[str]
    any_ft_cues: list[str]
    cb_cues: list[str]
    any_cb_cues: list[str]
    all_cues: list[str]


@dataclass(slots=True)
class ParsedFTSlot:
    slot_id: str
    num: int
    act_num: int
    ch_num: int
    title: str
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str
    li_entries: dict[str, ParsedFTEntry] = field(default_factory=dict)


@dataclass(slots=True)
class ParsedFlashback:
    fb_id: str
    kind: str  # "muffled" | "clear"
    li_id: str | None
    canonical_li_id: str
    act_num: int | None
    ch_num: int | None
    beat_id: str | None
    line_no: int
    start_offset: int
    raw_text: str
    korean_lines: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ParsedEnding:
    ending_id: str
    kind: str  # "single" | "double" | "none"
    li_ids: tuple[str, ...]
    title: str
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str
    cues: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ParsedChapter:
    ch_num: int
    act_num: int
    heading_level: int
    raw_heading: str
    title: str
    half_book: str | None
    topik_level: int | None
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str


@dataclass(slots=True)
class ParsedAct:
    act_num: int
    title: str
    start_line: int
    end_line: int
    start_offset: int
    end_offset: int
    raw_text: str
    clean_text: str
    chapter_nums: list[int] = field(default_factory=list)
    beat_ids: list[str] = field(default_factory=list)
    slot_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ParsedDocument:
    path: Path | None
    raw_text: str
    clean_text: str
    lines: list[str]
    h1_title: str | None
    world_bible_text: str
    toc_text: str
    acts: dict[int, ParsedAct]
    act_occurrences: list[tuple[int, int]]
    chapters: dict[int, ParsedChapter]
    chapter_occurrences: list[tuple[int, int]]
    beats: dict[str, ParsedBeat]
    beat_occurrences: list[tuple[str, int]]
    ft_slots: dict[str, ParsedFTSlot]
    ft_slot_occurrences: list[tuple[str, int]]
    flashbacks: dict[str, ParsedFlashback]
    all_flashback_mentions: list[ParsedFlashback]
    endings: dict[str, ParsedEnding]
    ending_mentions: dict[str, list[int]]
    pre_dawn_window: ParsedSection | None
    standoff_section: ParsedSection | None
    runner_up_section: ParsedSection | None
    ng_plus_section: ParsedSection | None
    video_cues: list[VideoCue]
    all_video_cues: list[str]
    gloss_tokens: list[GlossToken]
    unbalanced_fence_count: int


# ---------------------------------------------------------------------------
# Heading & Extraction Regexes
# ---------------------------------------------------------------------------

_FENCE_RE = re.compile(r"^\s*```")
_ATX_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")

_ACT_HEADING_RE = re.compile(
    r"^(#{2})\s+Act\s*([1-6])(?:\b|[\s｜|：:—–\-（(])(.*)$", re.IGNORECASE
)
_CHAPTER_HEADING_RE = re.compile(
    r"^(#{2,4})\s*第\s*0?(\d{1,2})\s*章(?:\s*[｜|：:—–\-]\s*|\s+)(.*)$"
)
_BEAT_HEADING_RE = re.compile(
    r"^(#{3,4})\s*(?:Main\s+(?:Story\s+)?)?Beat\s+B(\d{2})(?:\s*[｜|：:—–\-]\s*|\s+)(.*)$",
    re.IGNORECASE,
)
_BEAT_FALLBACK_RE = re.compile(
    r"^(#{3,4})\s*B(\d{2})\s*[｜|：:—–\-]\s*(.*)$"
)
_FT_HEADING_RE = re.compile(
    r"^(#{3,4})\s*(?:Free-Time\s+Slot\s+)?FT-(\d{2})(?:\s*[｜|：:—–\-]\s*|\s+)(.*)$",
    re.IGNORECASE,
)
_BEAT_SUB_RE = re.compile(
    r"^(#{4,5})\s*【\s*(速讀劇情摘要|Dialogue-First\s*演出劇本|關鍵韓語抉擇點|記憶碎片觸發)[^】]*】(.*)$"
)

_YONSEI_BOOK_RE = re.compile(
    r"(?:연세\s*한국어|Yonsei(?:\s*Korean)?|延世(?:韓國語|韓語)?)\s*([1-6]-[12])",
    re.IGNORECASE,
)
_TOPIK_LEVEL_RE = re.compile(r"TOPIK\s*(?:I{1,2}\s*)?([1-6])\b", re.IGNORECASE)

_PREDAWN_HEADING_RE = re.compile(
    r"(?:Pre-Dawn\s+Callback\s+Window|黎明前錯題回收|黎明前回收視窗)", re.IGNORECASE
)
_STANDOFF_HEADING_RE = re.compile(
    r"(?:Climax\s+Standoff|高潮對峙|진퇴양난)", re.IGNORECASE
)
_RUNNER_UP_HEADING_RE = re.compile(
    r"(?:Runner-Up\s+Blessing|亞軍祝福|體面祝福|落選祝福)", re.IGNORECASE
)
_NG_PLUS_HEADING_RE = re.compile(
    r"(?:11-Ending\s+Gallery|結局畫廊|結局圖鑑|New\s*Game\+|NG\+|二周目)", re.IGNORECASE
)

_ENDING_ID_RE = re.compile(
    r"\b(" + "|".join(re.escape(eid) for eid in CANONICAL_ENDINGS) + r")\b"
)
_FB_ID_RE = re.compile(r"\b(FB-(M|C)([1-4]))\b")

_BACKTICK_MP4_RE = re.compile(r"`([^`\n]*?\.mp4)`", re.IGNORECASE)
_BARE_MP4_RE = re.compile(
    r"([^\s`\"'()\[\]（）「」『』,;:：、，。]+?\.mp4)(?=$|[\s\"'()\[\]（）「」『』,;:：、，。])",
    re.IGNORECASE,
)
_SCHEMA_META_RE = re.compile(r"[<>\[\]^$*+{}]")

_REGISTER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("반말", re.compile(r"(?:반말|平語)")),
    ("해요체", re.compile(r"(?:해요체|親切敬語|禮貌體|日常敬語)")),
    ("하십시오체", re.compile(r"(?:하십시오체|格式敬語|格式體)")),
    ("높임말", re.compile(r"(?:높임말|敬語|尊稱)")),
    ("문어체", re.compile(r"(?:문어체|書面體|文語體)")),
    ("해라체", re.compile(r"(?:해라체|古雅體|平稱書面)")),
    ("말 놓기", re.compile(r"(?:말\s*놓기|改說平語|放下敬語)")),
)


# ---------------------------------------------------------------------------
# Internal Parsing Helpers
# ---------------------------------------------------------------------------


def _build_line_offsets(text: str) -> tuple[list[str], list[int]]:
    lines = text.splitlines(keepends=True)
    offsets: list[int] = []
    pos = 0
    for ln in lines:
        offsets.append(pos)
        pos += len(ln)
    offsets.append(pos)  # sentinel for end of file
    stripped_lines = [ln.rstrip("\r\n") for ln in lines]
    return stripped_lines, offsets


def _extract_mp4_tokens_on_line(line: str) -> list[str]:
    """Two-pass extraction: backticked tokens first, then unbackticked bare tokens."""
    found: list[tuple[int, str]] = []
    occupied: list[tuple[int, int]] = []

    for m in _BACKTICK_MP4_RE.finditer(line):
        tok = m.group(1).strip()
        if tok:
            found.append((m.start(), tok))
            occupied.append((m.start(), m.end()))

    for m in _BARE_MP4_RE.finditer(line):
        s, e = m.start(1), m.end(1)
        if any(not (e <= os_ or s >= oe_) for os_, oe_ in occupied):
            continue
        tok = m.group(1).strip()
        if tok:
            found.append((s, tok))

    found.sort(key=lambda item: item[0])
    return [tok for _, tok in found]


def _extract_mp4_tokens(text: str) -> list[str]:
    tokens: list[str] = []
    for line in text.splitlines():
        tokens.extend(_extract_mp4_tokens_on_line(line))
    return tokens


def _match_li_in_heading(heading_text: str) -> str | None:
    """Return the first canonical LI ID matched inside a sub-entry heading."""
    best_pos: int | None = None
    best_li: str | None = None
    lower = heading_text.lower()
    for li_id, aliases in LI_ALIASES.items():
        for alias in aliases:
            idx = lower.find(alias.lower())
            if idx != -1 and (best_pos is None or idx < best_pos):
                best_pos = idx
                best_li = li_id
    return best_li


def _detect_speakers(text: str) -> list[str]:
    found: list[str] = []
    for li_id, aliases in LI_ALIASES.items():
        if any(alias in text for alias in aliases):
            found.append(li_id)
    return found


def _count_korean_dialogue_turns(text: str) -> int:
    turns = 0
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith(">"):
            continue
        if len(HANGUL_RE.findall(line)) >= 2:
            # Exclude pure metadata lines that have no dialogue punctuation/speaker/gloss
            if any(
                marker in line
                for marker in (
                    "：",
                    ":",
                    "「",
                    "『",
                    '"',
                    "[[",
                    "하민준",
                    "서도윤",
                    "강태현",
                    "백연우",
                    "河敏俊",
                    "徐道允",
                    "姜泰賢",
                    "白延宇",
                    "你",
                    "나",
                    "NPC",
                    "醫師",
                    "職員",
                    "稽查",
                )
            ):
                turns += 1
    return turns


def _extract_gm_note(beat_lines: list[str], beat_start_line: int, line_offsets: list[int]) -> tuple[str, int | None]:
    """Extract the `> [!NOTE] GM 製作註記` blockquote inside a beat."""
    n = len(beat_lines)
    for idx, line in enumerate(beat_lines):
        if re.match(r"^\s*>\s*\[!NOTE\]", line, re.IGNORECASE):
            # Gather contiguous blockquote lines
            end_idx = idx
            while end_idx < n and re.match(r"^\s*>", beat_lines[end_idx]):
                end_idx += 1
            block_lines = beat_lines[idx:end_idx]
            block_text = "\n".join(block_lines)
            if "GM" in block_text or "Yonsei" in block_text or "製作註記" in block_text:
                abs_line = beat_start_line + idx
                offset = line_offsets[abs_line - 1]
                return block_text, offset
    return "", None


def _parse_gm_fields(beat: ParsedBeat) -> None:
    if not beat.gm_note_text:
        return
    # Strip blockquote '>' markers, list bullets, and bold/italic markers per line
    cleaned_lines: list[str] = []
    for raw_line in beat.gm_note_text.splitlines():
        s = re.sub(r"^\s*>\s?", "", raw_line).strip()
        s = re.sub(r"^[-*+•]\s*", "", s)
        s = s.replace("**", "").replace("__", "")
        cleaned_lines.append(s)

    def _find_field(pattern: str) -> str | None:
        rx = re.compile(pattern, re.IGNORECASE)
        for ln in cleaned_lines:
            m = rx.search(ln)
            if m:
                return m.group(1).strip()
        return None

    beat.gm_yonsei_unit = _find_field(r"(?:Yonsei\s*Unit|延世單元)\s*[：:]\s*(.+)")
    topik_raw = _find_field(r"(?:TOPIK\s*Level|TOPIK\s*等級)\s*[：:]\s*(.+)")
    if topik_raw:
        m = re.search(r"([1-6])", topik_raw)
        if m:
            beat.gm_topik_level = int(m.group(1))
    beat.gm_target_grammar = _find_field(r"(?:Target\s*Grammar|目標文法)\s*[：:]\s*(.+)")
    beat.gm_culture_note = _find_field(
        r"(?:Culture\s*Note(?:\s*[（(][^）)]*[）)])?|서울\s*문화\s*노트|首爾文化筆記)\s*[：:]\s*(.+)"
    )

    mood_raw = _find_field(r"(?:Stage\s*Mood(?:\s*[&＆/+]\s*H3\s*Preset)?|H3\s*Preset)\s*[：:]\s*(.+)")
    beat.gm_stage_mood_raw = mood_raw
    if mood_raw:
        moods = [m.lower() for m in re.findall(r"\b(normal|flashback|magic)\b", mood_raw, re.IGNORECASE)]
        # Preserve order without duplicates
        seen_m: list[str] = []
        for m_tok in moods:
            if m_tok not in seen_m:
                seen_m.append(m_tok)
        beat.gm_stage_moods = seen_m
        beat.gm_stage_mood = seen_m[0] if seen_m else None

        # Extract H3 presets (note 'magic' can be both mood & preset; look specifically after H3/Preset or whole line)
        preset_segment = mood_raw
        m_preset_part = re.search(r"(?:H3\s*Preset|Preset|預設)[：:\s=]+(.+)$", mood_raw, re.IGNORECASE)
        if m_preset_part:
            preset_segment = m_preset_part.group(1)
        presets = [
            p.lower()
            for p in re.findall(r"\b(warm|blush|shock|magic|idle)\b", preset_segment, re.IGNORECASE)
        ]
        if not presets:
            presets = [
                p.lower()
                for p in re.findall(r"\b(warm|blush|shock|magic|idle)\b", mood_raw, re.IGNORECASE)
            ]
        seen_p: list[str] = []
        for p_tok in presets:
            if p_tok not in seen_p:
                seen_p.append(p_tok)
        beat.gm_h3_presets = seen_p

    base_raw = _find_field(r"(?:Shared\s*Base\s*Delta|主線基礎好感)\s*[：:]\s*(.+)")
    beat.gm_shared_base_raw = base_raw
    if base_raw:
        m_delta = re.search(r"\+\s*(\d+)", base_raw)
        if m_delta:
            beat.gm_shared_base_delta = int(m_delta.group(1))
        m_cum = re.search(r"(\d{1,2})\s*/\s*(\d{1,2})", base_raw)
        if m_cum:
            beat.gm_cumulative_num = int(m_cum.group(1))
            beat.gm_cumulative_den = int(m_cum.group(2))

    cues_raw = _find_field(r"(?:Video\s*Cue\s*IDs?|影片\s*Cue\s*ID)\s*[：:]\s*(.+)")
    beat.gm_video_cues_raw = cues_raw
    beat.gm_video_cues = _extract_mp4_tokens(beat.gm_note_text)


def _parse_beat_internals(
    beat: ParsedBeat,
    lines: list[str],
    line_offsets: list[int],
) -> None:
    beat_lines = lines[beat.start_line - 1 : beat.end_line]
    sub_blocks: list[tuple[str, int, int]] = []  # (key, rel_start_idx, abs_offset)

    key_map = {
        "速讀劇情摘要": "summary",
        "關鍵韓語抉擇點": "choice",
        "記憶碎片觸發": "flashback",
    }

    in_fence = False
    for idx, line in enumerate(beat_lines):
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _BEAT_SUB_RE.match(line)
        if m:
            label = m.group(2).strip()
            key = "dialogue" if "Dialogue-First" in label else key_map[label]
            abs_line = beat.start_line + idx
            sub_blocks.append((key, idx, line_offsets[abs_line - 1]))

    gm_text, gm_offset = _extract_gm_note(beat_lines, beat.start_line, line_offsets)
    beat.gm_note_text = gm_text
    gm_rel_idx: int | None = None
    if gm_offset is not None:
        for idx, line in enumerate(beat_lines):
            if line_offsets[beat.start_line + idx - 1] == gm_offset:
                gm_rel_idx = idx
                break

    # Build ordered section timeline (sub_blocks + gm_note)
    timeline: list[tuple[int, str]] = [(offset, key) for key, _, offset in sub_blocks]
    if gm_offset is not None:
        timeline.append((gm_offset, "gm_note"))
    timeline.sort(key=lambda t: t[0])

    for offset, key in timeline:
        if key not in beat.section_offsets:
            beat.section_offsets[key] = offset
            beat.section_order.append(key)

    # Slice text for each subsection (stopping at next subsection or GM note blockquote)
    for i, (key, rel_start, _) in enumerate(sub_blocks):
        rel_end = len(beat_lines)
        if i + 1 < len(sub_blocks):
            rel_end = min(rel_end, sub_blocks[i + 1][1])
        if gm_rel_idx is not None and gm_rel_idx > rel_start:
            rel_end = min(rel_end, gm_rel_idx)
        body = "\n".join(beat_lines[rel_start + 1 : rel_end]).strip()
        if key == "summary":
            beat.summary_text = body
        elif key == "dialogue":
            beat.dialogue_text = body
        elif key == "choice":
            beat.choice_text = body
        elif key == "flashback":
            beat.flashback_text = "\n".join(beat_lines[rel_start:rel_end]).strip()

    # Parse dialogue & choice attributes
    beat.speakers = _detect_speakers(beat.dialogue_text)
    beat.dialogue_turns = _count_korean_dialogue_turns(beat.dialogue_text)
    beat.hangul_count = len(HANGUL_RE.findall(beat.dialogue_text))
    beat.gloss_tokens = [m.group(1).strip() for m in GLOSS_TOKEN_RE.finditer(beat.dialogue_text)]

    dialogue_cues = _extract_mp4_tokens(beat.dialogue_text)
    choice_cues = _extract_mp4_tokens(beat.choice_text)
    _parse_gm_fields(beat)

    all_beat_cues = _extract_mp4_tokens(beat.raw_text)
    beat.all_cues = list(dict.fromkeys(all_beat_cues))
    beat.main_cues = list(
        dict.fromkeys(c for c in dialogue_cues + beat.gm_video_cues if not c.lower().startswith("cb_"))
    )
    beat.callback_cues = list(
        dict.fromkeys(c for c in choice_cues + beat.gm_video_cues if c.lower().startswith("cb_"))
    )

    # Choice branch flags
    beat.has_pass_branch = bool(re.search(r"(?:自然韓語選項|Pass|通過|正確選項)", beat.choice_text, re.IGNORECASE))
    beat.has_mistake_branch = bool(
        re.search(r"(?:誤解失誤選項|Mistake|失誤選項|錯誤選項)", beat.choice_text, re.IGNORECASE)
    )
    beat.has_callback_hook = bool(
        beat.callback_cues
        or re.search(r"(?:錯題回收場景|Callback\s*Hook|全新錯題回收)", beat.choice_text, re.IGNORECASE)
    )
    clean_choice = strip_gloss_markers(beat.choice_text)
    m_rem = re.search(r"remainingPts\s*[：:=]\s*(\d+)", clean_choice, re.IGNORECASE)
    if m_rem:
        beat.choice_remaining_pts = int(m_rem.group(1))
    elif re.search(r"(?:0\s*(?:點)?好感|不扣除|不額外加分|無好感變動|remainingPts\s*0)", clean_choice, re.IGNORECASE):
        beat.choice_remaining_pts = 0


def _parse_ft_li_entry(slot: ParsedFTSlot, li_id: str, entry_text: str) -> ParsedFTEntry:
    # Hook text: look for explicit Hook/地點 line or first non-heading content lines
    hook_lines: list[str] = []
    for raw_ln in entry_text.splitlines()[1:]:
        ln = raw_ln.strip()
        if not ln:
            continue
        if re.search(r"(?:情境|Hook|地點|晚間|Location|場景)", ln, re.IGNORECASE):
            hook_lines.append(ln)
            break
    if not hook_lines:
        for raw_ln in entry_text.splitlines()[1:]:
            ln = raw_ln.strip()
            if ln:
                hook_lines.append(ln)
                break
    hook_text = " ".join(hook_lines)

    dialogue_turns = _count_korean_dialogue_turns(entry_text)
    hangul_count = len(HANGUL_RE.findall(entry_text))
    gloss_tokens = [m.group(1).strip() for m in GLOSS_TOKEN_RE.finditer(entry_text)]
    has_pivotal_prompt = bool(
        re.search(r"(?:抉擇|提示|Prompt|韓語提問|關鍵提問|關鍵回應|選擇)", entry_text, re.IGNORECASE)
    )

    register_mentions = [name for name, rx in _REGISTER_PATTERNS if rx.search(entry_text)]

    has_pass_reaction = bool(re.search(r"(?:Pass|自然韓語|通過|正確|\+10)", entry_text, re.IGNORECASE))
    has_mistake_reaction = bool(re.search(r"(?:Mistake|失誤|誤解|錯題|\+\s*[1-9]\b)", entry_text, re.IGNORECASE))

    all_cues = list(dict.fromkeys(_extract_mp4_tokens(entry_text)))
    ft_pat = re.compile(rf"^ft_{slot.num:02d}_{li_id}_[a-z0-9_]+\.mp4$")
    cb_pat = re.compile(rf"^cb_{slot.num:02d}_{li_id}_[a-z0-9_]+\.mp4$")
    ft_cues = [c for c in all_cues if ft_pat.match(c)]
    any_ft_cues = [c for c in all_cues if c.lower().startswith("ft_")]
    cb_cues = [c for c in all_cues if cb_pat.match(c)]
    any_cb_cues = [c for c in all_cues if c.lower().startswith("cb_")]
    has_callback_hook = bool(
        cb_cues or any_cb_cues or re.search(r"(?:Callback|回收場景|錯題回收)", entry_text, re.IGNORECASE)
    )

    # Parse point numbers carefully so mutations like +5/+10 (max +15) are detected
    # while allowing longer vivid Traditional Chinese prose between labels and point deltas.
    clean_entry = strip_gloss_markers(entry_text)
    pass_pts: int | None = None
    mistake_pts: int | None = None
    callback_pts: int | None = None
    max_pts: int | None = None

    m_pass = re.search(
        r"(?:Pass|自然韓語|通過|正確)(?:(?!Mistake|失誤|誤解)[^\n]){0,200}?\+\s*(\d+)",
        clean_entry,
        re.IGNORECASE,
    )
    if m_pass:
        pass_pts = int(m_pass.group(1))
    m_mis = re.search(
        r"(?:Mistake|失誤|誤解)(?:(?!Callback|回收|補回|補償|redemption)[^\n]){0,200}?\+\s*(\d+)",
        clean_entry,
        re.IGNORECASE,
    )
    if m_mis:
        mistake_pts = int(m_mis.group(1))
    m_cb = re.search(
        r"(?:Callback|回收|補回|補償|redemption)(?:(?!max|上限|最高|ceiling)[^\n]){0,220}?\+\s*(\d+)",
        clean_entry,
        re.IGNORECASE,
    )
    if m_cb:
        callback_pts = int(m_cb.group(1))
    m_max = re.search(
        r"(?:max|上限|最高|ceiling)\s*(?:為|至|[：:=])?\s*\+?\s*(\d+)",
        clean_entry,
        re.IGNORECASE,
    )
    if m_max:
        max_pts = int(m_max.group(1))

    return ParsedFTEntry(
        slot_id=slot.slot_id,
        slot_num=slot.num,
        li_id=li_id,
        raw_text=entry_text,
        hook_text=hook_text,
        dialogue_turns=dialogue_turns,
        hangul_count=hangul_count,
        gloss_tokens=gloss_tokens,
        has_pivotal_prompt=has_pivotal_prompt,
        register_mentions=register_mentions,
        has_pass_reaction=has_pass_reaction,
        has_mistake_reaction=has_mistake_reaction,
        has_callback_hook=has_callback_hook,
        pass_points=pass_pts,
        mistake_points=mistake_pts,
        callback_points=callback_pts,
        max_points=max_pts,
        ft_cues=ft_cues,
        any_ft_cues=any_ft_cues,
        cb_cues=cb_cues,
        any_cb_cues=any_cb_cues,
        all_cues=all_cues,
    )


def _segment_ft_slot(slot: ParsedFTSlot, lines: list[str]) -> None:
    """Resilient 3-strategy 4-LI segmenter inside each Free-Time Slot."""
    slot_lines = lines[slot.start_line - 1 : slot.end_line]
    body_lines = slot_lines[1:]  # skip slot heading line

    # Strategy 1: Subheadings ^#{4,6} containing an LI alias
    sub_starts: list[tuple[int, str]] = []
    for idx, line in enumerate(body_lines):
        if re.match(r"^#{4,6}\s+", line):
            li = _match_li_in_heading(line)
            if li is not None:
                sub_starts.append((idx, li))

    if sub_starts:
        for i, (start_idx, li) in enumerate(sub_starts):
            end_idx = sub_starts[i + 1][0] if i + 1 < len(sub_starts) else len(body_lines)
            seg_text = "\n".join(body_lines[start_idx:end_idx]).strip()
            slot.li_entries[li] = _parse_ft_li_entry(slot, li, seg_text)
        return

    # Strategy 2: Bold bullet / bold header lines (only if Strategy 1 found no LI subheadings)
    bold_starts: list[tuple[int, str]] = []
    for idx, line in enumerate(body_lines):
        m = re.match(r"^(?:[-*+]|\d+[.)])?\s*\*\*([^*\n]+)\*\*", line.strip())
        if m:
            li = _match_li_in_heading(m.group(1))
            if li is not None and all(existing_li != li for _, existing_li in bold_starts):
                bold_starts.append((idx, li))
    if bold_starts:
        for i, (start_idx, li) in enumerate(bold_starts):
            end_idx = bold_starts[i + 1][0] if i + 1 < len(bold_starts) else len(body_lines)
            seg_text = "\n".join(body_lines[start_idx:end_idx]).strip()
            slot.li_entries[li] = _parse_ft_li_entry(slot, li, seg_text)
        return

    # Strategy 3: Markdown table rows (only if Strategies 1 and 2 found no LI entries)
    for line in body_lines:
        s = line.strip()
        if s.startswith("|") and s.endswith("|") and not re.match(r"^\|[\s:\-|]+\|$", s):
            cells = [c.strip() for c in s.strip("|").split("|")]
            lead = " ".join(cells[:2])
            li = _match_li_in_heading(lead)
            if li is not None and li not in slot.li_entries:
                slot.li_entries[li] = _parse_ft_li_entry(slot, li, s)


def _extract_li_from_flashback_text(text: str, canonical_li: str) -> str:
    """Inspect explicit `LI` tag inside flashback block so reassignments are detected!"""
    cleaned = strip_gloss_markers(text)
    m_li = re.search(
        r"(?:LI(?:\s*ID)?|角色|對象)\s*[：:=]\s*([^\n]+)", cleaned, re.IGNORECASE
    )
    if m_li:
        detected = _match_li_in_heading(m_li.group(1))
        if detected:
            return detected
    # Fallback: check if exactly one LI is named in the flashback block
    mentioned = _detect_speakers(cleaned)
    if len(mentioned) == 1:
        return mentioned[0]
    return canonical_li


# ---------------------------------------------------------------------------
# Main Parser Entrypoint
# ---------------------------------------------------------------------------


def parse_markdown_text(text: str, path: Path | None = None) -> ParsedDocument:
    """Deterministically parse a Rooftop Words master Markdown document."""
    lines, line_offsets = _build_line_offsets(text)
    total_lines = len(lines)

    # Pass 1: Scan headings (respecting fenced code blocks) & detect unbalanced fences
    in_fence = False
    fence_count = 0
    h1_title: str | None = None

    # Track semantic ranges: (start_line, end_line, meta)
    act_spans: list[tuple[int, int, str]] = []  # (act_num, start_line, title)
    chapter_spans: list[tuple[int, int, int, str, str]] = []  # (ch_num, act_num, level, raw_heading, title)
    beat_spans: list[tuple[str, int, int, int, int, str]] = []  # (beat_id, num, act_num, ch_num, start_line, title)
    ft_spans: list[tuple[str, int, int, int, int, str]] = []  # (slot_id, num, act_num, ch_num, start_line, title)

    # Track boundaries cleanly with semantic state machine
    cur_act: int | None = None
    cur_ch: int | None = None

    # Lists of mutable dicts so we can close end_line cleanly
    acts_raw: list[dict[str, object]] = []
    chapters_raw: list[dict[str, object]] = []
    beats_raw: list[dict[str, object]] = []
    fts_raw: list[dict[str, object]] = []
    endings_raw: list[dict[str, object]] = []

    special_sections_raw: dict[str, dict[str, object]] = {}
    active_special: tuple[str, int] | None = None  # (key, heading_level)
    active_ending: dict[str, object] | None = None

    def _close_item(item: dict[str, object] | None, end_line: int) -> None:
        if item is not None and item.get("end_line") is None:
            item["end_line"] = end_line

    def _close_beat_or_ft(end_line: int) -> None:
        if beats_raw:
            _close_item(beats_raw[-1], end_line)
        if fts_raw:
            _close_item(fts_raw[-1], end_line)

    def _close_special_if_needed(level: int, end_line: int) -> None:
        nonlocal active_special
        if active_special is not None and level <= active_special[1]:
            key = active_special[0]
            _close_item(special_sections_raw[key], end_line)
            active_special = None

    def _close_ending_if_needed(level: int, end_line: int) -> None:
        nonlocal active_ending
        if active_ending is not None and level <= int(active_ending["level"]):
            _close_item(active_ending, end_line)
            active_ending = None

    for idx, line in enumerate(lines):
        lineno = idx + 1
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            fence_count += 1
            continue
        if in_fence:
            continue

        m_h = _ATX_HEADING_RE.match(line)
        if not m_h:
            # Also check bold standalone Ending header inside Act 6 / Ch. 24
            if cur_act == 6 and re.match(r"^\*\*[^*\n]+\*\*\s*$", line.strip()):
                m_eid = _ENDING_ID_RE.search(line)
                if m_eid:
                    eid = m_eid.group(1)
                    if active_ending is not None:
                        _close_item(active_ending, lineno - 1)
                    active_ending = {
                        "ending_id": eid,
                        "level": 6,
                        "title": line.strip().strip("*"),
                        "start_line": lineno,
                        "end_line": None,
                    }
                    endings_raw.append(active_ending)
            continue

        level = len(m_h.group(1))
        heading_body = m_h.group(2).strip()

        if level == 1 and h1_title is None:
            h1_title = heading_body
            continue

        # 1. ACT heading
        m_act = _ACT_HEADING_RE.match(line)
        if m_act:
            _close_beat_or_ft(lineno - 1)
            _close_special_if_needed(level, lineno - 1)
            _close_ending_if_needed(level, lineno - 1)
            if chapters_raw:
                _close_item(chapters_raw[-1], lineno - 1)
            if acts_raw:
                _close_item(acts_raw[-1], lineno - 1)
            act_num = int(m_act.group(2))
            cur_act = act_num
            cur_ch = None
            acts_raw.append(
                {
                    "act_num": act_num,
                    "title": m_act.group(3).strip(),
                    "start_line": lineno,
                    "end_line": None,
                }
            )
            continue

        # 2. CHAPTER heading
        m_ch = _CHAPTER_HEADING_RE.match(line)
        if m_ch:
            _close_beat_or_ft(lineno - 1)
            _close_special_if_needed(level, lineno - 1)
            _close_ending_if_needed(level, lineno - 1)
            if chapters_raw:
                _close_item(chapters_raw[-1], lineno - 1)
            ch_num = int(m_ch.group(2))
            cur_ch = ch_num
            inferred_act = cur_act if cur_act is not None else ((ch_num - 1) // 4 + 1)
            chapters_raw.append(
                {
                    "ch_num": ch_num,
                    "act_num": inferred_act,
                    "level": level,
                    "raw_heading": line,
                    "title": m_ch.group(3).strip(),
                    "start_line": lineno,
                    "end_line": None,
                }
            )
            continue

        # 3. BEAT heading (does NOT close Chapter or Act!)
        m_beat = _BEAT_HEADING_RE.match(line) or _BEAT_FALLBACK_RE.match(line)
        if m_beat:
            _close_beat_or_ft(lineno - 1)
            _close_special_if_needed(level, lineno - 1)
            _close_ending_if_needed(level, lineno - 1)
            num = int(m_beat.group(2))
            beat_id = f"B{num:02d}"
            beats_raw.append(
                {
                    "beat_id": beat_id,
                    "num": num,
                    "act_num": cur_act or 0,
                    "ch_num": cur_ch or 0,
                    "title": m_beat.group(3).strip(),
                    "start_line": lineno,
                    "end_line": None,
                }
            )
            continue

        # 4. FREE-TIME SLOT heading (does NOT close Chapter or Act!)
        m_ft = _FT_HEADING_RE.match(line)
        if m_ft:
            _close_beat_or_ft(lineno - 1)
            _close_special_if_needed(level, lineno - 1)
            _close_ending_if_needed(level, lineno - 1)
            num = int(m_ft.group(2))
            slot_id = f"FT-{num:02d}"
            fts_raw.append(
                {
                    "slot_id": slot_id,
                    "num": num,
                    "act_num": cur_act or 0,
                    "ch_num": cur_ch or 0,
                    "title": m_ft.group(3).strip(),
                    "start_line": lineno,
                    "end_line": None,
                }
            )
            continue

        # 5. Beat subsection heading — stays inside active Beat
        if _BEAT_SUB_RE.match(line):
            continue

        # 6. Special Act 6 sections & Ending headings
        if cur_act == 6:
            m_eid = _ENDING_ID_RE.search(line)
            if m_eid and level >= 3:
                _close_beat_or_ft(lineno - 1)
                _close_special_if_needed(level, lineno - 1)
                _close_ending_if_needed(level, lineno - 1)
                eid = m_eid.group(1)
                active_ending = {
                    "ending_id": eid,
                    "level": level,
                    "title": heading_body,
                    "start_line": lineno,
                    "end_line": None,
                }
                endings_raw.append(active_ending)
                continue

            if _PREDAWN_HEADING_RE.search(heading_body) and "pre_dawn_window" not in special_sections_raw:
                _close_beat_or_ft(lineno - 1)
                _close_special_if_needed(level, lineno - 1)
                special_sections_raw["pre_dawn_window"] = {
                    "title": heading_body,
                    "start_line": lineno,
                    "end_line": None,
                }
                active_special = ("pre_dawn_window", level)
                continue

            if _STANDOFF_HEADING_RE.search(heading_body) and "standoff_section" not in special_sections_raw:
                _close_beat_or_ft(lineno - 1)
                _close_special_if_needed(level, lineno - 1)
                special_sections_raw["standoff_section"] = {
                    "title": heading_body,
                    "start_line": lineno,
                    "end_line": None,
                }
                active_special = ("standoff_section", level)
                continue

        in_act6_or_post = (cur_act == 6) or bool(acts_raw and acts_raw[-1]["act_num"] == 6)
        if in_act6_or_post:
            if _RUNNER_UP_HEADING_RE.search(heading_body) and "runner_up_section" not in special_sections_raw:
                _close_beat_or_ft(lineno - 1)
                _close_special_if_needed(level, lineno - 1)
                _close_ending_if_needed(level, lineno - 1)
                special_sections_raw["runner_up_section"] = {
                    "title": heading_body,
                    "start_line": lineno,
                    "end_line": None,
                }
                active_special = ("runner_up_section", level)
                continue

            if _NG_PLUS_HEADING_RE.search(heading_body) and "ng_plus_section" not in special_sections_raw:
                _close_beat_or_ft(lineno - 1)
                _close_special_if_needed(level, lineno - 1)
                _close_ending_if_needed(level, lineno - 1)
                special_sections_raw["ng_plus_section"] = {
                    "title": heading_body,
                    "start_line": lineno,
                    "end_line": None,
                }
                active_special = ("ng_plus_section", level)
                continue

        # 7. Generic heading — close active lower-level items when heading is H2 (or closes active Beat/FT if H2/H3)
        _close_special_if_needed(level, lineno - 1)
        _close_ending_if_needed(level, lineno - 1)
        if level <= 2 and cur_act is not None:
            _close_beat_or_ft(lineno - 1)
            if chapters_raw:
                _close_item(chapters_raw[-1], lineno - 1)
            if acts_raw:
                _close_item(acts_raw[-1], lineno - 1)
            cur_act = None
            cur_ch = None
        elif level == 3:
            _close_beat_or_ft(lineno - 1)

    # Close all open items at EOF
    _close_beat_or_ft(total_lines)
    if chapters_raw:
        _close_item(chapters_raw[-1], total_lines)
    if acts_raw:
        _close_item(acts_raw[-1], total_lines)
    if active_special is not None:
        _close_item(special_sections_raw[active_special[0]], total_lines)
    if active_ending is not None:
        _close_item(active_ending, total_lines)

    # Slice helper
    def _slice_lines(start_line: int, end_line: int) -> tuple[int, int, str]:
        s = max(1, start_line)
        e = max(s, min(total_lines, end_line))
        start_off = line_offsets[s - 1]
        end_off = line_offsets[e]
        return start_off, end_off, "\n".join(lines[s - 1 : e])

    # World Bible text (everything before the first Act heading)
    if acts_raw:
        wb_end_line = int(acts_raw[0]["start_line"]) - 1
        world_bible_text = "\n".join(lines[:wb_end_line])
    else:
        world_bible_text = text

    # Extract TOC text (from TOC heading or top of document up to next H2)
    toc_text = ""
    toc_start: int | None = None
    for idx, line in enumerate(lines):
        if re.match(r"^#{2,3}\s*(?:目錄|導覽|Table\s+of\s+Contents|TOC|索引)", line, re.IGNORECASE):
            toc_start = idx
            break
    if toc_start is not None:
        toc_end = total_lines
        for idx in range(toc_start + 1, total_lines):
            if re.match(r"^#{1,2}\s+", lines[idx]):
                toc_end = idx
                break
        toc_text = "\n".join(lines[toc_start:toc_end])
    else:
        # Fallback: first 80 lines of world_bible_text
        toc_text = "\n".join(lines[: min(80, total_lines)])

    # Build ParsedAct objects
    acts: dict[int, ParsedAct] = {}
    act_occurrences: list[tuple[int, int]] = []
    for item in acts_raw:
        act_num = int(item["act_num"])
        sl = int(item["start_line"])
        el = int(item["end_line"])
        act_occurrences.append((act_num, sl))
        so, eo, raw = _slice_lines(sl, el)
        acts[act_num] = ParsedAct(
            act_num=act_num,
            title=str(item["title"]),
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
            clean_text=strip_gloss_markers(raw),
        )

    # Build ParsedChapter objects
    chapters: dict[int, ParsedChapter] = {}
    chapter_occurrences: list[tuple[int, int]] = []
    for item in chapters_raw:
        ch_num = int(item["ch_num"])
        act_num = int(item["act_num"])
        sl = int(item["start_line"])
        el = int(item["end_line"])
        chapter_occurrences.append((ch_num, sl))
        so, eo, raw = _slice_lines(sl, el)
        header_probe = "\n".join(lines[sl - 1 : min(el, sl + 3)])
        m_yb = _YONSEI_BOOK_RE.search(header_probe)
        m_tp = _TOPIK_LEVEL_RE.search(header_probe)
        ch = ParsedChapter(
            ch_num=ch_num,
            act_num=act_num,
            heading_level=int(item["level"]),
            raw_heading=str(item["raw_heading"]),
            title=str(item["title"]),
            half_book=m_yb.group(1) if m_yb else None,
            topik_level=int(m_tp.group(1)) if m_tp else None,
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
        )
        chapters[ch_num] = ch
        if act_num in acts:
            acts[act_num].chapter_nums.append(ch_num)

    # Build ParsedBeat objects
    beats: dict[str, ParsedBeat] = {}
    beat_occurrences: list[tuple[str, int]] = []
    for item in beats_raw:
        bid = str(item["beat_id"])
        sl = int(item["start_line"])
        el = int(item["end_line"])
        beat_occurrences.append((bid, sl))
        so, eo, raw = _slice_lines(sl, el)
        beat = ParsedBeat(
            beat_id=bid,
            num=int(item["num"]),
            act_num=int(item["act_num"]),
            ch_num=int(item["ch_num"]),
            title=str(item["title"]),
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
        )
        _parse_beat_internals(beat, lines, line_offsets)
        beats[bid] = beat
        if beat.act_num in acts:
            acts[beat.act_num].beat_ids.append(bid)

    # Build ParsedFTSlot objects
    ft_slots: dict[str, ParsedFTSlot] = {}
    ft_slot_occurrences: list[tuple[str, int]] = []
    for item in fts_raw:
        sid = str(item["slot_id"])
        sl = int(item["start_line"])
        el = int(item["end_line"])
        ft_slot_occurrences.append((sid, sl))
        so, eo, raw = _slice_lines(sl, el)
        slot = ParsedFTSlot(
            slot_id=sid,
            num=int(item["num"]),
            act_num=int(item["act_num"]),
            ch_num=int(item["ch_num"]),
            title=str(item["title"]),
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
        )
        _segment_ft_slot(slot, lines)
        ft_slots[sid] = slot
        if slot.act_num in acts:
            acts[slot.act_num].slot_ids.append(sid)

    # Build Special Sections
    def _build_special(key: str) -> ParsedSection | None:
        item = special_sections_raw.get(key)
        if not item:
            return None
        sl = int(item["start_line"])
        el = int(item["end_line"])
        so, eo, raw = _slice_lines(sl, el)
        return ParsedSection(
            title=str(item["title"]),
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
        )

    pre_dawn_window = _build_special("pre_dawn_window")
    standoff_section = _build_special("standoff_section")
    runner_up_section = _build_special("runner_up_section")
    ng_plus_section = _build_special("ng_plus_section")

    # Build Endings
    endings: dict[str, ParsedEnding] = {}
    for item in endings_raw:
        eid = str(item["ending_id"])
        sl = int(item["start_line"])
        el = int(item["end_line"])
        so, eo, raw = _slice_lines(sl, el)
        if eid.startswith("single_"):
            kind = "single"
            li_ids: tuple[str, ...] = (eid.removeprefix("single_"),)
        elif eid.startswith("double_"):
            kind = "double"
            li_ids = DOUBLE_ENDING_PAIRS[eid]
        else:
            kind = "none"
            li_ids = ()
        endings[eid] = ParsedEnding(
            ending_id=eid,
            kind=kind,
            li_ids=li_ids,
            title=str(item["title"]),
            start_line=sl,
            end_line=el,
            start_offset=so,
            end_offset=eo,
            raw_text=raw,
            cues=list(dict.fromkeys(_extract_mp4_tokens(raw))),
        )

    ending_mentions: dict[str, list[int]] = {eid: [] for eid in CANONICAL_ENDINGS}
    for idx, line in enumerate(lines):
        for m in _ENDING_ID_RE.finditer(line):
            ending_mentions[m.group(1)].append(idx + 1)

    # Helper to locate enclosing Act / Chapter / Beat for any line number
    def _enclosing_act(lineno: int) -> int | None:
        for act in acts.values():
            if act.start_line <= lineno <= act.end_line:
                return act.act_num
        return None

    def _enclosing_ch(lineno: int) -> int | None:
        for ch in chapters.values():
            if ch.start_line <= lineno <= ch.end_line:
                return ch.ch_num
        return None

    def _enclosing_beat(lineno: int) -> ParsedBeat | None:
        for b in beats.values():
            if b.start_line <= lineno <= b.end_line:
                return b
        return None

    def _enclosing_ft(lineno: int) -> ParsedFTSlot | None:
        for s in ft_slots.values():
            if s.start_line <= lineno <= s.end_line:
                return s
        return None

    # Build Flashbacks (distinguishing active narrative occurrences in Acts 1-6 from World Bible tables)
    all_flashback_mentions: list[ParsedFlashback] = []
    flashbacks: dict[str, ParsedFlashback] = {}

    for idx, line in enumerate(lines):
        lineno = idx + 1
        for m in _FB_ID_RE.finditer(line):
            fb_id = m.group(1)
            kind = "muffled" if m.group(2) == "M" else "clear"
            canon_li = FB_NUM_TO_LI[m.group(3)]
            act_num = _enclosing_act(lineno)
            ch_num = _enclosing_ch(lineno)
            beat = _enclosing_beat(lineno)

            if beat is not None and beat.flashback_text and fb_id in beat.flashback_text:
                ctx_text = beat.flashback_text
            else:
                lo = max(0, idx - 2)
                hi = min(total_lines, idx + 6)
                ctx_text = "\n".join(lines[lo:hi])

            li_detected = _extract_li_from_flashback_text(ctx_text, canon_li)
            korean_lines = [ln.strip() for ln in ctx_text.splitlines() if HANGUL_RE.search(ln)]
            fb_obj = ParsedFlashback(
                fb_id=fb_id,
                kind=kind,
                li_id=li_detected,
                canonical_li_id=canon_li,
                act_num=act_num,
                ch_num=ch_num,
                beat_id=beat.beat_id if beat else None,
                line_no=lineno,
                start_offset=line_offsets[idx],
                raw_text=ctx_text,
                korean_lines=korean_lines,
            )
            all_flashback_mentions.append(fb_obj)
            # Prefer active narrative occurrence inside Acts 1-6 (especially inside a Beat's 【記憶碎片觸發】 block)
            if act_num is not None:
                prev = flashbacks.get(fb_id)
                in_fb_block = bool(beat and beat.flashback_text and fb_id in beat.flashback_text)
                if prev is None or (in_fb_block and not (prev.beat_id and beats[prev.beat_id].flashback_text and fb_id in beats[prev.beat_id].flashback_text)):
                    flashbacks[fb_id] = fb_obj

    # Collect all Video Cues & Gloss Tokens with context
    video_cues: list[VideoCue] = []
    gloss_tokens: list[GlossToken] = []

    for idx, line in enumerate(lines):
        lineno = idx + 1
        act_num = _enclosing_act(lineno)
        beat = _enclosing_beat(lineno)
        ft = _enclosing_ft(lineno)

        if act_num is None:
            owner_id = "world_bible"
            ctx_kind = "world_bible"
        elif beat is not None:
            owner_id = beat.beat_id
            line_off = line_offsets[idx]
            if beat.gm_note_text and "gm_note" in beat.section_offsets and line_off >= beat.section_offsets["gm_note"]:
                ctx_kind = "beat_gm"
            elif "choice" in beat.section_offsets and line_off >= beat.section_offsets["choice"]:
                ctx_kind = "beat_callback"
            else:
                ctx_kind = "beat_dialogue"
        elif ft is not None:
            owner_id = ft.slot_id
            ctx_kind = "ft_option"
        else:
            owner_id = f"act{act_num}"
            ctx_kind = "other"

        for tok in _extract_mp4_tokens_on_line(line):
            is_schema = (act_num is None) and bool(_SCHEMA_META_RE.search(tok))
            is_valid = bool(STRICT_MP4_RE.match(tok))
            c_kind = ctx_kind
            if ft is not None and tok.lower().startswith("cb_"):
                c_kind = "ft_callback"
            video_cues.append(
                VideoCue(
                    token=tok,
                    line_no=lineno,
                    act_num=act_num,
                    owner_id=owner_id,
                    context_kind=c_kind,
                    is_schema_pattern=is_schema,
                    is_valid_ascii=is_valid,
                )
            )

        for gm in GLOSS_TOKEN_RE.finditer(line):
            raw_g = gm.group(1).strip()
            parts = re.split(r"[|：:]", raw_g, maxsplit=1)
            term = parts[0].strip()
            gloss = parts[1].strip() if len(parts) > 1 else ""
            gloss_tokens.append(
                GlossToken(
                    raw=raw_g,
                    term=term,
                    gloss=gloss,
                    line_no=lineno,
                    act_num=act_num,
                    owner_id=owner_id,
                )
            )

    all_video_cues = [vc.token for vc in video_cues if not vc.is_schema_pattern]

    return ParsedDocument(
        path=path,
        raw_text=text,
        clean_text=strip_gloss_markers(text),
        lines=lines,
        h1_title=h1_title,
        world_bible_text=world_bible_text,
        toc_text=toc_text,
        acts=acts,
        act_occurrences=act_occurrences,
        chapters=chapters,
        chapter_occurrences=chapter_occurrences,
        beats=beats,
        beat_occurrences=beat_occurrences,
        ft_slots=ft_slots,
        ft_slot_occurrences=ft_slot_occurrences,
        flashbacks=flashbacks,
        all_flashback_mentions=all_flashback_mentions,
        endings=endings,
        ending_mentions=ending_mentions,
        pre_dawn_window=pre_dawn_window,
        standoff_section=standoff_section,
        runner_up_section=runner_up_section,
        ng_plus_section=ng_plus_section,
        video_cues=video_cues,
        all_video_cues=all_video_cues,
        gloss_tokens=gloss_tokens,
        unbalanced_fence_count=fence_count % 2,
    )


# ---------------------------------------------------------------------------
# Target Path Configuration & Stat-Keyed Cache
# ---------------------------------------------------------------------------

_TARGET_PATH: Path | None = None
_DOC_CACHE: dict[tuple[Path, int, int], ParsedDocument] = {}


def set_target_path(path: str | Path) -> None:
    """Configure the active target Markdown file path for all test modules."""
    global _TARGET_PATH
    _TARGET_PATH = Path(path).resolve()
    os.environ["ROOFTOP_QA_TARGET"] = str(_TARGET_PATH)


def get_target_path() -> Path:
    """Resolve the active target Markdown path from module state or ROOFTOP_QA_TARGET."""
    if _TARGET_PATH is not None:
        return _TARGET_PATH
    env_val = os.environ.get("ROOFTOP_QA_TARGET", "").strip()
    if not env_val:
        raise RuntimeError(
            "Target Markdown path not configured. Run via run_e2e_qa.py --target <path> "
            "or set ROOFTOP_QA_TARGET."
        )
    return Path(env_val).resolve()


def parse_markdown_file(path: str | Path) -> ParsedDocument:
    """Read UTF-8 Markdown file and return cached ParsedDocument keyed by (path, mtime_ns, size)."""
    resolved = Path(path).resolve()
    st = resolved.stat()
    key = (resolved, st.st_mtime_ns, st.st_size)
    cached = _DOC_CACHE.get(key)
    if cached is not None:
        return cached
    text = resolved.read_text(encoding="utf-8")
    doc = parse_markdown_text(text, path=resolved)
    _DOC_CACHE[key] = doc
    return doc


# Clean aliases matching Explorer 1 & Explorer 3 naming conventions
parse_manuscript = parse_markdown_file


def get_document() -> ParsedDocument:
    """Return the cached ParsedDocument for the currently configured target file."""
    return parse_markdown_file(get_target_path())


get_parsed_document = get_document
