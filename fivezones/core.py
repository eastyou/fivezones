# -*- coding: utf-8 -*-
"""fivezones 核心模块：地球五带的判定、描述、对比与练习题目生成。

五带按纬度划分，约定北纬为正、南纬为负（纬度范围 -90..90）：

- 热带：|纬度| < 23.5（南北回归线之间，赤道 0° 属于热带）
- 北温带：23.5 ≤ 纬度 < 66.5
- 南温带：-66.5 < 纬度 ≤ -23.5
- 北寒带：纬度 ≥ 66.5（北极圈以北）
- 南寒带：纬度 ≤ -66.5（南极圈以南）

边界约定：23.5°（回归线）归温带，66.5°（极圈）归寒带，0°（赤道）归热带。
"""

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

__all__ = [
    "Question",
    "ZONE_CN",
    "ZONE_INFO",
    "describe_zone",
    "format_latitude",
    "make_questions",
    "parse_latitudes",
    "resolve_zone_name",
    "zone_of",
    "zone_with_hemisphere",
]

# 五带的纬度分界线（度）
TROPIC_LAT = 23.5
CIRCLE_LAT = 66.5

# 五带英文标识 -> 中文名
ZONE_CN = {
    "tropical": "热带",
    "north_temperate": "北温带",
    "south_temperate": "南温带",
    "north_frigid": "北寒带",
    "south_frigid": "南寒带",
}

# 五带英文标识 -> （纬度范围文本，教学说明）
ZONE_INFO = {
    "tropical": (
        "|纬度| < 23.5°",
        "位于南北回归线（23.5°）之间，太阳终年有直射现象，全年炎热，赤道 0° 属于热带。",
    ),
    "north_temperate": (
        "23.5° ≤ 纬度 < 66.5°",
        "位于北回归线与北极圈之间，四季分明，无太阳直射，也无极昼极夜现象。",
    ),
    "south_temperate": (
        "-66.5° < 纬度 ≤ -23.5°",
        "位于南回归线与南极圈之间，四季分明，无太阳直射，也无极昼极夜现象。",
    ),
    "north_frigid": (
        "纬度 ≥ 66.5°",
        "位于北极圈以北，有极昼与极夜现象，终年严寒，属于寒带。",
    ),
    "south_frigid": (
        "纬度 ≤ -66.5°",
        "位于南极圈以南，有极昼与极夜现象，终年严寒，属于寒带。",
    ),
}

# describe_zone / --name 可接受的名称：中文名 + 英文标识 + 英文标识小写
NAME_ALIASES = {
    "热带": "tropical",
    "北温带": "north_temperate",
    "南温带": "south_temperate",
    "北寒带": "north_frigid",
    "南寒带": "south_frigid",
    "tropical": "tropical",
    "north_temperate": "north_temperate",
    "south_temperate": "south_temperate",
    "north_frigid": "north_frigid",
    "south_frigid": "south_frigid",
}

# 纬度标签：供 --hemisphere 校验的南北标识
HEMISPHERE_LABELS = {"n": "北纬", "s": "南纬"}


@dataclass
class Question:
    """一道五带练习题目。kind 取值：calc / boundary / compare / pole。"""

    kind: str
    text: str
    answer: str


def _to_float(text: object, name: str) -> float:
    """把输入转成有限浮点数；bool、NaN、无穷大与无法转换的输入均拒绝。"""
    if isinstance(text, bool):
        raise ValueError("%s 必须是数值，不能是布尔值" % name)
    try:
        value = float(text)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise ValueError("%s 必须是数值，收到：%r" % (name, text))
    if not math.isfinite(value):
        raise ValueError("%s 不能是 NaN 或无穷大" % name)
    return value


def _validate_latitude(value: object) -> float:
    """校验纬度：有限数值且在 -90..90 之间（北纬正、南纬负），返回 float。"""
    if isinstance(value, bool):
        raise ValueError("纬度必须是数值，不能是布尔值")
    if isinstance(value, (int, float)):
        lat = float(value)
    elif isinstance(value, str):
        lat = _to_float(value, "纬度")
    else:
        raise ValueError("纬度必须是数值，收到：%r" % (value,))
    if not math.isfinite(lat):
        raise ValueError("纬度不能是 NaN 或无穷大")
    if lat < -90.0 or lat > 90.0:
        raise ValueError("纬度必须在 -90 到 90 之间，收到：%s" % lat)
    return lat


