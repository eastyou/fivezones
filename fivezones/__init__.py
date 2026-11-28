# -*- coding: utf-8 -*-
"""fivezones：初中地理，地球五带（热带 / 北温带 / 南温带 / 北寒带 / 南寒带）。

纬度约定北纬为正、南纬为负。边界约定：23.5°（回归线）归温带，
66.5°（极圈）归寒带，0°（赤道）归热带。
"""

from .core import (
    Question,
    ZONE_CN,
    ZONE_INFO,
    describe_zone,
    format_latitude,
    make_questions,
    parse_latitudes,
    resolve_zone_name,
    zone_of,
    zone_with_hemisphere,
)
from .render import render_demo, render_map, render_sheet

__version__ = "0.1.0"

__all__ = [
    "Question",
    "ZONE_CN",
    "ZONE_INFO",
    "describe_zone",
    "format_latitude",
    "make_questions",
    "parse_latitudes",
    "render_demo",
    "render_map",
    "render_sheet",
    "resolve_zone_name",
    "zone_of",
    "zone_with_hemisphere",
    "__version__",
]
