# 六爻占卜系统

> 作者：zorrose  
> Copyright (c) 2026 zorrose. All rights reserved.

## 项目简介

这是一个基于 Python 的六爻排盘工具，负责完成“起卦 → 排盘 → 生成 Markdown 文件”的自动化流程。

项目将六爻使用过程拆成两个阶段：

1. **起卦排盘**：由 `liuyao.py` 完成，包括摇卦、排本卦/变卦、纳甲、世应、六亲、六神、伏神、神煞、农历干支和节气等信息。
2. **断卦分析**：将生成的 Markdown 排盘文件交给 AI 或人工，根据 `断卦提示词.md` 进行解读。

本程序本身专注于**排盘数据生成**，不直接内置断卦结论。

---

## 主要功能

- 自动摇卦：模拟六次铜钱起卦，生成六个爻象。
- 支持指定爻象：可通过 `yao_list` 传入固定卦例，便于测试。
- 本卦与变卦计算：支持老阳、老阴变爻规则。
- 64卦信息：包含卦名、卦宫、阴阳、五行，以及六合、六冲、游魂、归魂等结构标记。
- 纳甲排盘：为本卦、变卦六爻分配天干、地支。
- 世应计算：同时计算本卦和变卦的世爻、应爻。
- 六亲计算：以本卦卦宫五行为“我”，计算本卦与变卦六亲。
- 伏神计算：本卦、变卦均计算伏神；变卦伏神仍以本卦宫位为基准。
- 六神计算：按日干起六神。
- 时间系统：使用 `sxtwl` 本地计算农历、年月日时干支、生肖、节气。
- 日空计算：根据日柱干支计算旬空。
- 神煞计算：支持驿马、桃花、日禄、贵人。
- Markdown 输出：自动保存排盘结果，适合作为 AI 断卦输入。
- 打包兼容：源码运行时输出到源码目录；打包为 exe 后输出到 exe 所在目录。

---

## 环境要求

- Python `>= 3.9`
- 第三方依赖：`sxtwl`

安装依赖：

```bash
pip install -r requirements.txt
```

如果只想手动安装核心依赖：

```bash
pip install sxtwl
```

---

## 快速开始

### 1. 直接运行（自动摇卦）

```bash
python liuyao.py
```

程序会：

1. 以当前电脑时间作为起卦时间，标记"电脑自动"；
2. 自动摇六次卦；
3. 计算完整排盘数据；
4. 在终端显示简要信息；
5. 在脚本所在目录生成一个 Markdown 文件。

输出文件名示例：

```text
20260518_1038.md
```

若同一分钟已有同名文件，会自动追加序号，例如：

```text
20260518_1038_1.md
```

### 2. 手工排盘（指定时间和卦象）

支持通过命令行参数指定起卦时间和卦象，适用于手工排盘场景。

**参数说明：**

- 第 1 个参数（可选）：起卦时间，格式为 `YYYYMMDDHHMM`（12 位数字）
- 第 2 个参数（可选）：爻编码，格式为 6 位数字（从初爻到上爻）

爻编码规则（与程序内部编码一致）：

| 数字 | 爻象 | 说明 |
|------|------|------|
| `1` | 阴 | 少阴 |
| `2` | 阳 | 少阳 |
| `3` | 老阳 | 阳变阴，是变爻 |
| `0` | 老阴 | 阴变阳，是变爻 |

> ⚠️ 注意：程序内部编码与常规理解相反，**1=阴、2=阳**，请留意。

**使用示例：**

```bash
# 只指定时间，正常摇卦
python liuyao.py 202512191800

# 指定时间和卦象（6 位爻编码）
python liuyao.py 202512191800 121212

# 指定卦象，时间用当前电脑时间
python liuyao.py 121212
```

指定时间后，生成的 Markdown 第一行会标记为 **"手工排盘"**，未指定时标记为 **"电脑自动"**。

> 生成时间（文件末尾）始终为文件保存的当前时间，与起卦时间无关。

### 3. 在代码中指定爻象

```python
from liuyao import liuyao_divination

result_file = liuyao_divination(
    save_to_file=True,
    yao_list=["阳", "老阳", "阴", "阳", "老阳", "阳"],
)

print(result_file)
```

`yao_list` 从下往上排列：

```text
[初爻, 二爻, 三爻, 四爻, 五爻, 上爻]
```

允许值：

| 爻象 | 含义 | 是否变爻 |
|------|------|----------|
| `阳` | 少阳 | 否 |
| `阴` | 少阴 | 否 |
| `老阳` | 老阳，阳变阴 | 是 |
| `老阴` | 老阴，阴变阳 | 是 |

