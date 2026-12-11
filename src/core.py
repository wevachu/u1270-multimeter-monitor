"""纯函数模块（无 tkinter / serial 依赖），便于单元测试。

从 ``U1270_Monitor.py`` 拆出安全色分级逻辑，行为与原实现保持一致：
返回 -1=不上色, 0=正常(绿), 1=注意(黄), 2=危险(红), 3=超限(深红)。
"""

# ISO 3864-4 / IEC 60073 安全色
SAFE_GREEN = "#31865C"   # RAL 6032 正常/安全
SAFE_YELLOW = "#F3AD1E"  # RAL 1003 警告
SAFE_RED = "#9E3C3C"     # RAL 3001 危险
SAFE_CRIT = "#7A1A1A"    # 危险加深（超出 CAT IV）

SAFETY_TEXT = {
    0: "",        # 正常
    1: "  ⚠",     # 注意
    2: "  ⛔",     # 危险
    3: "  ⛔",     # 超限
}


def safety_level(v, key):
    """返回 -1=不上色, 0=正常(绿), 1=注意(黄), 2=危险(红), 3=超限(深红)"""
    a = abs(v)
    if key in ("DCV", "ACV"):
        if a > 600: return 3     # 超出 CAT IV 600V
        if a > 100: return 2
        if a > 48:  return 1
        return -1                # 电压正常不染绿，避免整屏绿
    if key == "CONT":
        return 0 if a < 25 else -1
    if key == "RES":
        return 0 if a < 1 else -1
    if key == "DIOD":
        if v < 0: return -1          # 反偏：不染绿，仅标注「反偏」
        if 0.1 <= a <= 0.9: return 0
        if 0.9 < a <= 1.5:  return 1
        return -1
    if key == "TEMP":
        if a > 70: return 3      # 立即烫伤
        if a > 60: return 2      # 约 1 秒烫伤
        if a > 45: return 1      # 长时间接触不适
        return -1
    return -1


def safety_color(level):
    return {0: SAFE_GREEN, 1: SAFE_YELLOW, 2: SAFE_RED, 3: SAFE_CRIT}.get(level)
