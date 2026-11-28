# -*- coding: utf-8 -*-
"""fivezones 单元测试：仅用 unittest 标准库。"""

import contextlib
import html.parser
import io
import os
import tempfile
import unittest

import fivezones
from fivezones import cli
from fivezones import core
from fivezones import render


def _run_main(argv):
    """调用 cli.main 并捕获 stdout / stderr，返回（退出码，stdout，stderr）。"""
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def _assert_parses(html_text):
    """断言 HTML 文本能被 html.parser 解析而不抛异常。"""
    parser = html.parser.HTMLParser()
    parser.feed(html_text)
    parser.close()


class TestZoneOf(unittest.TestCase):
    """纬度到五带的判定。"""

    def test_zero_is_tropical(self):
        self.assertEqual(core.zone_of(0.0), "tropical")

    def test_positive_small_is_tropical(self):
        self.assertEqual(core.zone_of(10.0), "tropical")

    def test_negative_small_is_tropical(self):
        self.assertEqual(core.zone_of(-10.0), "tropical")

    def test_just_below_tropic_north_is_tropical(self):
        self.assertEqual(core.zone_of(23.4999), "tropical")

    def test_just_above_negative_tropic_is_tropical(self):
        self.assertEqual(core.zone_of(-23.4999), "tropical")

    def test_tropic_is_north_temperate(self):
        self.assertEqual(core.zone_of(23.5), "north_temperate")

    def test_negative_tropic_is_south_temperate(self):
        self.assertEqual(core.zone_of(-23.5), "south_temperate")

    def test_mid_north_is_north_temperate(self):
        self.assertEqual(core.zone_of(39.9), "north_temperate")

    def test_mid_south_is_south_temperate(self):
        self.assertEqual(core.zone_of(-39.9), "south_temperate")

    def test_just_below_circle_north_is_temperate(self):
        self.assertEqual(core.zone_of(66.4999), "north_temperate")

    def test_just_above_negative_circle_is_temperate(self):
        self.assertEqual(core.zone_of(-66.4999), "south_temperate")

    def test_circle_is_north_frigid(self):
        self.assertEqual(core.zone_of(66.5), "north_frigid")

    def test_negative_circle_is_south_frigid(self):
        self.assertEqual(core.zone_of(-66.5), "south_frigid")

    def test_north_pole_is_north_frigid(self):
        self.assertEqual(core.zone_of(90.0), "north_frigid")

    def test_south_pole_is_south_frigid(self):
        self.assertEqual(core.zone_of(-90.0), "south_frigid")


class TestValidateLatitude(unittest.TestCase):
    """纬度输入校验。"""

    def test_float_accepted(self):
        self.assertEqual(core._validate_latitude(39.9), 39.9)

    def test_int_accepted(self):
        self.assertEqual(core._validate_latitude(30), 30.0)

    def test_numeric_string_accepted(self):
        self.assertEqual(core._validate_latitude(" 23.5 "), 23.5)

    def test_bool_rejected(self):
        with self.assertRaises(ValueError):
            core._validate_latitude(True)

    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            core._validate_latitude(float("nan"))

    def test_infinity_rejected(self):
        with self.assertRaises(ValueError):
            core._validate_latitude(float("inf"))

    def test_out_of_range_positive_rejected(self):
        with self.assertRaises(ValueError):
            core._validate_latitude(90.1)

    def test_out_of_range_negative_rejected(self):
        with self.assertRaises(ValueError):
            core._validate_latitude(-91.0)


