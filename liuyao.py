# pyright: reportAny=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false, reportUnusedCallResult=false
import random
import datetime
import os
import sys
import sxtwl  # 寿星天文历库，用于本地计算农历
from dataclasses import dataclass

# @author: zorrose
# @copyright: Copyright (c) 2026 zorrose. All rights reserved.

# ========== 干支历法计算 ==========
# 天干地支
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# sxtwl 所需的常量数组（顺序不可修改）
JQMC = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明", "谷雨", "立夏",
     "小满", "芒种", "夏至", "小暑", "大暑", "立秋", "处暑", "白露", "秋分", "寒露", "霜降",
     "立冬", "小雪", "大雪"]  # 节气名，顺序不可修改

# 节气对应的月份地支（简化版）
# 正月寅、二月卯、三月辰、四月巳、五月午、六月未
# 七月申、八月酉、九月戌、十月亥、十一月子、十二月丑


def get_gan_zhi_hour(day_gan: str, hour: int) -> str:
    """使用 sxtwl 计算时柱干支
    
    时辰划分：子(23-1) 丑(1-3) 寅(3-5) 卯(5-7)
               辰(7-9)  巳(9-11) 午(11-13) 未(13-15)
               申(15-17) 酉(17-19) 戌(19-21) 亥(21-23)
    """
    # 获取日干索引
    day_gan_idx = TIAN_GAN.index(day_gan[0])
    
    # 使用 sxtwl.getShiGz() 计算时柱
    shi_gz = sxtwl.getShiGz(day_gan_idx, hour)
    
    # 返回时柱干支
    return TIAN_GAN[shi_gz.tg] + DI_ZHI[shi_gz.dz]


def get_rikong(day_gan: str, day_zhi: str) -> str:
    """计算日空（空亡）

    根据日柱干支判断属于哪一旬，该旬起始地支的前两位即为空亡。
    六甲旬：甲子旬空戌亥、甲戌旬空申酉、甲申旬空午未、
            甲午旬空辰巳、甲辰旬空寅卯、甲寅旬空子丑
    """
    g = TIAN_GAN.index(day_gan)   # 日干索引
    d = DI_ZHI.index(day_zhi)     # 日支索引
    # 旬起始地支索引 = 日支索引 - 日干索引 (mod 12)
    xun_start = (d - g + 12) % 12
    # 空亡为旬起始地支的前两位
    kong1 = DI_ZHI[(xun_start - 2 + 12) % 12]
    kong2 = DI_ZHI[(xun_start - 1 + 12) % 12]
    return kong1 + kong2


# ========== 节气计算（寿星简化算法，适用于1900-2100年） ==========
# 24节气名称（按太阳黄经排序）

def get_nearby_jieqi(dt: datetime.datetime) -> tuple[str, str, int]:
    """使用 sxtwl 获取指定日期附近的两个节气（支持任意年份）

    Returns:
        (上一个节气名, 下一个节气名, 距离下一个节气的天数)
    """
    # 获取当前日期的 sxtwl 日对象
    day = sxtwl.fromSolar(dt.year, dt.month, dt.day)
    dt_date = dt.date()

    # 查找上一个节气
    prev_day = day
    prev_name = ""
    while True:
        if prev_day.hasJieQi():
            jieqi_idx = prev_day.getJieQi()
            prev_name = JQMC[jieqi_idx]
            break
        prev_day = prev_day.before(1)  # 向前推1天

    # 查找下一个节气
    next_day = day
    next_name = ""
    days_to_next = 0
    while True:
        if next_day.hasJieQi():
            jieqi_idx = next_day.getJieQi()
            next_name = JQMC[jieqi_idx]
            # 计算距离下一个节气的天数
            next_date = datetime.date(next_day.getSolarYear(), next_day.getSolarMonth(), next_day.getSolarDay())
            days_to_next = (next_date - dt_date).days
            break
        next_day = next_day.after(1)  # 向后推1天

    return (prev_name, next_name, days_to_next)


# ========== 农历计算（sxtwl库）==========
def get_lunar_info(dt: datetime.datetime) -> dict[str, str]:
    """使用 sxtwl 库本地计算农历信息
    
    Returns:
        包含 lunar_date（农历日期）、year_gan_zhi、month_gan_zhi、
        day_gan_zhi、zodiac（生肖）的字典
    """
    try:
        # 使用 sxtwl 计算农历
        day = sxtwl.fromSolar(dt.year, dt.month, dt.day)
        
        # 获取农历日期
        lunar_year = day.getLunarYear()
        lunar_month = day.getLunarMonth()
        lunar_day = day.getLunarDay()
        is_leap = day.isLunarLeap()
        
        # 格式化农历日期
        lunar_date = f"{lunar_year}年"
        if is_leap:
            lunar_date += "闰"
        
        # 农历月份中文
        month_names = ["", "正", "二", "三", "四", "五", "六", 
                       "七", "八", "九", "十", "十一", "腊"]
        # 农历日中文
        day_names = ["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
                     "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
                     "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"]
        
        month_name = month_names[lunar_month] if 1 <= lunar_month <= 12 else str(lunar_month)
        day_name = day_names[lunar_day - 1] if 1 <= lunar_day <= 30 else str(lunar_day)
        
        lunar_date += f"{month_name}月{day_name}"
        
        # 获取干支（使用 sxtwl 成熟的方法）
        year_gz = day.getYearGZ()
        month_gz = day.getMonthGZ()
        day_gz = day.getDayGZ()
        
        # 处理晚子时（23:00-24:00）和早子时（0:00-1:00）
        # isZaoWanZiShi=True: 早子时模式
        # isZaoWanZiShi=False: 晚子时模式
        if dt.hour >= 23:
            # 晚子时：日柱用当天，时柱按晚子时计算
            hour_gz = day.getHourGZ(dt.hour, isZaoWanZiShi=False)
        else:
            # 早子时或正常时辰
            hour_gz = day.getHourGZ(dt.hour, isZaoWanZiShi=True)
        
        year_gan = TIAN_GAN[year_gz.tg]
        year_zhi = DI_ZHI[year_gz.dz]
        month_gan = TIAN_GAN[month_gz.tg]
        month_zhi = DI_ZHI[month_gz.dz]
        day_gan = TIAN_GAN[day_gz.tg]
        day_zhi = DI_ZHI[day_gz.dz]
        hour_gan = TIAN_GAN[hour_gz.tg]
        hour_zhi = DI_ZHI[hour_gz.dz]
        shi_chen = hour_zhi  # 时辰名称就是时支
        
        # 生成新的农历日期格式：丙午年三月十四日午时

        lunar_date_with_hour = f"{year_gan}{year_zhi}年{month_name}月{day_name}日{shi_chen}时"
        
        year_gan_zhi = f"{year_gan}{year_zhi}年"
        month_gan_zhi = f"{month_gan}{month_zhi}月"
        day_gan_zhi = f"{day_gan}{day_zhi}日"
        
        # 获取生肖（根据年地支）
        zodiac_animals = ["鼠", "牛", "虎", "兔", "龙", "蛇", 
                          "马", "羊", "猴", "鸡", "狗", "猪"]
        zodiac = zodiac_animals[year_gz.dz]
        
        return {
            "lunar_date": lunar_date,
            "lunar_date_with_hour": lunar_date_with_hour,  # 新格式：丙午年三月十四日午时
            "year_gan_zhi": year_gan_zhi,
            "month_gan_zhi": month_gan_zhi,
            "day_gan_zhi": day_gan_zhi,
            "day_gan": day_gan,  # 日干（用于六神计算）
            "day_zhi": day_zhi,  # 日支（用于神煞计算）
            "hour_gan_zhi": f"{hour_gan}{hour_zhi}",  # 时柱（不含"时"字）
            "hour_gan": hour_gan,
            "hour_zhi": hour_zhi,
            "zodiac": zodiac,
        }
        
    except Exception as e:
        # sxtwl 计算失败，直接抛出异常
        raise RuntimeError(f"sxtwl 计算失败: {e}") from e


