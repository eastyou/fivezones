# -*- coding: utf-8 -*-
"""fivezones 渲染模块：五带示意图（SVG 侧视剖面）、A4 练习纸与教学演示页。

HTML/SVG 一律字符串拼接，所有动态文本用 html.escape 转义，不使用 xml.etree。
"""

import html
from typing import Sequence

from .core import (
    CIRCLE_LAT,
    Question,
    TROPIC_LAT,
    ZONE_CN,
    ZONE_INFO,
    describe_zone,
    format_latitude,
    zone_of,
)

__all__ = ["render_demo", "render_map", "render_sheet"]

# 五带配色（自上而下：北寒带、北温带、热带、南温带、南寒带）
_BAND_COLORS = {
    "north_frigid": "#bfe3f5",
    "north_temperate": "#cdeec9",
    "tropical": "#ffe9b0",
    "south_temperate": "#cdeec9",
    "south_frigid": "#bfe3f5",
}


def _page(title: str, body: str) -> str:
    """包装完整 HTML 页面。"""
    style = (
        "body{font-family:'PingFang SC','Microsoft YaHei',sans-serif;"
        "margin:24px;color:#222;background:#fff}"
        "h1{font-size:24px}h2{font-size:19px;margin-top:28px}"
        "table{border-collapse:collapse}th,td{border:1px solid #bbb;padding:4px 10px;text-align:center}"
        ".sheet{width:210mm;min-height:297mm;margin:0 auto;padding:18mm 16mm;box-sizing:border-box}"
        ".q{margin:16px 0;padding:12px;border:1px solid #ccc;border-radius:6px}"
        ".q .text{font-size:15px;line-height:1.7}.q .answer{margin-top:6px;color:#155}"
        ".blank{margin-top:34px;border-bottom:1px dashed #999}"
        ".answer-page{border-top:2px solid #444;margin-top:30px;padding-top:18px}"
        ".card{display:inline-block;width:250px;margin:10px;padding:14px;border:1px solid #ddd;"
        "border-radius:8px;vertical-align:top}"
        ".card h3{margin:0 0 8px;font-size:16px}"
        ".page-break{page-break-before:always}"
    )
    return (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n<title>%s</title>\n<style>%s</style>\n"
        "</head>\n<body>\n%s\n</body>\n</html>\n" % (html.escape(title), style, body)
    )


def _band_between(y_top: float, y_bottom: float) -> float:
    """返回一个色带的纵向中点，用于在其上书写五带名称。"""
    return (y_top + y_bottom) / 2.0