class TestHemisphere(unittest.TestCase):
    """zone_with_hemisphere：半球参数与纬度符号。"""

    def test_north_with_n_ok(self):
        zone_id, label = core.zone_with_hemisphere(39.9, "N")
        self.assertEqual(zone_id, "north_temperate")
        self.assertEqual(label, "39.9°N")

    def test_south_with_s_ok(self):
        zone_id, label = core.zone_with_hemisphere(-39.9, "s")
        self.assertEqual(zone_id, "south_temperate")
        self.assertEqual(label, "39.9°S")

    def test_hemisphere_case_insensitive(self):
        for hemi in ("n", "N", "s", "S"):
            self.assertIn(core.zone_with_hemisphere(0.0, hemi)[0], ("tropical",))

    def test_n_with_south_raises(self):
        with self.assertRaises(ValueError):
            core.zone_with_hemisphere(-39.9, "n")

    def test_s_with_north_raises(self):
        with self.assertRaises(ValueError):
            core.zone_with_hemisphere(39.9, "s")

    def test_conflict_message_contains_sign(self):
        try:
            core.zone_with_hemisphere(-39.9, "n")
            self.fail("应当抛出 ValueError")
        except ValueError as exc:
            self.assertIn("冲突", str(exc))

    def test_zero_latitude_hemisphere_n_ok(self):
        zone_id, label = core.zone_with_hemisphere(0.0, "n")
        self.assertEqual(zone_id, "tropical")
        self.assertEqual(label, "0°（北纬）")

    def test_zero_latitude_hemisphere_s_ok(self):
        zone_id, label = core.zone_with_hemisphere(0.0, "s")
        self.assertEqual(zone_id, "tropical")
        self.assertEqual(label, "0°（南纬）")

    def test_zero_latitude_no_hemisphere_ok(self):
        zone_id, label = core.zone_with_hemisphere(0.0, None)
        self.assertEqual(zone_id, "tropical")
        self.assertEqual(label, "0°")

    def test_empty_hemisphere_treated_as_omitted(self):
        zone_id, label = core.zone_with_hemisphere(39.9, "")
        self.assertEqual(zone_id, "north_temperate")

    def test_invalid_hemisphere_raises(self):
        with self.assertRaises(ValueError):
            core.zone_with_hemisphere(39.9, "x")


class TestDescribeZone(unittest.TestCase):
    """五带描述与名称解析。"""

    def test_describe_tropical(self):
        text = core.describe_zone("热带")
        self.assertIn("热带", text)
        self.assertIn("23.5", text)

    def test_describe_north_temperate(self):
        text = core.describe_zone("北温带")
        self.assertIn("北温带", text)
        self.assertIn("66.5", text)

    def test_describe_south_temperate(self):
        text = core.describe_zone("南温带")
        self.assertIn("南温带", text)

    def test_describe_north_frigid(self):
        text = core.describe_zone("北寒带")
        self.assertIn("极昼", text)

    def test_describe_south_frigid(self):
        text = core.describe_zone("南寒带")
        self.assertIn("极夜", text)

    def test_english_alias_accepted(self):
        self.assertEqual(core.resolve_zone_name("tropical"), "tropical")

    def test_english_alias_case_insensitive(self):
        self.assertEqual(core.resolve_zone_name("NORTH_TEMPERATE"), "north_temperate")

    def test_unknown_name_lists_options(self):
        with self.assertRaises(ValueError) as ctx:
            core.describe_zone("北极圈")
        self.assertIn("可选值", str(ctx.exception))

    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            core.describe_zone("")

    def test_none_name_raises(self):
        with self.assertRaises(ValueError):
            core.describe_zone(None)

    def test_number_name_raises(self):
        with self.assertRaises(ValueError):
            core.describe_zone(123)


class TestParseLatitudes(unittest.TestCase):
    """逗号分隔纬度列表的解析。"""

    def test_two_values_ok(self):
        lats = core.parse_latitudes("0,23.5")
        self.assertEqual(lats, [0.0, 23.5])

    def test_many_values_ok(self):
        lats = core.parse_latitudes("0,23.5,66.5,-23.5,-66.5")
        self.assertEqual(len(lats), 5)

    def test_whitespace_tolerated(self):
        lats = core.parse_latitudes(" 0 , 23.5 , 66.5 ")
        self.assertEqual(lats, [0.0, 23.5, 66.5])

    def test_single_value_raises(self):
        with self.assertRaises(ValueError):
            core.parse_latitudes("0")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            core.parse_latitudes("")

    def test_too_many_values_raises(self):
        text = ",".join(["0"] * 21)
        with self.assertRaises(ValueError):
            core.parse_latitudes(text)

    def test_twenty_values_ok(self):
        text = ",".join(["1"] * 20)
        self.assertEqual(len(core.parse_latitudes(text)), 20)

    def test_invalid_value_raises(self):
        with self.assertRaises(ValueError):
            core.parse_latitudes("abc,0")

    def test_duplicates_ok(self):
        lats = core.parse_latitudes("0,0,0")
        self.assertEqual(lats, [0.0, 0.0, 0.0])