# ========== 神煞计算 ==========
def get_yi_ma(day_zhi: str) -> str:
    """计算驿马（根据日支）"""
    yi_ma_map = {
        "申": "寅", "子": "寅", "辰": "寅",
        "亥": "巳", "卯": "巳", "未": "巳",
        "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥",
    }
    return yi_ma_map.get(day_zhi, "")


def get_tao_hua(day_zhi: str) -> str:
    """计算桃花（根据日支）"""
    tao_hua_map = {
        "寅": "卯", "午": "卯", "戌": "卯",
        "申": "酉", "子": "酉", "辰": "酉",
        "亥": "子", "卯": "子", "未": "子",
        "巳": "午", "酉": "午", "丑": "午",
    }
    return tao_hua_map.get(day_zhi, "")


def get_ri_lu(day_gan: str) -> str:
    """计算日禄（根据日干）"""
    ri_lu_map = {
        "甲": "寅", "乙": "卯", "丙": "巳", "丁": "午",
        "戊": "巳", "己": "午", "庚": "申", "辛": "酉",
        "壬": "亥", "癸": "子",
    }
    return ri_lu_map.get(day_gan, "")


def get_gui_ren(day_gan: str) -> list[str]:
    """计算贵人（根据日干，返回昼贵人和夜贵人）"""
    gui_ren_map = {
        "甲": ["丑", "未"],
        "戊": ["丑", "未"],
        "庚": ["丑", "未"],
        "乙": ["子", "申"],
        "己": ["子", "申"],
        "丙": ["亥", "酉"],
        "丁": ["亥", "酉"],
        "壬": ["卯", "巳"],
        "癸": ["卯", "巳"],
        "辛": ["寅", "午"],
    }
    return gui_ren_map.get(day_gan, ["", ""])


# 64卦数据：键为(上卦, 下卦)的组合，值为卦名和属性
# 八卦：乾(天)、兑(泽)、离(火)、震(雷)、巽(风)、坎(水)、艮(山)、坤(地)
# 用数字表示：0=乾、1=兑、2=离、3=震、4=巽、5=坎、6=艮、7=坤

GUA_DATA = {
    # 乾宫八卦 (上卦为乾0)
    # 八纯卦为六冲卦
    (0, 0): ("乾为天", "乾宫", "阳", "金", "六冲"),  # 八纯卦
    (0, 4): ("天风姤", "乾宫", "阳", "金", ""),
    (0, 6): ("天山遁", "乾宫", "阳", "金", ""),
    (0, 7): ("天地否", "乾宫", "阳", "金", "六合"),  # 六合卦
    (4, 7): ("风地观", "乾宫", "阳", "金", ""),
    (6, 7): ("山地剥", "乾宫", "阳", "金", ""),
    (2, 7): ("火地晋", "乾宫", "阳", "金", "游魂"),  # 游魂卦
    (2, 0): ("火天大有", "乾宫", "阳", "金", "归魂"),  # 归魂卦
    
    # 兑宫八卦 (上卦为兑1)
    # 八纯卦为六冲卦
    (1, 1): ("兑为泽", "兑宫", "阴", "金", "六冲"),  # 八纯卦
    (1, 5): ("泽水困", "兑宫", "阴", "金", "六合"),  # 六合卦
    (1, 7): ("泽地萃", "兑宫", "阴", "金", ""),
    (1, 6): ("泽山咸", "兑宫", "阴", "金", ""),
    (5, 6): ("水山蹇", "兑宫", "阴", "金", ""),
    (7, 6): ("地山谦", "兑宫", "阴", "金", ""),
    (3, 6): ("雷山小过", "兑宫", "阴", "金", "游魂"),  # 游魂卦
    (3, 1): ("雷泽归妹", "兑宫", "阴", "金", "归魂"),  # 归魂卦
    
    # 离宫八卦 (上卦为离2)
    # 八纯卦为六冲卦
    (2, 2): ("离为火", "离宫", "阴", "火", "六冲"),  # 八纯卦
    (2, 6): ("火山旅", "离宫", "阴", "火", "六合"),  # 六合卦
    (2, 4): ("火风鼎", "离宫", "阴", "火", ""),
    (2, 5): ("火水未济", "离宫", "阴", "火", ""),
    (6, 5): ("山水蒙", "离宫", "阴", "火", ""),
    (4, 5): ("风水涣", "离宫", "阴", "火", ""),
    (0, 5): ("天水讼", "离宫", "阴", "火", "游魂"),  # 游魂卦
    (0, 2): ("天火同人", "离宫", "阴", "火", "归魂"),  # 归魂卦
    
    # 震宫八卦 (上卦为震3)
    # 八纯卦为六冲卦
    (3, 3): ("震为雷", "震宫", "阳", "木", "六冲"),  # 八纯卦
    (3, 7): ("雷地豫", "震宫", "阳", "木", "六合"),  # 六合卦
    (3, 5): ("雷水解", "震宫", "阳", "木", ""),
    (3, 4): ("雷风恒", "震宫", "阳", "木", ""),
    (7, 4): ("地风升", "震宫", "阳", "木", ""),
    (5, 4): ("水风井", "震宫", "阳", "木", ""),
    (1, 4): ("泽风大过", "震宫", "阳", "木", "游魂"),  # 游魂卦
    (1, 3): ("泽雷随", "震宫", "阳", "木", "归魂"),  # 归魂卦
    
    # 巽宫八卦 (上卦为巽4)
    # 八纯卦为六冲卦
    (4, 4): ("巽为风", "巽宫", "阴", "木", "六冲"),  # 八纯卦
    (4, 0): ("风天小畜", "巽宫", "阴", "木", ""),
    (4, 2): ("风火家人", "巽宫", "阴", "木", ""),
    (4, 3): ("风雷益", "巽宫", "阴", "木", ""),
    (0, 3): ("天雷无妄", "巽宫", "阴", "木", "六冲"),  # 六冲卦（特例）
    (2, 3): ("火雷噬嗑", "巽宫", "阴", "木", ""),
    (6, 3): ("山雷颐", "巽宫", "阴", "木", "游魂"),  # 游魂卦
    (6, 4): ("山风蛊", "巽宫", "阴", "木", "归魂"),  # 归魂卦
    
    # 坎宫八卦 (上卦为坎5)
    # 八纯卦为六冲卦
    (5, 5): ("坎为水", "坎宫", "阳", "水", "六冲"),  # 八纯卦
    (5, 1): ("水泽节", "坎宫", "阳", "水", "六合"),  # 六合卦
    (5, 3): ("水雷屯", "坎宫", "阳", "水", ""),
    (5, 2): ("水火既济", "坎宫", "阳", "水", ""),
    (1, 2): ("泽火革", "坎宫", "阳", "水", ""),
    (3, 2): ("雷火丰", "坎宫", "阳", "水", ""),
    (7, 2): ("地火明夷", "坎宫", "阳", "水", "游魂"),  # 游魂卦
    (7, 5): ("地水师", "坎宫", "阳", "水", "归魂"),  # 归魂卦
    
    # 艮宫八卦 (上卦为艮6)
    # 八纯卦为六冲卦
    (6, 6): ("艮为山", "艮宫", "阳", "土", "六冲"),  # 八纯卦
    (6, 2): ("山火贲", "艮宫", "阳", "土", "六合"),  # 六合卦
    (6, 0): ("山天大畜", "艮宫", "阳", "土", ""),
    (6, 1): ("山泽损", "艮宫", "阳", "土", ""),
    (2, 1): ("火泽睽", "艮宫", "阳", "土", ""),
    (0, 1): ("天泽履", "艮宫", "阳", "土", ""),
    (4, 1): ("风泽中孚", "艮宫", "阳", "土", "游魂"),  # 游魂卦
    (4, 6): ("风山渐", "艮宫", "阳", "土", "归魂"),  # 归魂卦
    
    # 坤宫八卦 (上卦为坤7)
    # 八纯卦为六冲卦
    (7, 7): ("坤为地", "坤宫", "阴", "土", "六冲"),  # 八纯卦
    (7, 3): ("地雷复", "坤宫", "阴", "土", "六合"),  # 六合卦
    (7, 1): ("地泽临", "坤宫", "阴", "土", ""),
    (7, 0): ("地天泰", "坤宫", "阴", "土", "六合"),  # 六合卦
    (3, 0): ("雷天大壮", "坤宫", "阴", "土", "六冲"),  # 六冲卦（特例）
    (1, 0): ("泽天夬", "坤宫", "阴", "土", ""),
    (5, 0): ("水天需", "坤宫", "阴", "土", "游魂"),  # 游魂卦
    (5, 7): ("水地比", "坤宫", "阴", "土", "归魂"),  # 归魂卦
}