def render_map() -> str:
    """生成地球五带示意图页面（SVG 侧视剖面）。

    以圆表示地球侧视剖面：从上到下画北寒带、北温带、热带、南温带、
    南寒带五个色带；画出北极圈、北回归线、赤道、南回归线、南极圈
    五条分界线，并标注纬度与五带名称。
    """
    cx, cy, r = 240.0, 330.0, 230.0  # 地球圆心的坐标与半径
    width, height = 640, 700

    def lat_to_y(lat: float) -> float:
        """纬度（北纬正南纬负）映射到 y 坐标，北极在上。"""
        return cy - r * lat / 90.0

    y_lines = [
        (CIRCLE_LAT, "北极圈", "66.5°N"),
        (TROPIC_LAT, "北回归线", "23.5°N"),
        (0.0, "赤道", "0°"),
        (-TROPIC_LAT, "南回归线", "23.5°S"),
        (-CIRCLE_LAT, "南极圈", "66.5°S"),
    ]
    # 五个色带（自上而下），每条带用 y 坐标范围表示
    bands = [
        ("north_frigid", 90.0, CIRCLE_LAT),
        ("north_temperate", CIRCLE_LAT, TROPIC_LAT),
        ("tropical", TROPIC_LAT, -TROPIC_LAT),
        ("south_temperate", -TROPIC_LAT, -CIRCLE_LAT),
        ("south_frigid", -CIRCLE_LAT, -90.0),
    ]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d">' % (width, height, width, height),
        # 用裁剪路径把色带限制在地球圆内
        '<defs><clipPath id="earth-clip"><circle cx="%d" cy="%d" r="%d"/>'
        "</clipPath></defs>" % (int(cx), int(cy), int(r)),
    ]
    # 五个色带
    for zone_id, lat_top, lat_bottom in bands:
        y_top = lat_to_y(lat_top)
        y_bottom = lat_to_y(lat_bottom)
        color = _BAND_COLORS[zone_id]
        svg.append(
            '<rect x="%d" y="%.1f" width="%d" height="%.1f" fill="%s" '
            'clip-path="url(#earth-clip)"/>'
            % (int(cx - r), y_top, int(2 * r), y_bottom - y_top, color)
        )
    # 地球轮廓
    svg.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#555" stroke-width="2"/>' % (int(cx), int(cy), int(r)))
    # 五条分界线与纬度标注
    for lat, name, label in y_lines:
        y = lat_to_y(lat)
        svg.append(
            '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#333" '
            'stroke-width="1.5" stroke-dasharray="6,4"/>'
            % (int(cx - r), y, int(cx + r), y)
        )
        svg.append(
            '<text x="%d" y="%.1f" font-size="13" fill="#333" text-anchor="end">%s</text>'
            % (int(cx - r) - 12, y + 5, html.escape(name))
        )
        svg.append(
            '<text x="%d" y="%.1f" font-size="13" fill="#333" text-anchor="start">%s</text>'
            % (int(cx + r) + 12, y + 5, html.escape(label))
        )
    # 五个色带内标注五带中文名
    for zone_id, lat_top, lat_bottom in bands:
        mid_y = _band_between(lat_to_y(lat_top), lat_to_y(lat_bottom))
        svg.append(
            '<text x="%d" y="%.1f" font-size="15" fill="#222" text-anchor="middle" '
            'font-weight="bold">%s</text>'
            % (int(cx), mid_y, html.escape(ZONE_CN[zone_id]))
        )
    # 北极与南极标注
    svg.append(
        '<text x="%d" y="%.1f" font-size="14" fill="#222" text-anchor="middle">北极</text>'
        % (int(cx), lat_to_y(90.0) - 18)
    )
    svg.append(
        '<text x="%d" y="%.1f" font-size="14" fill="#222" text-anchor="middle">南极</text>'
        % (int(cx), lat_to_y(-90.0) + 24)
    )
    svg.append("</svg>")

    legend = [
        '<span style="color:#333">■ 北寒带/南寒带（%s）　</span>' % _BAND_COLORS["north_frigid"],
        '<span style="color:#333">■ 北温带/南温带（%s）　</span>' % _BAND_COLORS["north_temperate"],
        '<span style="color:#333">■ 热带（%s）</span>' % _BAND_COLORS["tropical"],
    ]
    body = [
        "<h1>地球五带示意图（侧视剖面）</h1>",
        "".join(svg),
        "<p>%s</p>" % "　".join(legend),
        "<p>纬度约定：北纬为正、南纬为负。边界约定：23.5°（回归线）归温带，"
        "66.5°（极圈）归寒带，0°（赤道）归热带。</p>",
    ]
    return _page("地球五带示意图", "".join(body))


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML；answers 为 True 时附带答案页。"""
    qlist = list(questions)
    if not qlist:
        raise ValueError("题目列表不能为空")
    body = [
        '<div class="sheet">',
        "<h1>地球五带练习纸</h1>",
        "<p>姓名：__________　班级：__________　日期：__________</p>",
    ]
    for i, q in enumerate(qlist, start=1):
        body.append(
            '<div class="q"><div class="text">%d. %s</div><div class="blank"></div></div>'
            % (i, html.escape(q.text))
        )
    body.append("</div>")
    if answers:
        body.append('<div class="page-break"></div><div class="sheet answer-page"><h2>参考答案</h2>')
        for i, q in enumerate(qlist, start=1):
            body.append(
                '<div class="q"><div class="text">%d. %s</div><div class="answer">答：%s</div></div>'
                % (i, html.escape(q.text), html.escape(q.answer))
            )
        body.append("</div>")
    return _page("地球五带练习纸", "".join(body))


def render_demo() -> str:
    """生成教学演示页：五带定义卡片、五带示意图（SVG）与纬度示例表。"""
    cards = [
        (
            "热带",
            "纬度范围：%s" % ZONE_INFO["tropical"][0],
            "位于南北回归线之间，太阳终年有直射现象，全年炎热。",
        ),
        (
            "北温带",
            "纬度范围：%s" % ZONE_INFO["north_temperate"][0],
            "四季分明，无太阳直射，也无极昼极夜现象。",
        ),
        (
            "南温带",
            "纬度范围：%s" % ZONE_INFO["south_temperate"][0],
            "四季分明，无太阳直射，也无极昼极夜现象。",
        ),
        (
            "北寒带",
            "纬度范围：%s" % ZONE_INFO["north_frigid"][0],
            "有极昼与极夜现象，终年严寒。",
        ),
        (
            "南寒带",
            "纬度范围：%s" % ZONE_INFO["south_frigid"][0],
            "有极昼与极夜现象，终年严寒。",
        ),
    ]
    body = ["<h1>地球五带演示</h1>", "<h2>五带定义卡片</h2>"]
    for title, formula, note in cards:
        body.append(
            '<div class="card"><h3>%s</h3><p>%s</p><p>%s</p></div>'
            % (html.escape(title), html.escape(formula), html.escape(note))
        )

    body.append("<h2>五带示意图</h2>")
    body.append(render_map_svg_only())

    body.append("<h2>纬度示例表</h2>")
    body.append(
        "<table><tr><th>纬度</th><th>所属五带</th><th>纬度范围</th><th>说明</th></tr>"
    )
    for lat in (90.0, 66.5, 66.49, 23.5, 23.49, 0.0, -23.49, -23.5, -66.49, -66.5, -90.0):
        zone_id = zone_of(lat)
        body.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (
                html.escape(format_latitude(lat)),
                html.escape(ZONE_CN[zone_id]),
                html.escape(ZONE_INFO[zone_id][0]),
                html.escape(ZONE_INFO[zone_id][1]),
            )
        )
    body.append("</table>")
    body.append(
        "<p>规则说明：纬度按北纬为正、南纬为负。边界约定：23.5°（回归线）归温带，"
        "66.5°（极圈）归寒带，0°（赤道）归热带。</p>"
    )
    body.append("<h2>各带描述</h2>")
    for zone_id in ("tropical", "north_temperate", "south_temperate", "north_frigid", "south_frigid"):
        body.append("<p>%s</p>" % html.escape(describe_zone(zone_id)))
    return _page("地球五带演示", "".join(body))


def render_map_svg_only() -> str:
    """返回五带示意图的 SVG 部分（供 demo 页内嵌使用）。"""
    cx, cy, r = 240.0, 330.0, 230.0
    width, height = 640, 700

    def lat_to_y(lat: float) -> float:
        return cy - r * lat / 90.0

    y_lines = [
        (CIRCLE_LAT, "北极圈", "66.5°N"),
        (TROPIC_LAT, "北回归线", "23.5°N"),
        (0.0, "赤道", "0°"),
        (-TROPIC_LAT, "南回归线", "23.5°S"),
        (-CIRCLE_LAT, "南极圈", "66.5°S"),
    ]
    bands = [
        ("north_frigid", 90.0, CIRCLE_LAT),
        ("north_temperate", CIRCLE_LAT, TROPIC_LAT),
        ("tropical", TROPIC_LAT, -TROPIC_LAT),
        ("south_temperate", -TROPIC_LAT, -CIRCLE_LAT),
        ("south_frigid", -CIRCLE_LAT, -90.0),
    ]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d">' % (width, height, width, height),
        '<defs><clipPath id="earth-clip2"><circle cx="%d" cy="%d" r="%d"/>'
        "</clipPath></defs>" % (int(cx), int(cy), int(r)),
    ]
    for zone_id, lat_top, lat_bottom in bands:
        y_top = lat_to_y(lat_top)
        y_bottom = lat_to_y(lat_bottom)
        svg.append(
            '<rect x="%d" y="%.1f" width="%d" height="%.1f" fill="%s" '
            'clip-path="url(#earth-clip2)"/>'
            % (int(cx - r), y_top, int(2 * r), y_bottom - y_top, _BAND_COLORS[zone_id])
        )
    svg.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#555" stroke-width="2"/>' % (int(cx), int(cy), int(r)))
    for lat, name, label in y_lines:
        y = lat_to_y(lat)
        svg.append(
            '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#333" '
            'stroke-width="1.5" stroke-dasharray="6,4"/>'
            % (int(cx - r), y, int(cx + r), y)
        )
        svg.append(
            '<text x="%d" y="%.1f" font-size="13" fill="#333" text-anchor="end">%s</text>'
            % (int(cx - r) - 12, y + 5, html.escape(name))
        )
        svg.append(
            '<text x="%d" y="%.1f" font-size="13" fill="#333" text-anchor="start">%s</text>'
            % (int(cx + r) + 12, y + 5, html.escape(label))
        )
    for zone_id, lat_top, lat_bottom in bands:
        mid_y = _band_between(lat_to_y(lat_top), lat_to_y(lat_bottom))
        svg.append(
            '<text x="%d" y="%.1f" font-size="15" fill="#222" text-anchor="middle" '
            'font-weight="bold">%s</text>'
            % (int(cx), mid_y, html.escape(ZONE_CN[zone_id]))
        )
    svg.append(
        '<text x="%d" y="%.1f" font-size="14" fill="#222" text-anchor="middle">北极</text>'
        % (int(cx), lat_to_y(90.0) - 18)
    )
    svg.append(
        '<text x="%d" y="%.1f" font-size="14" fill="#222" text-anchor="middle">南极</text>'
        % (int(cx), lat_to_y(-90.0) + 24)
    )
    svg.append("</svg>")
    return "".join(svg)
