# -*- coding: utf-8 -*-
"""fivezones 命令行入口：zone / describe / compare / map / sheet / demo。

成功返回 0；输入非法或写文件失败返回 2；argparse 参数错误退出码 2。
"""

import argparse
import sys
from typing import Optional, Sequence

from . import core
from .core import (
    ZONE_CN,
    describe_zone,
    format_latitude,
    make_questions,
    parse_latitudes,
    resolve_zone_name,
    zone_of,
    zone_with_hemisphere,
)
from .render import render_demo, render_map, render_sheet

__all__ = ["main"]


def _ensure_utf8_console() -> None:
    """尽量把 stdout/stderr 设为 UTF-8，失败时静默忽略。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (ValueError, OSError, AttributeError):
            pass


def _build_parser() -> argparse.ArgumentParser:
    """构造命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="fivezones",
        description="初中地理：地球五带（热带 / 北温带 / 南温带 / 北寒带 / 南寒带），纬度北纬为正、南纬为负",
    )
    sub = parser.add_subparsers(dest="command", metavar="命令")

    zone = sub.add_parser("zone", help="按纬度判定所属五带")
    zone.add_argument("--latitude", required=True, help="纬度，-90 到 90（北纬为正、南纬为负）")
    zone.add_argument("--hemisphere", default="", help="可选半球参数 n/s（大小写不敏感），纬度 0 时可省略，与纬度符号冲突时报错")

    describe = sub.add_parser("describe", help="查看某个五带的教学描述")
    describe.add_argument("--name", required=True, help="五带名称：热带 / 北温带 / 南温带 / 北寒带 / 南寒带")

    compare = sub.add_parser("compare", help="多个纬度逐行对比所属五带")
    compare.add_argument("--latitudes", required=True, help="逗号分隔的纬度列表，2 到 20 个值，如 0,23.5,66.5")

    mapcmd = sub.add_parser("map", help="生成地球五带示意图 HTML（SVG 侧视剖面）")
    mapcmd.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")

    sheet = sub.add_parser("sheet", help="生成 A4 练习纸 HTML")
    sheet.add_argument("--count", default="8", help="题目数量，1 到 50")
    sheet.add_argument("--seed", default="1", help="随机种子，0 到 2**31-1")
    sheet.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    sheet.add_argument("--answers", action="store_true", help="附带答案页")

    demo = sub.add_parser("demo", help="生成五带定义卡片、示意图与纬度示例的演示页")
    demo.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")

    return parser


def _write_html(path: str, content: str) -> None:
    """以 UTF-8 写入 HTML 文件，OSError 转成中文 ValueError。"""
    if not path or not path.strip():
        raise ValueError("输出文件路径不能为空")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as exc:
        raise ValueError("无法写入文件 %s：%s" % (path, exc))


def _run_zone(args: argparse.Namespace) -> int:
    """zone：按纬度判定五带。"""
    lat = core._validate_latitude(args.latitude)
    hemi = args.hemisphere if isinstance(args.hemisphere, str) and args.hemisphere.strip() else None
    zone_id, label = zone_with_hemisphere(lat, hemi)
    print("纬度：%s，所属五带：%s" % (label, ZONE_CN[zone_id]))
    print(describe_zone(zone_id))
    return 0


def _run_describe(args: argparse.Namespace) -> int:
    """describe：查看某个五带的教学描述。"""
    zone_id = resolve_zone_name(args.name)
    print(describe_zone(zone_id))
    return 0


def _run_compare(args: argparse.Namespace) -> int:
    """compare：多个纬度逐行对比所属五带。"""
    lats = parse_latitudes(args.latitudes)
    print("%s\t%s\t%s" % ("纬度", "所属五带", "纬度范围"))
    for lat in lats:
        zone_id = zone_of(lat)
        print("%s\t%s\t%s" % (format_latitude(lat), ZONE_CN[zone_id], core.ZONE_INFO[zone_id][0]))
    return 0


def _run_map(args: argparse.Namespace) -> int:
    """map：生成五带示意图 HTML。"""
    content = render_map()
    _write_html(args.output, content)
    print("已生成：%s" % args.output)
    return 0


def _run_sheet(args: argparse.Namespace) -> int:
    """sheet：A4 练习纸。"""
    count = core._validate_count(args.count)
    seed = core._validate_seed(args.seed)
    questions = make_questions(count, seed)
    content = render_sheet(questions, args.answers)
    _write_html(args.output, content)
    note = "，含答案页" if args.answers else ""
    print("已生成：%s（题目 %d 道%s）" % (args.output, count, note))
    return 0


def _run_demo(args: argparse.Namespace) -> int:
    """demo：教学演示页。"""
    content = render_demo()
    _write_html(args.output, content)
    print("已生成：%s" % args.output)
    return 0


def _run(args: argparse.Namespace) -> int:
    """根据子命令分发执行。"""
    command = args.command
    if command == "zone":
        return _run_zone(args)
    if command == "describe":
        return _run_describe(args)
    if command == "compare":
        return _run_compare(args)
    if command == "map":
        return _run_map(args)
    if command == "sheet":
        return _run_sheet(args)
    if command == "demo":
        return _run_demo(args)
    raise ValueError("请指定子命令：zone / describe / compare / map / sheet / demo")


def main(argv: Optional[Sequence[str]] = None) -> int:
    """fivezones 命令行入口。成功返回 0；输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