# 八卦名称映射
BA_GUA_NAMES = {
    0: "乾(天)",
    1: "兑(泽)",
    2: "离(火)",
    3: "震(雷)",
    4: "巽(风)",
    5: "坎(水)",
    6: "艮(山)",
    7: "坤(地)",
}

# 爻编码值到卦索引的映射
# 编码规则：(三爻<<2)+(二爻<<1)+初爻，阳=1，阴=0
# 乾(阳阳阳)=111=7→0, 兑(阴阳阳)=011=3→1, 离(阳阴阳)=101=5→2
# 震(阴阴阳)=001=1→3, 巽(阳阳阴)=110=6→4, 坎(阴阳阴)=010=2→5
# 艮(阳阴阴)=100=4→6, 坤(阴阴阴)=000=0→7
ENCODING_TO_IDX = {7: 0, 3: 1, 5: 2, 1: 3, 6: 4, 2: 5, 4: 6, 0: 7}

# 爻的表示
YAO_SYMBOLS = {
    "阳": "━━━",      # 阳爻
    "阴": "━ ━",      # 阴爻
    "老阳": "━━━ ○",  # 老阳（变爻）
    "老阴": "━ ━ ×",  # 老阴（变爻）
}

# 纳甲地支分配（根据八卦索引和爻位置）
# 八卦索引：0=乾、1=兑、2=离、3=震、4=巽、5=坎、6=艮、7=坤
# 爻位置：0=初爻、1=二爻、2=三爻、3=四爻、4=五爻、5=上爻
# 内卦（初、二、三爻）和外卦（四、五、上爻）分开

# 地支五行对应
DIZHI_WUXING = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木",
    "辰": "土", "巳": "火", "午": "火", "未": "土",
    "申": "金", "酉": "金", "戌": "土", "亥": "水"
}

# 六亲名称
LIU_QIN_NAMES = ["父母", "兄弟", "妻财", "官鬼", "子孙"]

# 纳甲规则：每个八卦的地支分配
# 格式：{八卦索引: {"内卦": [初爻地支, 二爻地支, 三爻地支], "外卦": [四爻地支, 五爻地支, 上爻地支]}}
NA_JIA = {
    0: {"内卦": ["子", "寅", "辰"], "外卦": ["午", "申", "戌"]},  # 乾
    1: {"内卦": ["巳", "卯", "丑"], "外卦": ["亥", "酉", "未"]},  # 兑
    2: {"内卦": ["卯", "丑", "亥"], "外卦": ["酉", "未", "巳"]},  # 离
    3: {"内卦": ["子", "寅", "辰"], "外卦": ["午", "申", "戌"]},  # 震（同乾）
    4: {"内卦": ["丑", "亥", "酉"], "外卦": ["未", "巳", "卯"]},  # 巽
    5: {"内卦": ["寅", "辰", "午"], "外卦": ["申", "戌", "子"]},  # 坎
    6: {"内卦": ["辰", "午", "申"], "外卦": ["戌", "子", "寅"]},  # 艮
    7: {"内卦": ["未", "巳", "卯"], "外卦": ["丑", "亥", "酉"]},  # 坤
}

# 卦宫五行（从GUA_DATA中提取）
# GUA_DATA中每个条目的第4个元素是五行
# 乾宫、兑宫 -> 金
# 离宫 -> 火
# 震宫、巽宫 -> 木
# 坎宫 -> 水
# 艮宫、坤宫 -> 土

# 宫位到五行的映射
GONG_WUXING = {
    "乾宫": "金",
    "兑宫": "金",
    "离宫": "火",
    "震宫": "木",
    "巽宫": "木",
    "坎宫": "水",
    "艮宫": "土",
    "坤宫": "土",
}

# 宫位到首卦的映射（首卦 = 纯卦，上卦==下卦）
GONG_SHOU_GUA = {
    "乾宫": (0, 0),  # 乾为天
    "兑宫": (1, 1),  # 兑为泽
    "离宫": (2, 2),  # 离为火
    "震宫": (3, 3),  # 震为雷
    "巽宫": (4, 4),  # 巽为风
    "坎宫": (5, 5),  # 坎为水
    "艮宫": (6, 6),  # 艮为山
    "坤宫": (7, 7),  # 坤为地
}

# 纳甲天干映射：八卦索引 -> (内卦天干, 外卦天干)
# 乾纳甲壬、坤纳乙癸、艮纳丙、兑纳丁、坎纳戊、离纳己、震纳庚、巽纳辛
NA_JIA_TIANGAN = {
    0: ("甲", "壬"),  # 乾
    1: ("丁", "丁"),  # 兑
    2: ("己", "己"),  # 离
    3: ("庚", "庚"),  # 震
    4: ("辛", "辛"),  # 巽
    5: ("戊", "戊"),  # 坎
    6: ("丙", "丙"),  # 艮
    7: ("乙", "癸"),  # 坤
}


def get_fu_shen(ben_gua_key: tuple[int, int], gong: str | None = None) -> list[str]:
    """
    计算伏神
    
    伏神规则：
    1. 检查本卦是否缺少某个六亲（兄弟、父母、子孙、妻财、官鬼）
    2. 如果缺少某个六亲，从首卦中取出该六亲所在的爻作为伏神
    3. 伏神显示在该爻位上（首卦中该六亲所在的爻位）
    4. 如果本卦六亲完整，则无伏神
    
    Args:
        ben_gua_key: 本卦键值 (上卦索引, 下卦索引)
        gong: 可选，指定使用哪个宫位来计算伏神。如果为None，则使用本卦自己的宫位。
    
    Returns:
        list[str]: 6个位置的伏神显示文本，格式为"六亲天干地支五行"，该爻位有伏神则填入，无则为空字符串
    """
    gua_info = GUA_DATA[ben_gua_key]
    if gong is None:
        gong = gua_info[1]  # 宫位名称
    gong_wuxing = GONG_WUXING[gong]  # 宫位五行
    shou_gua_key = GONG_SHOU_GUA[gong]

    _, ben_dizhi_list = _calc_najia(ben_gua_key)
    liuqin_set = set(calc_liuqin_list(ben_dizhi_list, gong_wuxing))
    missing_liuqin = {"兄弟", "父母", "子孙", "妻财", "官鬼"} - liuqin_set

    fu_shen_list = [""] * 6
    if not missing_liuqin:
        return fu_shen_list

    shou_tiangan_list, shou_dizhi_list = _calc_najia(shou_gua_key)
    shou_liuqin_list = calc_liuqin_list(shou_dizhi_list, gong_wuxing)
    for missing in missing_liuqin:
        for i, liu_qin in enumerate(shou_liuqin_list):
            if liu_qin == missing:
                dizhi = shou_dizhi_list[i]
                tiangan = shou_tiangan_list[i]
                wuxing = DIZHI_WUXING[dizhi]
                fu_shen_list[i] = f"{liu_qin}{tiangan}{dizhi}{wuxing}"
                break

    return fu_shen_list