def _validate_hemisphere(value: object) -> str:
    """校验半球参数：n / s（大小写不敏感），返回小写 n 或 s。"""
    if not isinstance(value, str):
        raise ValueError("半球参数必须是字符串 n 或 s，收到：%r" % (value,))
    text = value.strip().lower()
    if text not in ("n", "s"):
        raise ValueError("半球参数必须是 n（北）或 s（南），收到：%r" % (value,))
    return text


def zone_of(latitude: float) -> str:
    """按纬度判定五带，返回英文标识（tropical / north_temperate / ...）。

    北纬为正、南纬为负；边界约定：23.5°（回归线）归温带、
    66.5°（极圈）归寒带、0°（赤道）归热带。
    """
    lat = _validate_latitude(latitude)
    if lat <= -CIRCLE_LAT:
        return "south_frigid"
    if lat <= -TROPIC_LAT:
        return "south_temperate"
    if lat < TROPIC_LAT:
        return "tropical"
    if lat < CIRCLE_LAT:
        return "north_temperate"
    return "north_frigid"


def zone_with_hemisphere(latitude: float, hemisphere: Optional[str]) -> Tuple[str, str]:
    """按纬度与可选半球参数判定五带，返回（英文标识，纬度标签）。

    半球参数 n / s 大小写不敏感；当纬度为 0（赤道）时半球参数可省略、
    也可任意给定（不冲突）；当纬度不为 0 时，半球参数必须与纬度符号
    一致，否则抛出中文 ValueError。
    """
    lat = _validate_latitude(latitude)
    hemi = None
    if hemisphere is not None and str(hemisphere).strip() != "":
        hemi = _validate_hemisphere(hemisphere)
    label = format_latitude(lat)
    if hemi is None:
        return zone_of(lat), label
    if abs(lat) < 1e-9:
        # 赤道：纬度符号无意义，半球参数仅用于显示，不冲突
        return zone_of(lat), "0°（%s）" % HEMISPHERE_LABELS[hemi]
    if hemi == "n" and lat < 0.0:
        raise ValueError(
            "半球参数 N 与纬度符号冲突：%s 表示南纬，不能搭配北半球参数" % label
        )
    if hemi == "s" and lat > 0.0:
        raise ValueError(
            "半球参数 S 与纬度符号冲突：%s 表示北纬，不能搭配南半球参数" % label
        )
    return zone_of(lat), label


def format_latitude(latitude: float) -> str:
    """把纬度格式化为带南北标识的标签，如 39.9°N、39.9°S、0°。"""
    lat = _validate_latitude(latitude)
    if abs(lat) < 1e-9:
        return "0°"
    if lat > 0.0:
        return "%.1f°N" % lat
    return "%.1f°S" % abs(lat)


def resolve_zone_name(name: object) -> str:
    """把名称解析为五带英文标识；未知名称抛出中文 ValueError 并列出可选值。

    可接受：中文名（热带 / 北温带 / 南温带 / 北寒带 / 南寒带）与英文标识。
    """
    if not isinstance(name, str) or not name.strip():
        raise ValueError("五带名称不能为空")
    key = name.strip()
    lowered = key.lower()
    if key in NAME_ALIASES:
        return NAME_ALIASES[key]
    if lowered in NAME_ALIASES:
        return NAME_ALIASES[lowered]
    raise ValueError(
        "未知的五带名称：%r，可选值：热带 / 北温带 / 南温带 / 北寒带 / 南寒带" % key
    )


def describe_zone(name: object) -> str:
    """返回五带的教学描述；未知名称抛出中文 ValueError 并列出可选值。"""
    zone_id = resolve_zone_name(name)
    cn = ZONE_CN[zone_id]
    lat_range, note = ZONE_INFO[zone_id]
    return "%s：纬度范围 %s。%s" % (cn, lat_range, note)


def parse_latitudes(text: object) -> List[float]:
    """解析逗号分隔的纬度列表，要求 2..20 个值，逐个校验后返回 float 列表。"""
    if not isinstance(text, str):
        raise ValueError("纬度列表必须是字符串，收到：%r" % (text,))
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) < 2:
        raise ValueError("纬度列表至少需要 2 个值，收到：%d 个" % len(parts))
    if len(parts) > 20:
        raise ValueError("纬度数量不能超过 20 个，收到：%d 个" % len(parts))
    return [_validate_latitude(p) for p in parts]


