# fivezones

[![CI](https://github.com/eastyou/fivezones/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/fivezones/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

fivezones 是一个面向初中地理教学的命令行工具，用于判定与讲解地球五带：热带、北温带、南温带、北寒带、南寒带。

## 五带划分规则

纬度约定：北纬为正、南纬为负（纬度范围 -90 到 90）。

| 温度带 | 纬度范围 | 分界 |
| --- | --- | --- |
| 热带 | \|纬度\| < 23.5° | 赤道 0° 属于热带 |
| 北温带 | 23.5° ≤ 纬度 < 66.5° | 北回归线与北极圈之间 |
| 南温带 | -66.5° < 纬度 ≤ -23.5° | 南回归线与南极圈之间 |
| 北寒带 | 纬度 ≥ 66.5° | 北极圈以北 |
| 南寒带 | 纬度 ≤ -66.5° | 南极圈以南 |

边界约定（必须遵守）：

- 23.5°（回归线）归温带：纬度 23.5° 属于北温带，纬度 -23.5° 属于南温带
- 66.5°（极圈）归寒带：纬度 66.5° 属于北寒带，纬度 -66.5° 属于南寒带
- 0°（赤道）归热带

## 特性

- 按纬度判定所属五带（zone），支持可选半球参数 --hemisphere n/s（大小写不敏感）
- 查看某个五带的教学描述（describe），未知名称抛出中文错误并列出可选值
- 2 到 20 个纬度逐行对比所属五带（compare）
- 生成地球五带侧视剖面示意图（map，SVG）：赤道、南北回归线、南北极圈五条分界线、五个色带、标注纬度
- 生成 A4 练习纸 HTML（sheet），四种题型混合，可选答案页，同 seed 结果可复现
- 生成五带定义卡片、示意图与纬度示例的演示页（demo）
- 全部使用 Python 标准库，零第三方依赖，兼容 Python 3.9

## 安装

项目无需安装第三方依赖，把仓库目录加入 Python 路径即可：

```bash
cd fivezones
pip install -e .        # 可选：安装 fivezones 命令
```

也可以不安装，直接用模块方式运行：

```bash
cd fivezones
python3 -m fivezones --help
```

## 使用

按纬度判定五带（北纬为正、南纬为负）：

```bash
python3 -m fivezones zone --latitude 39.9
```

真实运行输出：

```
纬度：39.9°N，所属五带：北温带
北温带：纬度范围 23.5° ≤ 纬度 < 66.5°。位于北回归线与北极圈之间，四季分明，无太阳直射，也无极昼极夜现象。
```

南纬示例（纬度 -23.5 属于南温带）：

```bash
python3 -m fivezones zone --latitude -23.5
```

真实运行输出：

```
纬度：23.5°S，所属五带：南温带
南温带：纬度范围 -66.5° < 纬度 ≤ -23.5°。位于南回归线与南极圈之间，四季分明，无太阳直射，也无极昼极夜现象。
```

半球参数（--hemisphere n/s，大小写不敏感；纬度 0 时可省略或任意给定，与纬度符号冲突时报错）：

```bash
python3 -m fivezones zone --latitude 0 --hemisphere n
```

真实运行输出：

```
纬度：0°（北纬），所属五带：热带
热带：纬度范围 |纬度| < 23.5°。位于南北回归线（23.5°）之间，太阳终年有直射现象，全年炎热，赤道 0° 属于热带。
```

冲突示例（北纬 39.9° 搭配南半球参数 s，退出码 2）：

```
错误：半球参数 S 与纬度符号冲突：39.9°N 表示北纬，不能搭配南半球参数
```

查看五带描述：

```bash
python3 -m fivezones describe --name 热带
```

真实运行输出：

```
热带：纬度范围 |纬度| < 23.5°。位于南北回归线（23.5°）之间，太阳终年有直射现象，全年炎热，赤道 0° 属于热带。
```

未知名称示例（退出码 2）：

```
错误：未知的五带名称：'北极圈'，可选值：热带 / 北温带 / 南温带 / 北寒带 / 南寒带
```

多个纬度对比（2 到 20 个逗号分隔值）：

```bash
python3 -m fivezones compare --latitudes 0,23.5,66.5,-23.5,-66.5
```

真实运行输出：

```
纬度	所属五带	纬度范围
0°	热带	|纬度| < 23.5°
23.5°N	北温带	23.5° ≤ 纬度 < 66.5°
66.5°N	北寒带	纬度 ≥ 66.5°
23.5°S	南温带	-66.5° < 纬度 ≤ -23.5°
66.5°S	南寒带	纬度 ≤ -66.5°
```

五带侧视剖面示意图（SVG：赤道、南北回归线、南北极圈五条分界线，五个色带，标注纬度）：

```bash
python3 -m fivezones map -o map.html
```

真实运行输出：

```
已生成：map.html
```

A4 练习纸（可选答案页）：

```bash
python3 -m fivezones sheet --count 8 --seed 1 -o sheet.html --answers
```

真实运行输出：

```
已生成：sheet.html（题目 8 道，含答案页）
```

教学演示页：

```bash
python3 -m fivezones demo -o demo.html
```

真实运行输出：

```
已生成：demo.html
```

### 参数

| 子命令 | 参数 | 说明 | 默认值 |
| --- | --- | --- | --- |
| zone | --latitude | 纬度，-90 到 90（北纬为正、南纬为负） | 必填 |
| zone | --hemisphere | 半球参数 n/s（大小写不敏感），纬度 0 时可省略，与纬度符号冲突时报错 | 空 |
| describe | --name | 五带名称：热带 / 北温带 / 南温带 / 北寒带 / 南寒带 | 必填 |
| compare | --latitudes | 逗号分隔的纬度列表，2 到 20 个值 | 必填 |
| map | -o, --output | 输出 HTML 文件路径 | 必填 |
| sheet | --count | 题目数量，1 到 50 | 8 |
| sheet | --seed | 随机种子，0 到 2**31-1 | 1 |
| sheet | -o, --output | 输出 HTML 文件路径 | 必填 |
| sheet | --answers | 附带答案页 | 否 |
| demo | -o, --output | 输出 HTML 文件路径 | 必填 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 执行成功 |
| 2 | 输入非法（纬度、半球、名称、列表、数量、种子等校验失败）或写文件失败 |

## 作为库使用

```python
from fivezones import (
    describe_zone,
    format_latitude,
    make_questions,
    parse_latitudes,
    resolve_zone_name,
    zone_of,
    zone_with_hemisphere,
)

# 按纬度判定五带（北纬为正、南纬为负）
print(zone_of(39.9))            # north_temperate
print(zone_of(23.5))            # north_temperate（回归线归温带）
print(zone_of(66.5))            # north_frigid（极圈归寒带）
print(zone_of(0.0))             # tropical（赤道归热带）

# 纬度标签
print(format_latitude(-23.5))   # 23.5°S

# 可选半球参数（大小写不敏感，与纬度符号冲突时报错）
zone_id, label = zone_with_hemisphere(39.9, "N")
print(zone_id, label)           # north_temperate 39.9°N

# 五带描述
print(describe_zone("热带"))    # 热带：纬度范围 |纬度| < 23.5°。……

# 逗号分隔的纬度列表（2 到 20 个值）
print(parse_latitudes("0,23.5,66.5"))  # [0.0, 23.5, 66.5]

# 练习题目（同 seed 结果可复现）
questions = make_questions(count=8, seed=1)
for q in questions:
    print(q.kind, q.text, q.answer)
```

真实运行输出（make_questions(4, 1) 前 4 道）：

```
calc | 某地纬度 65.7°S，该地位于地球五带中的哪个温度带？ | 纬度 65.7°S 属于 南温带（范围 -66.5° < 纬度 ≤ -23.5°）
boundary | 判断：纬度 23.5°N 位于哪个温度带？ | 纬度 23.5°N 属于 北温带（范围 23.5° ≤ 纬度 < 66.5°）
compare | 比较：纬度 54.3°N 与纬度 78.6°S，哪一个更靠近极点（纬度绝对值更大）？ | 纬度 78.6°S 更靠近极点
pole | 判断：纬度 72.3°S 属于寒带吗？该地是否可能出现极昼或极夜？ | 属于寒带，纬度高，可能出现极昼与极夜现象
```

## 开发与测试

仅用 unittest 标准库，共 106 个测试方法，覆盖正常值、边界（0 / 23.5 / 66.5 / ±90 / 负数 / 超范围 / 空输入 / 未知名称）、半球参数与纬度符号冲突、main 返回 2 且 stderr 含「错误：」、HTML/SVG 可被 html.parser 解析、SVG 文本用 html.escape 转义、seed 可复现、全部子命令。

```bash
cd fivezones
python3 -m unittest discover -s tests -v
```

已知值验证（写入测试断言）：

- 纬度 0 属于热带；纬度 23.5 属于北温带（回归线归温带）
- 纬度 -23.5 属于南温带；纬度 66.5 属于北寒带（极圈归寒带）
- 纬度 -66.5 属于南寒带；纬度 90 / -90 分别属于北寒带 / 南寒带
- 半球参数 N 与南纬冲突、S 与北纬冲突时报错；纬度 0 时半球参数可省略

## License

[MIT](LICENSE) © 2026 eastyou