def get_liu_qin_for_wuxing(dizhi_wuxing: str, gong_wuxing: str) -> str:
    """
    根据地支五行和宫位五行计算六亲
    
    Args:
        dizhi_wuxing: 地支的五行
        gong_wuxing: 宫位的五行
    
    Returns:
        str: 六亲名称
    """
    # 我（宫位五行）
    # 生我 -> 父母
    # 我生 -> 子孙
    # 克我 -> 官鬼
    # 我克 -> 妻财
    # 同我 -> 兄弟
    
    # 五行生克关系
    # 木生火、火生土、土生金、金生水、水生木
    # 木克土、土克水、水克火、火克金、金克木
    
    wuxing = ["木", "火", "土", "金", "水"]
    
    if dizhi_wuxing == gong_wuxing:
        return "兄弟"  # 同我
    
    # 找到索引
    wo_idx = wuxing.index(gong_wuxing)
    ta_idx = wuxing.index(dizhi_wuxing)
    
    # 生我：ta 生 wo (ta 的索引 + 1) % 5 == wo 的索引
    if (ta_idx + 1) % 5 == wo_idx:
        return "父母"  # 生我
    
    # 我生：wo 生 ta
    if (wo_idx + 1) % 5 == ta_idx:
        return "子孙"  # 我生
    
    # 克我：ta 克 wo
    # 木克土、土克水、水克火、火克金、金克木
    ke_map = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    if ke_map[dizhi_wuxing] == gong_wuxing:
        return "官鬼"  # 克我
    
    # 我克：wo 克 ta
    if ke_map[gong_wuxing] == dizhi_wuxing:
        return "妻财"  # 我克
    
    return "未知"


def calc_liuqin_list(dizhi_list: list[str], gong_wuxing: str) -> list[str]:
    """根据地支列表和宫位五行，统一计算六亲列表。"""
    return [
        get_liu_qin_for_wuxing(DIZHI_WUXING[dizhi], gong_wuxing)
        for dizhi in dizhi_list
    ]


# ========== 六神计算 ==========

# 六神：青龙、朱雀、勾陈、螣蛇、白虎、玄武
# 根据日干确定：甲乙青龙、丙丁朱雀、戊勾陈、己螣蛇、庚辛白虎、壬癸玄武
LIU_SHEN = ["青龙", "朱雀", "勾陈", "螣蛇", "白虎", "玄武"]

# 日干到六神的映射
# 甲乙起青龙，丙丁起朱雀，戊起勾陈，己起螣蛇，庚辛起白虎，壬癸起玄武
DAY_GAN_LIU_SHEN = {
    "甲": 0, "乙": 0,  # 青龙
    "丙": 1, "丁": 1,  # 朱雀
    "戊": 2,             # 勾陈
    "己": 3,             # 螣蛇
    "庚": 4, "辛": 4,  # 白虎
    "壬": 5, "癸": 5,  # 玄武
}

# ========== 世应计算 ==========

# 京房八宫世应位置表
# 格式：{卦宫索引: (世爻位置, 应爻位置)}，位置0=初爻，5=上爻
# 八宫卦的世应规律：
# 本宫卦（纯卦）：世在六爻（上爻）
# 一世卦：世在初爻
# 二世卦：世在二爻
# 三世卦：世在三爻
# 四世卦：世在四爻
# 五世卦：世在五爻
# 游魂卦：世在四爻
# 归魂卦：世在三爻

# 64卦世应位置（0=初爻，1=二爻，2=三爻，3=四爻，4=五爻，5=上爻）
# 应爻 = 世爻 + 3 (mod 6)
SHI_YING = {
    # 乾宫（世爻从初到上：1,2,3,4,5,3,2）
    (0, 0): (5, 2),   # 乾为天 - 本宫卦，世在上爻
    (0, 4): (0, 3),   # 天风姤 - 一世卦
    (0, 6): (1, 4),   # 天山遁 - 二世卦
    (0, 7): (2, 5),   # 天地否 - 三世卦
    (4, 7): (3, 0),   # 风地观 - 四世卦
    (6, 7): (4, 1),   # 山地剥 - 五世卦
    (2, 7): (3, 0),   # 火地晋 - 游魂卦
    (2, 0): (2, 5),   # 火天大有 - 归魂卦
    
    # 兑宫
    (1, 1): (5, 2),   # 兑为泽 - 本宫卦
    (1, 5): (0, 3),   # 泽水困 - 一世卦
    (1, 7): (1, 4),   # 泽地萃 - 二世卦
    (1, 6): (2, 5),   # 泽山咸 - 三世卦
    (5, 6): (3, 0),   # 水山蹇 - 四世卦
    (7, 6): (4, 1),   # 地山谦 - 五世卦
    (3, 6): (3, 0),   # 雷山小过 - 游魂卦
    (3, 1): (2, 5),   # 雷泽归妹 - 归魂卦
    
    # 离宫
    (2, 2): (5, 2),   # 离为火 - 本宫卦
    (2, 6): (0, 3),   # 火山旅 - 一世卦
    (2, 4): (1, 4),   # 火风鼎 - 二世卦
    (2, 5): (2, 5),   # 火水未济 - 三世卦
    (6, 5): (3, 0),   # 山水蒙 - 四世卦
    (4, 5): (4, 1),   # 风水涣 - 五世卦
    (0, 5): (3, 0),   # 天水讼 - 游魂卦
    (0, 2): (2, 5),   # 天火同人 - 归魂卦
    
    # 震宫
    (3, 3): (5, 2),   # 震为雷 - 本宫卦
    (3, 7): (0, 3),   # 雷地豫 - 一世卦
    (3, 5): (1, 4),   # 雷水解 - 二世卦
    (3, 4): (2, 5),   # 雷风恒 - 三世卦
    (7, 4): (3, 0),   # 地风升 - 四世卦
    (5, 4): (4, 1),   # 水风井 - 五世卦
    (1, 4): (3, 0),   # 泽风大过 - 游魂卦
    (1, 3): (2, 5),   # 泽雷随 - 归魂卦
    
    # 巽宫
    (4, 4): (5, 2),   # 巽为风 - 本宫卦
    (4, 0): (0, 3),   # 风天小畜 - 一世卦
    (4, 2): (1, 4),   # 风火家人 - 二世卦
    (4, 3): (2, 5),   # 风雷益 - 三世卦
    (0, 3): (3, 0),   # 天雷无妄 - 四世卦
    (2, 3): (4, 1),   # 火雷噬嗑 - 五世卦
    (6, 3): (3, 0),   # 山雷颐 - 游魂卦
    (6, 4): (2, 5),   # 山风蛊 - 归魂卦
    
    # 坎宫
    (5, 5): (5, 2),   # 坎为水 - 本宫卦
    (5, 1): (0, 3),   # 水泽节 - 一世卦
    (5, 3): (1, 4),   # 水雷屯 - 二世卦
    (5, 2): (2, 5),   # 水火既济 - 三世卦
    (1, 2): (3, 0),   # 泽火革 - 四世卦
    (3, 2): (4, 1),   # 雷火丰 - 五世卦
    (7, 2): (3, 0),   # 地火明夷 - 游魂卦
    (7, 5): (2, 5),   # 地水师 - 归魂卦
    
    # 艮宫
    (6, 6): (5, 2),   # 艮为山 - 本宫卦
    (6, 2): (0, 3),   # 山火贲 - 一世卦
    (6, 0): (1, 4),   # 山天大畜 - 二世卦
    (6, 1): (2, 5),   # 山泽损 - 三世卦
    (2, 1): (3, 0),   # 火泽睽 - 四世卦
    (0, 1): (4, 1),   # 天泽履 - 五世卦
    (4, 1): (3, 0),   # 风泽中孚 - 游魂卦
    (4, 6): (2, 5),   # 风山渐 - 归魂卦
    
    # 坤宫
    (7, 7): (5, 2),   # 坤为地 - 本宫卦
    (7, 3): (0, 3),   # 地雷复 - 一世卦
    (7, 1): (1, 4),   # 地泽临 - 二世卦
    (7, 0): (2, 5),   # 地天泰 - 三世卦
    (3, 0): (3, 0),   # 雷天大壮 - 四世卦
    (1, 0): (4, 1),   # 泽天夬 - 五世卦
    (5, 0): (3, 0),   # 水天需 - 游魂卦
    (5, 7): (2, 5),   # 水地比 - 归魂卦
}