### 4. 指定输出目录

```python
from liuyao import liuyao_divination

result_file = liuyao_divination(
    save_to_file=True,
    yao_list=["阳", "阴", "阳", "阴", "阳", "阴"],
    output_dir="d:/python/liuyao/output",
)
```

---

## 标准排盘流程

`prepare_data(yao_list, start_time)` 会按固定顺序一次性计算所有排盘数据，避免重复计算。

| 步骤 | 名称 | 说明 | 主要函数/数据 |
|------|------|------|---------------|
| 1 | 起卦 | 自动摇卦或接收指定爻象 | `throw_coin()` / `yao_list` |
| 2 | 本卦 | 根据六爻计算上下卦 | `get_gua_from_yao_list()` |
| 3 | 变卦 | 老阳变阴、老阴变阳 | `get_changed_yao_list()` |
| 4 | 纳甲 | 为本卦、变卦六爻配天干地支 | `_calc_najia()` |
| 5 | 世应 | 计算本卦、变卦世应位置 | `get_shi_ying()` |
| 6 | 六亲 | 根据本卦卦宫五行计算六亲 | `calc_liuqin_list()` |
| 7 | 伏神 | 查缺失六亲并从本宫首卦取伏神 | `get_fu_shen()` |
| 8 | 时间系统 | 农历、四柱、节气、生肖、日空 | `get_lunar_info()` / `get_nearby_jieqi()` / `get_rikong()` |
| 9 | 六神 | 按日干起六神 | `get_liu_shen()` |
| 10 | 神煞 | 驿马、桃花、日禄、贵人 | `get_yi_ma()` 等 |
| 11 | 输出 | 渲染并保存 Markdown | `render_markdown()` / `save_result()` |

---

## 核心数据结构

### `DivinationData`

所有排盘结果统一封装在 `DivinationData` 中，后续终端显示和 Markdown 输出都从这个对象读取数据。

```python
@dataclass
class DivinationData:
    start_time: datetime.datetime
    yao_list: list[str]
    bian_yao: list[int]

    gua_key: tuple[int, int]
    bian_yao_list: list[str]
    bian_gua_key: tuple[int, int]

    ben_tiangan_list: list[str]
    ben_dizhi_list: list[str]
    bian_tiangan_list: list[str]
    bian_dizhi_list: list[str]

    shi_idx: int
    ying_idx: int
    bian_shi_idx: int
    bian_ying_idx: int

    liuqin_list: list[str]
    bian_liuqin_list: list[str]
    fu_shen_list: list[str]
    bian_fu_shen_list: list[str]

    liu_shen_list: list[str]

    lunar_date: str
    lunar_date_with_hour: str
    year_gan_zhi: str
    month_gan_zhi: str
    day_gan_zhi: str
    hour_gan_zhi: str
    rikong: str
    zodiac: str
    prev_jieqi: str
    next_jieqi: str
    days_to_next: int
    is_manual_time: bool   # 是否手工指定时间（影响第一行显示）

    yi_ma: str
    tao_hua: str
    ri_lu: str
    gui_ren: list[str]
```

---

## 关键函数说明

### `liuyao_divination(save_to_file=True, yao_list=None, output_dir=None, start_time=None) -> str | None`

主入口函数。

功能：

- 记录起卦时间（传入 `start_time` 时为手工排盘，否则使用当前电脑时间）；
- 自动摇卦或使用传入的 `yao_list`；
- 调用 `prepare_data()` 生成完整排盘数据；
- 在终端展示简要排盘；
- 可选保存为 Markdown 文件；
- 保存成功时返回文件路径。

### `prepare_data(yao_list, start_time, is_manual_time=False) -> DivinationData`

核心计算函数。按标准排盘流程一次性完成所有计算，并返回 `DivinationData`。

### `render_markdown(data: DivinationData) -> str`

纯渲染函数，只负责把 `DivinationData` 转成 Markdown 文本，不写文件。

### `save_result(data: DivinationData, output_dir=None) -> str`

保存函数。调用 `render_markdown()` 生成文本，并写入 Markdown 文件。

### `_make_result_filepath(start_time, output_dir=None) -> str`

生成不覆盖已有文件的输出路径。

- 源码运行：默认保存到 `liuyao.py` 所在目录。
- exe 运行：默认保存到 `liuyao.exe` 所在目录。
- 文件名格式：`YYYYMMDD_HHMM.md`，如重名则追加 `_1`、`_2`。