class TestCountSeed(unittest.TestCase):
    """数量与随机种子的校验。"""

    def test_count_min_ok(self):
        self.assertEqual(core._validate_count(1), 1)

    def test_count_max_ok(self):
        self.assertEqual(core._validate_count(50), 50)

    def test_count_zero_raises(self):
        with self.assertRaises(ValueError):
            core._validate_count(0)

    def test_count_over_max_raises(self):
        with self.assertRaises(ValueError):
            core._validate_count(51)

    def test_count_bool_raises(self):
        with self.assertRaises(ValueError):
            core._validate_count(True)

    def test_count_string_ok(self):
        self.assertEqual(core._validate_count("12"), 12)

    def test_count_bad_string_raises(self):
        with self.assertRaises(ValueError):
            core._validate_count("abc")

    def test_seed_min_ok(self):
        self.assertEqual(core._validate_seed(0), 0)

    def test_seed_max_ok(self):
        self.assertEqual(core._validate_seed(2 ** 31 - 1), 2 ** 31 - 1)

    def test_seed_over_max_raises(self):
        with self.assertRaises(ValueError):
            core._validate_seed(2 ** 31)

    def test_seed_negative_raises(self):
        with self.assertRaises(ValueError):
            core._validate_seed(-1)

    def test_seed_bool_raises(self):
        with self.assertRaises(ValueError):
            core._validate_seed(True)

    def test_seed_bad_string_raises(self):
        with self.assertRaises(ValueError):
            core._validate_seed("abc")


class TestQuestions(unittest.TestCase):
    """练习题目生成。"""

    def test_count_matches(self):
        self.assertEqual(len(core.make_questions(8, 1)), 8)

    def test_same_seed_reproducible(self):
        q1 = core.make_questions(8, 1)
        q2 = core.make_questions(8, 1)
        self.assertEqual([(q.text, q.answer) for q in q1], [(q.text, q.answer) for q in q2])

    def test_different_seed_differs(self):
        q1 = core.make_questions(8, 1)
        q2 = core.make_questions(8, 2)
        self.assertNotEqual([(q.text, q.answer) for q in q1], [(q.text, q.answer) for q in q2])

    def test_kinds_valid(self):
        kinds = {q.kind for q in core.make_questions(8, 3)}
        self.assertTrue(kinds.issubset({"calc", "boundary", "compare", "pole"}))

    def test_all_questions_have_text_and_answer(self):
        for q in core.make_questions(12, 4):
            self.assertTrue(q.text)
            self.assertTrue(q.answer)

    def test_zero_count_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(0, 1)

    def test_bad_seed_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(4, 2 ** 31)


class TestRender(unittest.TestCase):
    """HTML / SVG 渲染。"""

    def test_map_contains_zone_names(self):
        text = render.render_map()
        for name in ("北寒带", "北温带", "热带", "南温带", "南寒带"):
            self.assertIn(name, text)

    def test_map_contains_boundary_labels(self):
        text = render.render_map()
        for label in ("北极圈", "北回归线", "赤道", "南回归线", "南极圈"):
            self.assertIn(label, text)

    def test_map_contains_latitude_marks(self):
        text = render.render_map()
        for mark in ("66.5°N", "23.5°N", "0°", "23.5°S", "66.5°S"):
            self.assertIn(mark, text)

    def test_map_parses(self):
        _assert_parses(render.render_map())

    def test_map_has_svg(self):
        self.assertIn("<svg", render.render_map())

    def test_sheet_parses(self):
        qs = core.make_questions(4, 1)
        _assert_parses(render.render_sheet(qs, False))

    def test_sheet_contains_question_text(self):
        qs = core.make_questions(4, 1)
        text = render.render_sheet(qs, False)
        self.assertIn(qs[0].text, text)

    def test_sheet_answers_page_present(self):
        qs = core.make_questions(4, 1)
        self.assertIn("参考答案", render.render_sheet(qs, True))

    def test_sheet_no_answers_page(self):
        qs = core.make_questions(4, 1)
        self.assertNotIn("参考答案", render.render_sheet(qs, False))

    def test_sheet_empty_raises(self):
        with self.assertRaises(ValueError):
            render.render_sheet([], False)

    def test_sheet_escapes_html(self):
        from fivezones.core import Question

        qs = [Question("calc", "<script>alert(1)</script>", "<b>x</b>")]
        text = render.render_sheet(qs, True)
        self.assertIn("&lt;script&gt;", text)
        self.assertIn("&lt;b&gt;", text)

    def test_demo_parses(self):
        _assert_parses(render.render_demo())

    def test_demo_contains_sections(self):
        text = render.render_demo()
        self.assertIn("五带定义卡片", text)
        self.assertIn("纬度示例表", text)