def get_liu_shen(day_gan: str) -> list[str]:
    """
    计算六神（根据日干）
    
    Args:
        day_gan: 日干（甲、乙、丙...）
    
    Returns:
        六神列表（从初爻到上爻）
    """
    start_idx = DAY_GAN_LIU_SHEN.get(day_gan, 0)
    result = []
    for i in range(6):
        result.append(LIU_SHEN[(start_idx + i) % 6])
    return result


def get_shi_ying(gua_key: tuple[int, int]) -> tuple[int, int]:
    """
    获取世应位置
    
    Args:
        gua_key: 卦的键值（上卦，下卦）
    
    Returns:
        (世爻位置, 应爻位置)，位置0=初爻，5=上爻
    """
    if gua_key in SHI_YING:
        return SHI_YING[gua_key]
    else:
        # 默认世在三爻，应在上爻
        return (2, 5)


@dataclass
class DivinationData:
    """六爻占卜的统一数据类，按标准排盘流程顺序封装所有数据

    标准流程：1起卦 → 2本卦 → 3变卦 → 4纳甲 → 5世应 → 6六亲 → 7六神 → 8时间系统
    """
    # ========== 1. 起卦 ==========
    start_time: datetime.datetime   # 起卦时间
    yao_list: list[str]            # 六个爻象（"阳"/"阴"/"老阳"/"老阴"）
    bian_yao: list[int]            # 变爻位置列表

    # ========== 2. 本卦 ==========
    gua_key: tuple[int, int]       # 本卦键 (上卦索引, 下卦索引)

    # ========== 3. 变卦 ==========
    bian_yao_list: list[str]       # 变卦六个爻象
    bian_gua_key: tuple[int, int]  # 变卦键

    # ========== 4. 纳甲（天干+地支分配）==========
    # 本卦纳甲：每个爻位的天干、地支
    ben_tiangan_list: list[str]     # 本卦天干列表（6个位置）
    ben_dizhi_list: list[str]      # 本卦地支列表（6个位置）
    # 变卦纳甲
    bian_tiangan_list: list[str]   # 变卦天干列表（6个位置）
    bian_dizhi_list: list[str]    # 变卦地支列表（6个位置）

    # ========== 5. 世应 ==========
    shi_idx: int                   # 本卦世爻位置
    ying_idx: int                  # 本卦应爻位置
    bian_shi_idx: int              # 变卦世爻位置
    bian_ying_idx: int             # 变卦应爻位置

    # ========== 6. 六亲 ==========
    liuqin_list: list[str]         # 本卦六亲列表（6个位置）
    bian_liuqin_list: list[str]   # 变卦六亲列表（6个位置）
    fu_shen_list: list[str]        # 本卦伏神列表（6个位置，空字符串表示该位无伏神）
    bian_fu_shen_list: list[str]   # 变卦伏神列表（6个位置，空字符串表示该位无伏神）

    # ========== 7. 六神 ==========
    liu_shen_list: list[str]       # 六神列表（6个位置）

    # ========== 8. 时间系统 ==========
    lunar_date: str                # 农历日期（旧格式）
    lunar_date_with_hour: str      # 农历日期（新格式：丙午年三月十四日午时）
    year_gan_zhi: str             # 年柱
    month_gan_zhi: str            # 月柱
    day_gan_zhi: str              # 日柱
    hour_gan_zhi: str             # 时柱
    rikong: str                   # 日空（旬空）
    zodiac: str                   # 生肖
    prev_jieqi: str               # 上一个节气
    next_jieqi: str               # 下一个节气
    days_to_next: int             # 距离下一个节气天数
    is_manual_time: bool = False  # 是否手工指定时间（影响第一行显示）

    # ========== 神煞（依附于时间系统）==========
    yi_ma: str = ""               # 驿马地支
    tao_hua: str = ""             # 桃花地支
    ri_lu: str = ""               # 日禄地支
    gui_ren: list[str] = None     # 贵人地支列表


def _calc_najia(gua_key: tuple[int, int]) -> tuple[list[str], list[str]]:
    """纳甲：计算某卦六个爻位的天干和地支

    Returns:
        (tiangan_list, dizhi_list)，各含6个元素，索引0=初爻
    """
    tiangan_list = []
    dizhi_list = []
    upper_idx = gua_key[0]  # 上卦（外卦）
    lower_idx = gua_key[1]    # 下卦（内卦）
    for i in range(6):
        if i <= 2:  # 初爻、二爻、三爻：内卦
            tiangan_list.append(NA_JIA_TIANGAN[lower_idx][0])
            dizhi_list.append(NA_JIA[lower_idx]["内卦"][i])
        else:       # 四爻、五爻、上爻：外卦
            tiangan_list.append(NA_JIA_TIANGAN[upper_idx][1])
            dizhi_list.append(NA_JIA[upper_idx]["外卦"][i - 3])
    return tiangan_list, dizhi_list