---

## 纳甲规则

纳甲是将天干、地支分配到六个爻位的过程。

| 八卦 | 内卦（初、二、三爻）地支 | 外卦（四、五、上爻）地支 | 天干 |
|------|--------------------------|--------------------------|------|
| 乾 | 子、寅、辰 | 午、申、戌 | 内甲、外壬 |
| 兑 | 巳、卯、丑 | 亥、酉、未 | 丁 |
| 离 | 卯、丑、亥 | 酉、未、巳 | 己 |
| 震 | 子、寅、辰 | 午、申、戌 | 庚 |
| 巽 | 丑、亥、酉 | 未、巳、卯 | 辛 |
| 坎 | 寅、辰、午 | 申、戌、子 | 戊 |
| 艮 | 辰、午、申 | 戌、子、寅 | 丙 |
| 坤 | 未、巳、卯 | 丑、亥、酉 | 内乙、外癸 |

实现位置：`_calc_najia(gua_key)`。

---

## 输出文件示例

生成的 Markdown 文件大致如下：

````markdown
公历起卦时间: 2026年05月18日10时38分 （电脑自动）
农历：丙午年四月初二日巳时
干支: 丙午年癸巳月壬辰日乙巳时  （日空: 午未） 属马
节气: 立夏、小满（还有3天）

神煞：驿马－巳　桃花－子　日禄－卯　贵人－子，申

本卦: 震宫: 水风井
变卦: 巽宫: 巽为风（六冲）

```text
六神   伏神        本卦                             变卦
--------------------------------------------------------------
玄武                父母戊子水   ━ ━   应       兄弟辛卯木   ━━━   世
白虎                妻财戊戌土   ━━━            子孙辛巳火   ━━━
螣蛇                官鬼戊申金   ━ ━            妻财辛未土   ━ ━
勾陈                官鬼辛酉金   ━━━   世       官鬼辛酉金   ━━━   应
朱雀                父母辛亥水   ━━━            父母辛亥水   ━━━
青龙                妻财辛丑土   ━ ━            妻财辛丑土   ━ ━
```

变卦伏神：  官鬼丁巳火 在初爻

生成时间: 2026-05-18 10:38:00
````

> 实际输出以当前起卦时间和卦象为准，上方仅为格式示例。

---

## 与 AI 断卦配合

推荐流程：

1. 运行 `python liuyao.py` 生成排盘 Markdown；
2. 打开生成的 `YYYYMMDD_HHMM.md`；
3. 结合 `断卦提示词.md`，将排盘内容和所问事项一并提供给 AI；
4. AI 根据排盘数据进行断卦分析。

提示词示例：

```text
请根据以下六爻排盘进行断卦。
所问事项：XXX。
重点分析用神、世应、动爻、变卦趋势和应期，并将干支日期转换为公历日期。
```

---

## 项目文件结构

```text
d:\python\liuyao\
├── liuyao.py              # 主程序，六爻排盘核心逻辑
├── test_case.py           # 测试用例
├── requirements.txt       # Python 依赖文件
├── README.md              # 项目说明文档
├── 断卦提示词.md          # AI 断卦提示词
├── build.bat              # PyInstaller 打包脚本
├── liuyao.spec            # PyInstaller 配置
├── app.ico                # 应用图标
├── logo.jpeg              # 原始图标
├── ico.py                 # 图标生成脚本
├── build/                 # 构建目录
└── dist/                  # 打包输出目录
```

---

## 测试

运行测试用例：

```bash
python test_case.py
```

`test_case.py` 主要用于验证固定爻象场景，便于检查本卦、变卦、世应、伏神等排盘结果是否正常。

---

## 打包

项目包含 `build.bat` 和 `liuyao.spec`，可用于通过 PyInstaller 打包为 Windows 可执行文件。

常用方式：

```bash
build.bat
```

打包后文件通常位于：

```text
dist\liuyao.exe
```

运行 exe 后，生成的 Markdown 文件默认保存到 exe 所在目录。

---

## 注意事项

- 起卦时间默认使用电脑当前时间，请确保系统时间准确。
- 农历、干支、节气依赖 `sxtwl` 本地计算，不依赖外部网络 API。
- `yao_list` 必须包含 6 个爻，且只能使用 `阳`、`阴`、`老阳`、`老阴`。
- 本程序生成的是排盘数据，不直接给出断卦结论。
- Markdown 输出使用 UTF-8 编码，建议使用支持 UTF-8 的编辑器查看。