class TestCli(unittest.TestCase):
    """命令行入口。"""

    def test_zone_ok(self):
        code, out, _ = _run_main(["zone", "--latitude", "39.9"])
        self.assertEqual(code, 0)
        self.assertIn("北温带", out)

    def test_zone_hemisphere_ok(self):
        code, out, _ = _run_main(["zone", "--latitude", "39.9", "--hemisphere", "N"])
        self.assertEqual(code, 0)
        self.assertIn("北温带", out)

    def test_zone_hemisphere_conflict_returns_2(self):
        code, _, err = _run_main(["zone", "--latitude", "39.9", "--hemisphere", "s"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_zone_invalid_latitude_returns_2(self):
        code, _, err = _run_main(["zone", "--latitude", "91"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_zone_zero_latitude_hemisphere_ok(self):
        code, out, _ = _run_main(["zone", "--latitude", "0", "--hemisphere", "n"])
        self.assertEqual(code, 0)
        self.assertIn("热带", out)

    def test_zone_negative_latitude_output_south(self):
        code, out, _ = _run_main(["zone", "--latitude", "-39.9"])
        self.assertEqual(code, 0)
        self.assertIn("南温带", out)

    def test_describe_ok(self):
        code, out, _ = _run_main(["describe", "--name", "热带"])
        self.assertEqual(code, 0)
        self.assertIn("热带", out)

    def test_describe_unknown_returns_2(self):
        code, _, err = _run_main(["describe", "--name", "北极圈"])
        self.assertEqual(code, 2)
        self.assertIn("可选值", err)

    def test_compare_ok(self):
        code, out, _ = _run_main(["compare", "--latitudes", "0,23.5,66.5"])
        self.assertEqual(code, 0)
        self.assertIn("北温带", out)
        self.assertIn("北寒带", out)

    def test_compare_single_returns_2(self):
        code, _, err = _run_main(["compare", "--latitudes", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_map_writes_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "map.html")
            code, out, _ = _run_main(["map", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("<svg", f.read())

    def test_sheet_writes_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sheet.html")
            code, out, _ = _run_main(["sheet", "--count", "4", "--seed", "1", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))

    def test_sheet_answers_file_contains_page(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sheet.html")
            code, _, _ = _run_main(["sheet", "--count", "2", "-o", path, "--answers"])
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("参考答案", f.read())

    def test_demo_writes_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "demo.html")
            code, _, _ = _run_main(["demo", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))

    def test_write_failure_returns_2(self):
        code, _, err = _run_main(["map", "-o", "/nonexistent_dir_xyz/map.html"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_no_command_returns_2(self):
        code, _, err = _run_main([])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_unknown_subcommand_raises_system_exit(self):
        with self.assertRaises(SystemExit):
            cli.main(["badcmd"])

    def test_sheet_invalid_count_returns_2(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sheet.html")
            code, _, err = _run_main(["sheet", "--count", "0", "-o", path])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_sheet_invalid_seed_returns_2(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "sheet.html")
            code, _, err = _run_main(["sheet", "--seed", "-1", "-o", path])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)


if __name__ == "__main__":
    unittest.main()