def prepare_data(yao_list: list[str], start_time: datetime.datetime, is_manual_time: bool = False) -> DivinationData:
    """
    按标准六爻排盘流程，一次性计算所有数据。

    标准流程：
    1. 起卦  → 摇卦/输入，得到 yao_list（本函数在第2步之后调用，yao_list 已就绪）
    2. 本卦  → 由 yao_list 计算 gua_key
    3. 变卦  → 由 yao_list 推导变卦爻象和 bian_gua_key
    4. 纳甲  → 为本卦和变卦的每个爻位分配天干、地支
    5. 世应  → 计算本卦和变卦的世爻、应爻位置
    6. 六亲  → 依据卦宫五行，计算本卦和变卦的六亲；同时计算伏神
    7. 六神  → 依据日干，计算六神
    8. 时间系统 → 农历、节气、干支（年/月/日/时）、日空、生肖
    9. 神煞  → 驿马、桃花、日禄、贵人（依附于日干/日支）
    """
    # ========== 2. 本卦 ==========
    bian_yao = [i for i, y in enumerate(yao_list) if y in ("老阳", "老阴")]
    gua_key = get_gua_from_yao_list(yao_list)

    # ========== 3. 变卦 ==========
    bian_yao_list = get_changed_yao_list(yao_list)
    bian_gua_key = get_gua_from_yao_list(bian_yao_list)


    # ========== 4. 纳甲 ==========
    ben_tiangan_list, ben_dizhi_list = _calc_najia(gua_key)
    bian_tiangan_list, bian_dizhi_list = _calc_najia(bian_gua_key)

    # ========== 5. 世应 ==========
    shi_idx, ying_idx = get_shi_ying(gua_key)
    bian_shi_idx, bian_ying_idx = get_shi_ying(bian_gua_key)

    # ========== 6. 六亲 & 伏神 ==========
    # 本卦和变卦六亲都以本卦宫位五行为“我”
    ben_gong = GUA_DATA[gua_key][1]
    ben_gong_wuxing = GONG_WUXING[ben_gong]
    liuqin_list = calc_liuqin_list(ben_dizhi_list, ben_gong_wuxing)
    bian_liuqin_list = calc_liuqin_list(bian_dizhi_list, ben_gong_wuxing)

    # 伏神（本卦和变卦都计算）
    # 本卦和变卦的六亲都以本卦宫位五行为"我"，所以伏神也应使用本卦宫位来计算，以保持一致性
    fu_shen_list = get_fu_shen(gua_key)  # 本卦伏神，使用本卦宫位
    bian_fu_shen_list = get_fu_shen(bian_gua_key, ben_gong)  # 变卦伏神，使用本卦宫位（与变卦六亲一致）


    # ========== 7. 时间系统 & 六神 & 神煞 ==========
    # 先获取时间信息（已正确处理晚子时）
    lunar_info = get_lunar_info(start_time)
    prev_jieqi, next_jieqi, days_to_next = get_nearby_jieqi(start_time)
    
    # 从 lunar_info 中提取所需信息
    lunar_date = lunar_info["lunar_date"]
    lunar_date_with_hour = lunar_info["lunar_date_with_hour"]
    year_gan_zhi = lunar_info["year_gan_zhi"]
    month_gan_zhi = lunar_info["month_gan_zhi"]
    day_gan_zhi = lunar_info["day_gan_zhi"]
    day_gan = lunar_info["day_gan"]  # 日干（用于六神）
    day_zhi = lunar_info["day_zhi"]  # 日支（用于神煞）
    hour_gan_zhi = lunar_info["hour_gan_zhi"]  # 时柱
    zodiac = lunar_info["zodiac"]

    rikong = get_rikong(day_gan, day_zhi)

    
    # 计算六神（使用日干）
    liu_shen_list = get_liu_shen(day_gan)
    
    # 计算神煞（使用日干、日支）
    yi_ma = get_yi_ma(day_zhi)
    tao_hua = get_tao_hua(day_zhi)
    ri_lu = get_ri_lu(day_gan)
    gui_ren = get_gui_ren(day_gan)

    return DivinationData(
        # 1. 起卦
        start_time=start_time,
        yao_list=yao_list,
        bian_yao=bian_yao,
        # 2. 本卦
        gua_key=gua_key,
        # 3. 变卦
        bian_yao_list=bian_yao_list,
        bian_gua_key=bian_gua_key,
        # 4. 纳甲
        ben_tiangan_list=ben_tiangan_list,
        ben_dizhi_list=ben_dizhi_list,
        bian_tiangan_list=bian_tiangan_list,
        bian_dizhi_list=bian_dizhi_list,
        # 5. 世应
        shi_idx=shi_idx,
        ying_idx=ying_idx,
        bian_shi_idx=bian_shi_idx,
        bian_ying_idx=bian_ying_idx,
        # 6. 六亲 & 伏神
        liuqin_list=liuqin_list,
        bian_liuqin_list=bian_liuqin_list,
        fu_shen_list=fu_shen_list,
        bian_fu_shen_list=bian_fu_shen_list,
        # 7. 六神
        liu_shen_list=liu_shen_list,
        # 8. 时间系统
        lunar_date=lunar_date,
        lunar_date_with_hour=lunar_date_with_hour,  # 新格式：丙午年三月十四日午时
        year_gan_zhi=year_gan_zhi,
        month_gan_zhi=month_gan_zhi,
        day_gan_zhi=day_gan_zhi,
        hour_gan_zhi=hour_gan_zhi,
        rikong=rikong,
        zodiac=zodiac,
        prev_jieqi=prev_jieqi,
        next_jieqi=next_jieqi,
        days_to_next=days_to_next,
        is_manual_time=is_manual_time,
        # 9. 神煞
        yi_ma=yi_ma,
        tao_hua=tao_hua,
        ri_lu=ri_lu,
        gui_ren=gui_ren,
    )


def get_dizhi(gua_index: int, yao_position: int) -> str:
    """
    获取指定卦和爻位置的地支
    
    Args:
        gua_index: 八卦索引（0-7）
        yao_position: 爻位置（0=初爻, 1=二爻, 2=三爻, 3=四爻, 4=五爻, 5=上爻）
    
    Returns:
        地支名称（子、丑、寅、卯等）
    """
    if yao_position <= 2:  # 初爻、二爻、三爻（内卦）
        return NA_JIA[gua_index]["内卦"][yao_position]
    else:  # 四爻、五爻、上爻（外卦）
        return NA_JIA[gua_index]["外卦"][yao_position - 3]











def throw_coin() -> str:
    """
    抛铜钱：生成3个随机数(0或1)
    根据规则返回爻的类型
    返回: "老阳"、"老阴"、"阳"、"阴"
    """
    # 生成3个随机数
    results = [random.randint(0, 1) for _ in range(3)]
    
    # 统计结果
    total = sum(results)
    
    # 根据规则返回爻
    # 111(3) = 老阳, 000(0) = 老阴, 110(2)/101(2)/011(2) = 阳, 100(1)/010(1)/001(1) = 阴
    if total == 3:  # 111
        return "老阳"
    elif total == 0:  # 000
        return "老阴"
    elif total == 2:  # 110, 101, 011
        return "阳"
    else:  # total == 1: 100, 010, 001
        return "阴"





def get_yao_value(yao: str) -> int:
    """将爻转换为数值：阳=1，阴=0"""
    if yao not in YAO_SYMBOLS:
        raise ValueError(f"无效爻象: {yao!r}，必须是 {', '.join(YAO_SYMBOLS)}")
    return 1 if yao in ("阳", "老阳") else 0


def _validate_yao_list(yao_list: list[str]) -> None:
    """校验六爻列表长度和爻象取值。"""
    if len(yao_list) != 6:
        raise ValueError(f"爻列表长度必须为 6，当前为 {len(yao_list)}")

    invalid = [yao for yao in yao_list if yao not in YAO_SYMBOLS]
    if invalid:
        raise ValueError(f"爻列表包含无效爻象: {invalid}，允许值: {list(YAO_SYMBOLS)}")


def get_changed_yao_list(yao_list: list[str]) -> list[str]:
    """由本卦爻象推导变卦爻象：老阳变阴，老阴变阳。"""
    _validate_yao_list(yao_list)
    change_map = {"老阳": "阴", "老阴": "阳"}
    return [change_map.get(yao, yao) for yao in yao_list]


def get_gua_from_yao_list(yao_list: list[str]) -> tuple[int, int]:
    """
    从6个爻（从下到上）计算上下卦
    下卦：第1-3爻（初爻、二爻、三爻）
    上卦：第4-6爻（四爻、五爻、上爻）
    
    八卦编码规则（从下到上）：
    初爻(最下) → 2^0位（最右）
    二爻 → 2^1位（中间）
    三爻(最上) → 2^2位（最左）
    """
    _validate_yao_list(yao_list)

    # 下卦（初爻、二爻、三爻）→ 从下到上排列
    xia_encoding = (get_yao_value(yao_list[2]) << 2) + (get_yao_value(yao_list[1]) << 1) + get_yao_value(yao_list[0])
    
    # 上卦（四爻、五爻、上爻）→ 从下到上排列
    shang_encoding = (get_yao_value(yao_list[5]) << 2) + (get_yao_value(yao_list[4]) << 1) + get_yao_value(yao_list[3])
    
    # 将编码值转换为 BA_GUA_NAMES 的索引
    xia_gua = ENCODING_TO_IDX[xia_encoding]
    shang_gua = ENCODING_TO_IDX[shang_encoding]
    
    return (shang_gua, xia_gua)



