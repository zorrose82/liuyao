#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
六爻排盘断言测试用例。
使用方法: python test_case.py
"""

import datetime
import os
import sys
import tempfile
from typing import TypedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import liuyao


FIXED_TIME = datetime.datetime(2026, 4, 30, 12, 0)


class TestCase(TypedDict):
    name: str
    yao_list: list[str]
    expected_ben: str
    expected_bian: str
    expected_bian_yao: list[int]
    expected_fu: list[str]
    expected_bian_fu: list[str]


TEST_CASES: list[TestCase] = [
    {
        "name": "天泽履变火雷噬嗑",
        "yao_list": ["阳", "老阳", "阴", "阳", "老阳", "阳"],
        "expected_ben": "天泽履",
        "expected_bian": "火雷噬嗑",
        "expected_bian_yao": [1, 4],
        "expected_fu": ["妻财丙子水"],
        "expected_bian_fu": [],
    },
    {
        "name": "地泽临（静卦）",
        "yao_list": ["阳", "阳", "阴", "阴", "阴", "阴"],
        "expected_ben": "地泽临",
        "expected_bian": "地泽临",
        "expected_bian_yao": [],
        "expected_fu": [],
        "expected_bian_fu": [],
    },
    {
        "name": "山火贲变离为火",
        "yao_list": ["阳", "阴", "阳", "老阴", "阴", "阳"],
        "expected_ben": "山火贲",
        "expected_bian": "离为火",
        "expected_bian_yao": [3],
        "expected_fu": ["父母丙午火", "子孙丙申金"],
        "expected_bian_fu": [],
    },
    {
        "name": "天雷无妄变泽雷随",
        "yao_list": ["阳", "阴", "阴", "阳", "阳", "老阳"],
        "expected_ben": "天雷无妄",
        "expected_bian": "泽雷随",
        "expected_bian_yao": [5],
        "expected_fu": [],
        "expected_bian_fu": ["子孙辛巳火"],
    },
    {
        "name": "地风升变水山蹇",
        "yao_list": ["阴", "老阳", "阳", "阴", "老阴", "阴"],
        "expected_ben": "地风升",
        "expected_bian": "水山蹇",
        "expected_bian_yao": [1, 4],
        "expected_fu": ["兄弟庚寅木", "子孙庚午火"],
        "expected_bian_fu": ["兄弟庚寅木"],
    },
]


def _gua_name(gua_key: tuple[int, int]) -> str:
    return liuyao.GUA_DATA[gua_key][0]


def _non_empty(items: list[str]) -> list[str]:
    return [item for item in items if item]


def test_changed_yao_list() -> None:
    assert liuyao.get_changed_yao_list(["阳", "阴", "老阳", "老阴", "阳", "阴"]) == [
        "阳", "阴", "阴", "阳", "阳", "阴"
    ]


def test_invalid_yao_input() -> None:
    for invalid in (["阳"] * 5, ["阳", "阴", "老阳", "老阴", "阳", "错误"]):
        try:
            _ = liuyao.get_gua_from_yao_list(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"无效爻列表未抛出 ValueError: {invalid}")


def test_prepare_data() -> None:
    for case in TEST_CASES:
        data = liuyao.prepare_data(case["yao_list"], FIXED_TIME)
        assert _gua_name(data.gua_key) == case["expected_ben"], case["name"]
        assert _gua_name(data.bian_gua_key) == case["expected_bian"], case["name"]
        assert data.bian_yao == case["expected_bian_yao"], case["name"]
        assert _non_empty(data.fu_shen_list) == case["expected_fu"], case["name"]
        assert _non_empty(data.bian_fu_shen_list) == case["expected_bian_fu"], case["name"]
        assert len(data.liuqin_list) == 6, case["name"]
        assert len(data.bian_liuqin_list) == 6, case["name"]


def test_render_and_save() -> None:
    data = liuyao.prepare_data(TEST_CASES[0]["yao_list"], FIXED_TIME)
    markdown = liuyao.render_markdown(data)
    assert "本卦: 艮宫: 天泽履" in markdown
    assert "变卦: 巽宫: 火雷噬嗑" in markdown
    assert "妻财丙子水" in markdown

    with tempfile.TemporaryDirectory() as tmpdir:
        filename = liuyao.save_result(data, output_dir=tmpdir)
        assert os.path.dirname(filename) == os.path.abspath(tmpdir)
        assert os.path.exists(filename)
        with open(filename, "r", encoding="utf-8") as f:
            assert f.read() == markdown


def main() -> None:
    test_changed_yao_list()
    test_invalid_yao_input()
    test_prepare_data()
    test_render_and_save()
    print("所有测试通过")


if __name__ == "__main__":
    main()