def _validate_count(value: object) -> int:
    """校验题目数量：1..50 的整数。"""
    if isinstance(value, bool):
        raise ValueError("数量必须是整数，不能是布尔值")
    if isinstance(value, int):
        count = value
    elif isinstance(value, str):
        if not value.strip().isdigit():
            raise ValueError("数量必须是整数，收到：%r" % (value,))
        count = int(value.strip())
    else:
        raise ValueError("数量必须是整数，收到：%r" % (value,))
    if count < 1 or count > 50:
        raise ValueError("数量必须在 1 到 50 之间，收到：%d" % count)
    return count


def _validate_seed(value: object) -> int:
    """校验随机种子：0..2**31-1 的整数。"""
    if isinstance(value, bool):
        raise ValueError("种子必须是整数，不能是布尔值")
    if isinstance(value, int):
        seed = value
    elif isinstance(value, str):
        if not value.strip().isdigit():
            raise ValueError("种子必须是整数，收到：%r" % (value,))
        seed = int(value.strip())
    else:
        raise ValueError("种子必须是整数，收到：%r" % (value,))
    if seed < 0 or seed > 2 ** 31 - 1:
        raise ValueError("种子必须在 0 到 2**31-1 之间，收到：%d" % seed)
    return seed


def zone_question_cn(latitude: float) -> str:
    """返回「纬度 X → 五带中文名」的完整表述，用于题目答案与 CLI 输出。"""
    lat = _validate_latitude(latitude)
    zone_id = zone_of(lat)
    cn = ZONE_CN[zone_id]
    lat_range = ZONE_INFO[zone_id][0]
    return "纬度 %s 属于 %s（范围 %s）" % (format_latitude(lat), cn, lat_range)


def _random_latitude(rng: random.Random) -> float:
    """生成 -89.9..89.9 的随机纬度（保留 1 位小数，避开 0）。"""
    lat = 0.0
    while abs(lat) < 1.0:
        lat = round(rng.uniform(-89.9, 89.9), 1)
    return lat


def _make_calc_question(rng: random.Random) -> Question:
    """给纬度求五带。"""
    lat = _random_latitude(rng)
    text = "某地纬度 %s，该地位于地球五带中的哪个温度带？" % format_latitude(lat)
    return Question("calc", text, zone_question_cn(lat))


def _make_boundary_question(rng: random.Random) -> Question:
    """判断边界纬度的归属。"""
    lat = rng.choice([0.0, 23.5, -23.5, 66.5, -66.5, 23.49, 23.51])
    text = "判断：纬度 %s 位于哪个温度带？" % format_latitude(lat)
    return Question("boundary", text, zone_question_cn(lat))


def _make_compare_question(rng: random.Random) -> Question:
    """比较两个纬度，判断哪一个更靠近极点。"""
    a = _random_latitude(rng)
    b = _random_latitude(rng)
    while abs(abs(b) - abs(a)) < 5.0:
        b = _random_latitude(rng)
    closer = a if abs(a) > abs(b) else b
    text = "比较：纬度 %s 与纬度 %s，哪一个更靠近极点（纬度绝对值更大）？" % (
        format_latitude(a),
        format_latitude(b),
    )
    answer = "纬度 %s 更靠近极点" % format_latitude(closer)
    return Question("compare", text, answer)


def _make_pole_question(rng: random.Random) -> Question:
    """判断哪个纬度可能出现极昼或极夜。"""
    lat = round(rng.uniform(70.0, 89.9), 1) * rng.choice([1.0, -1.0])
    text = "判断：纬度 %s 属于寒带吗？该地是否可能出现极昼或极夜？" % format_latitude(lat)
    zone_id = zone_of(lat)
    if zone_id in ("north_frigid", "south_frigid"):
        answer = "属于寒带，纬度高，可能出现极昼与极夜现象"
    else:
        answer = "不属于寒带，纬度不够高，不会出现极昼与极夜现象"
    return Question("pole", text, answer)


def make_questions(count: int, seed: int) -> List[Question]:
    """按 seed 生成 count 道混合练习题目，同 seed 结果一致。

    题型混合：给纬度求五带 / 判断边界纬度归属 / 比较纬度靠近极点 /
    判断寒带与极昼极夜。
    """
    n = _validate_count(count)
    s = _validate_seed(seed)
    rng = random.Random(s)
    kinds = ("calc", "boundary", "compare", "pole")
    questions = []
    for i in range(n):
        kind = kinds[i % len(kinds)]
        if kind == "calc":
            questions.append(_make_calc_question(rng))
        elif kind == "boundary":
            questions.append(_make_boundary_question(rng))
        elif kind == "compare":
            questions.append(_make_compare_question(rng))
        else:
            questions.append(_make_pole_question(rng))
    return questions