def draw_gua(yao_list: list[str]):
    """绘制卦象（从上到下显示）"""
    print("\n卦象图示（从上到下，上爻到初爻）：")
    print("=" * 40)
    
    # 爻位名称
    yao_positions = ["上爻", "五爻", "四爻", "三爻", "二爻", "初爻"]
    
    # 从上到下显示（第6爻到第1爻）
    for i in range(5, -1, -1):
        yao = yao_list[i]
        symbol = YAO_SYMBOLS[yao]
        position = yao_positions[5 - i]
        print(f"  {position}: {symbol}  ({yao})")
    
    print("=" * 40)


def format_gua_side_by_side(yao_list: list[str], bian_yao_list: list[str], bian_yao_positions: list[int]) -> str:
    """格式化本卦和变卦并排显示
    
    Args:
        yao_list: 本卦爻列表
        bian_yao_list: 变卦爻列表
        bian_yao_positions: 变爻位置列表（索引）
    
    Returns:
        格式化后的字符串
    """
    lines = []
    yao_positions = ["上爻", "五爻", "四爻", "三爻", "二爻", "初爻"]
    
    # 从上到下显示（第6爻到第1爻）
    for i in range(5, -1, -1):
        yao_symbol = YAO_SYMBOLS[yao_list[i]]
        bian_symbol = YAO_SYMBOLS[bian_yao_list[i]]
        yao_pos = yao_positions[5 - i]
        
        # 判断是否为变爻
        is_bian = (i in bian_yao_positions)
        
        if is_bian:
            # 变爻，加箭头
            line = f"  {yao_symbol}  ({yao_pos})   ->     {bian_symbol}  ({yao_pos})"
        else:
            # 非变爻，用空格对齐
            line = f"  {yao_symbol}  ({yao_pos})           {bian_symbol}  ({yao_pos})"
        
        lines.append(line)
    
    return "\n".join(lines)


def _get_default_output_dir() -> str:
    """获取默认输出目录：脚本运行时为源码目录，打包后为 exe 所在目录。"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def _make_result_filepath(start_time: datetime.datetime, output_dir: str | None = None) -> str:
    """生成不覆盖已有文件的 Markdown 输出路径。"""
    target_dir = os.path.abspath(output_dir or _get_default_output_dir())
    os.makedirs(target_dir, exist_ok=True)

    base_filename = start_time.strftime("%Y%m%d_%H%M") + ".md"
    filename = os.path.join(target_dir, base_filename)
    counter = 1
    while os.path.exists(filename):
        name, ext = os.path.splitext(base_filename)
        filename = os.path.join(target_dir, f"{name}_{counter}{ext}")
        counter += 1
    return filename


def render_markdown(data: DivinationData) -> str:
    """将排盘数据渲染为 Markdown 文本，不写文件。"""
    st = data.start_time

    gua_info = GUA_DATA[data.gua_key]
    gua_type = gua_info[4]
    type_str = f"（{gua_type}）" if gua_type else ""
    ben_title = f"{gua_info[1]}: {gua_info[0]}{type_str}"

    bian_info = GUA_DATA[data.bian_gua_key]
    bian_type = bian_info[4]
    type_str = f"（{bian_type}）" if bian_type else ""
    bian_title = f"{bian_info[1]}: {bian_info[0]}{type_str}"

    def disp_width(s: str) -> int:
        width = 0
        for c in s:
            cp = ord(c)
            if (cp >= 0x1100 and cp <= 0x115F) or (cp >= 0x2E80 and cp <= 0x9FFF) or \
               (cp >= 0xA000 and cp <= 0xA4CF) or (cp >= 0xAC00 and cp <= 0xD7AF) or \
               (cp >= 0xF900 and cp <= 0xFAFF) or (cp >= 0xFE10 and cp <= 0xFE1F) or \
               (cp >= 0xFE30 and cp <= 0xFE6F) or (cp >= 0xFF00 and cp <= 0xFF60) or \
               (cp >= 0xFFE0 and cp <= 0xFFE6) or (cp >= 0x20000 and cp <= 0x2FFFD) or \
               (cp >= 0x30000 and cp <= 0x3FFFD):
                width += 2
            else:
                width += 1
        return width

    def ljust_dw(s: str, target: int) -> str:
        dw = disp_width(s)
        return s + " " * max(0, target - dw)

    time_label = "手工排盘" if data.is_manual_time else "电脑自动"
    # 拼接神煞行
    shen_sha_parts = []
    if data.yi_ma:
        shen_sha_parts.append(f"驿马－{data.yi_ma}")
    if data.tao_hua:
        shen_sha_parts.append(f"桃花－{data.tao_hua}")
    if data.ri_lu:
        shen_sha_parts.append(f"日禄－{data.ri_lu}")
    if data.gui_ren:
        gui_ren_str = "，".join(data.gui_ren)
        shen_sha_parts.append(f"贵人－{gui_ren_str}")
    shen_sha_line = "　".join(shen_sha_parts) if shen_sha_parts else ""

    lines = [
        f"公历起卦时间: {st.year}年{st.month:02d}月{st.day:02d}日{st.hour:02d}时{st.minute:02d}分 （{time_label}）  ",
        f"农历：{data.lunar_date_with_hour}  ",
        f"干支: {data.year_gan_zhi}{data.month_gan_zhi}{data.day_gan_zhi}{data.hour_gan_zhi}时  （日空: {data.rikong}） 属{data.zodiac}  ",
        f"节气: {data.prev_jieqi}、{data.next_jieqi}（还有{data.days_to_next}天）  "
    ]
    if shen_sha_line:
        lines.extend([f"神煞：{shen_sha_line}  ", ""])
    lines.extend([
        f"本卦: {ben_title}",
        f"变卦: {bian_title}",
        "",
        "```text",
        "六神   伏神        本卦                             变卦",
        "--------------------------------------------------------------",
    ])

    shen_sha_info = {"驿马": [], "桃花": [], "日禄": [], "贵人": []}
    yao_positions = ["初爻", "二爻", "三爻", "四爻", "五爻", "上爻"]

    for idx in range(5, -1, -1):
        liu_shen = data.liu_shen_list[idx]

        ben_tiangan = data.ben_tiangan_list[idx]
        ben_dizhi = data.ben_dizhi_list[idx]
        ben_liuqin = data.liuqin_list[idx]
        ben_wuxing = DIZHI_WUXING[ben_dizhi]
        ben_text = f"{ben_liuqin}{ben_tiangan}{ben_dizhi}{ben_wuxing}"
        ben_symbol = YAO_SYMBOLS[data.yao_list[idx]]

        bian_tiangan = data.bian_tiangan_list[idx]
        bian_dizhi = data.bian_dizhi_list[idx]
        bian_liuqin = data.bian_liuqin_list[idx]
        bian_wuxing = DIZHI_WUXING[bian_dizhi]
        bian_text = f"{bian_liuqin}{bian_tiangan}{bian_dizhi}{bian_wuxing}"
        bian_symbol = YAO_SYMBOLS[data.bian_yao_list[idx]]

        ben_marker = "世" if idx == data.shi_idx else ("应" if idx == data.ying_idx else "")
        bian_marker = "世" if idx == data.bian_shi_idx else ("应" if idx == data.bian_ying_idx else "")

        if ben_dizhi == data.yi_ma:
            shen_sha_info["驿马"].append(yao_positions[idx])
        if ben_dizhi == data.tao_hua:
            shen_sha_info["桃花"].append(yao_positions[idx])
        if ben_dizhi == data.ri_lu:
            shen_sha_info["日禄"].append(yao_positions[idx])
        if ben_dizhi in data.gui_ren:
            shen_sha_info["贵人"].append(yao_positions[idx])

        current_fu_shen = data.fu_shen_list[idx]
        fu_padding = ljust_dw(current_fu_shen, 12)
        if current_fu_shen:
            fu_padding += " "

        lines.append(
            ljust_dw(liu_shen, 4) + "   "
            + fu_padding
            + ljust_dw(ben_text, 16) + " " + ljust_dw(ben_symbol, 10) + " "
            + ljust_dw(ben_marker, 2)
            + "  " + ljust_dw(bian_text, 16) + " " + ljust_dw(bian_symbol, 10) + " " + ljust_dw(bian_marker, 2)
        )

    lines.extend(["```", ""])

    bian_fu_items = [
        f"{fu_shen} 在{yao_positions[idx]}"
        for idx, fu_shen in enumerate(data.bian_fu_shen_list)
        if fu_shen
    ]
    if bian_fu_items:
        lines.extend([f"变卦伏神：  {' '.join(bian_fu_items)}", ""])

    # 旧的末尾神煞拼接逻辑（显示神煞所在爻位）
    old_shen_sha_line = "".join(
        f"{name}: {', '.join(positions)}  "
        for name, positions in shen_sha_info.items()
        if positions
    )
    lines.extend([old_shen_sha_line, "", f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
    return "\n".join(lines) + "\n"


def save_result(data: DivinationData, output_dir: str | None = None) -> str:
    """将准备好的数据写入 Markdown 文件，不做任何计算。"""
    filename = _make_result_filepath(data.start_time, output_dir)
    with open(filename, "w", encoding="utf-8", newline="\n") as f:
        f.write(render_markdown(data))

    print(f"\n[OK] 结果已保存到: {filename}")
    return filename



def liuyao_divination(
    save_to_file: bool = True,
    yao_list: list[str] | None = None,
    output_dir: str | None = None,
    start_time: datetime.datetime | None = None,
) -> str | None:
    """六爻占卜主程序（自动模式）

    Args:
        save_to_file: 是否保存结果到Markdown文件
        yao_list: 预定义的爻列表（用于测试，为None时自动摇卦）
        output_dir: Markdown 输出目录，None 时使用脚本/exe 所在目录
        start_time: 指定起卦时间，None 时使用当前时间
    """

    # 记录起卦时间
    is_manual = start_time is not None
    if start_time is None:
        start_time = datetime.datetime.now()

    print("\n" + "=" * 60)
    print("           六 爻 占 卜 系 统")
    print("=" * 60)
    print(f"\n起卦时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

    # 获取爻列表（摇卦或预定义）
    if yao_list is not None:
        print("\n使用预定义爻象（测试模式）\n")
        for i, yao in enumerate(yao_list):
            yao_pos = ["初爻", "二爻", "三爻", "四爻", "五爻", "上爻"][i]
            print(f"  第 {i+1} 爻 ({yao_pos}): {yao} {YAO_SYMBOLS[yao]}")
    else:
        print("\n开始摇卦...（共摇6次，从下到上）\n")
        yao_list = []
        for i in range(6):
            yao = throw_coin()
            yao_list.append(yao)
            yao_pos = ["初爻", "二爻", "三爻", "四爻", "五爻", "上爻"][i]
            print(f"  第 {i+1} 爻 ({yao_pos}): {yao} {YAO_SYMBOLS[yao]}")

    # 绘制卦象
    draw_gua(yao_list)

    # 一次性计算所有数据（不再重复计算）
    data = prepare_data(yao_list, start_time, is_manual_time=is_manual)

    # ---- 终端展示（从 data 读取，不再重复计算）----
    yao_positions = ["初爻", "二爻", "三爻", "四爻", "五爻", "上爻"]

    # 本卦上下卦名
    print(f"\n上卦: {BA_GUA_NAMES[data.gua_key[0]]}")
    print(f"下卦: {BA_GUA_NAMES[data.gua_key[1]]}")

    # 六亲（直接使用预计算的纳甲数据）
    print(f"\n【六亲】")
    for i, liuqin in enumerate(data.liuqin_list):
        dizhi = data.ben_dizhi_list[i]
        print(f"  {yao_positions[i]}: {YAO_SYMBOLS[data.yao_list[i]]}  {dizhi}({DIZHI_WUXING[dizhi]})  {liuqin}")

    # 伏神
    fu_texts = [s for s in data.fu_shen_list if s]
    if fu_texts:
        print(f"\n【伏神】")
        for s in fu_texts:
            print(f"  {s}")

    # 本卦信息
    if data.gua_key in GUA_DATA:
        gua_info = GUA_DATA[data.gua_key]
        print(f"\n【本卦】{gua_info[0]}")
        print(f"  宫位: {gua_info[1]}")
        print(f"  阴阳: {gua_info[2]}")
        print(f"  五行: {gua_info[3]}")
    else:
        print(f"\n【本卦】上{BA_GUA_NAMES[data.gua_key[0]]}下{BA_GUA_NAMES[data.gua_key[1]]}")

    # 变爻信息 & 变卦
    if data.bian_yao:
        print(f"\n【变爻】共 {len(data.bian_yao)} 个")
        for idx in data.bian_yao:
            yao_pos = yao_positions[idx]
            print(f"  第 {idx+1} 爻（{yao_pos}）: {data.yao_list[idx]} → 变")

        print("\n【变卦】")
        if data.bian_gua_key in GUA_DATA:
            bian_info = GUA_DATA[data.bian_gua_key]
            print(f"  {bian_info[0]} ({bian_info[1]}，{bian_info[2]}，{bian_info[3]})")
        else:
            print(f"  上{BA_GUA_NAMES[data.bian_gua_key[0]]}下{BA_GUA_NAMES[data.bian_gua_key[1]]}")
    else:
        print("\n【变爻】无变爻（静卦）")

    # 保存结果到Markdown文件（传入 data，不再重复计算）
    if save_to_file:
        filename = save_result(data, output_dir=output_dir)
        return filename


    print("\n" + "=" * 60)
    return None



if __name__ == "__main__":
    import sys

    specified_time = None
    yao_list = None

    # 参数1：时间（12位数字 YYYYMMDDHHMM）
    if len(sys.argv) > 1:
        s = sys.argv[1]
        if len(s) == 12 and s.isdigit():
            specified_time = datetime.datetime(
                int(s[:4]), int(s[4:6]), int(s[6:8]),
                int(s[8:10]), int(s[10:12])
            )
        else:
            print(f"[错误] 时间格式错误，请用12位数字: YYYYMMDDHHMM，如 202512191800")
            sys.exit(1)

    # 参数2：爻编码（6位数字，从初爻到上爻，1=阴 2=阳 3=老阳 0=老阴）
    if len(sys.argv) > 2:
        s = sys.argv[2]
        if len(s) == 6 and all(c in "0123" for c in s):
            yao_map = {"0": "老阴", "1": "阴", "2": "阳", "3": "老阳"}
            yao_list = [yao_map[c] for c in s]
        else:
            print(f"[错误] 爻编码格式错误，请用6位0123数字，如 121212（1=阴 2=阳 3=老阳 0=老阴）")
            sys.exit(1)

    print("\n六爻占卜系统")
    print("=" * 60)

    filename = liuyao_divination(save_to_file=True, yao_list=yao_list, start_time=specified_time)

    if filename:
        print(f"\n[完成] 卦象已保存到文件: {filename}")
        print("\n感谢使用六爻占卜系统，祝好！")
    else:
        print("\n感谢使用六爻占卜系统，祝好！")
