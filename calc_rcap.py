#!/usr/bin/env python3
"""
公式三：单局奖励上限（Envelope 公式）
同时计算普通关和奖励关，修改【参数区】后直接运行。
"""



 
import math

# ============================================================
#                  【参数区】只改这里
# ============================================================

K     = 50_000      # 预算释放尺度常数
R_min = 2_000       # 基础最低奖励
R_max = 20_000      # 基础最高奖励
rho   = 0.25        # 随机带宽
B_t   = 1953125    # 当前预算池余额                     ------------修改
u     = 0.215051422547055 # 本局随机数 [0, 1]      -------------修改

# 奖励关倍率
REWARD_MIN_MULT = 1.3
REWARD_MAX_MULT = 1.6

# ============================================================
#                  计算逻辑（无需修改）
# ============================================================

def clip(x, lo, hi):
    return max(lo, min(x, hi))


def calc(B_t, K, R_min, R_max, rho, u, level_type):
    if level_type == "reward":
        r_min_l = REWARD_MIN_MULT * R_min
        r_max_l = REWARD_MAX_MULT * R_max
    else:
        r_min_l = R_min
        r_max_l = R_max

    q         = B_t / (B_t + K)
    rho_term  = rho * (2 * u - 1)
    inner     = q + rho_term
    raw       = r_min_l + (r_max_l - r_min_l) * inner
    clipped     = clip(raw, r_min_l, r_max_l)
    min_bt_clip = min(B_t, clipped)
    R_cap       = math.ceil(min_bt_clip)

    return {
        "level_type":   level_type,
        "B_t":          B_t,
        "K":            K,
        "R_min":        R_min,
        "R_max":        R_max,
        "rho":          rho,
        "u":            u,
        "r_min_l":      r_min_l,
        "r_max_l":      r_max_l,
        "q":            q,
        "rho_term":     rho_term,
        "inner":        inner,
        "raw":          raw,
        "clipped":      clipped,
        "min_bt_clip":  min_bt_clip,
        "R_cap":        R_cap,
    }


def print_detail(tag, d):
    B_t, K = d["B_t"], d["K"]
    rho, u = d["rho"], d["u"]
    span = d["r_max_l"] - d["r_min_l"]

    print(f"\n  ── {tag} ──")
    print("  【符号公式】")
    print("  R_cap = ⌈ min(")
    print("    B_t,")
    print("    clip(")
    print("      R_min^(l) + (R_max^(l) - R_min^(l)) * ( q(B_t) + rho * (2u - 1) ),")
    print("      R_min^(l),")
    print("      R_max^(l)")
    print("    )")
    print("  ) ⌉")
    print("  （⌈·⌉ 为向上取整；token 为整数）")

    print("\n  【关卡上下界】")
    if tag.startswith("奖励"):
        print(f"    R_min^(l) = {REWARD_MIN_MULT} × R_min = {d['r_min_l']:,.2f}")
        print(f"    R_max^(l) = {REWARD_MAX_MULT} × R_max = {d['r_max_l']:,.2f}")
    else:
        print(f"    R_min^(l) = R_min = {d['r_min_l']:,.2f}")
        print(f"    R_max^(l) = R_max = {d['r_max_l']:,.2f}")

    print("\n  【分步代入】")
    print(f"    ① q(B_t) = B_t / (B_t + K)")
    print(f"             = {B_t:,} / ({B_t:,} + {K:,})")
    print(f"             = {B_t:,} / {B_t + K:,}")
    print(f"             = {d['q']:.10f}")

    print(f"\n    ② ρ(2u - 1) = {rho} × (2×{u:.10f} - 1)")
    print(f"               = {rho} × {2 * u - 1:.10f}")
    print(f"               = {d['rho_term']:.10f}")

    print(f"\n    ③ 插值系数 = q(B_t) + ρ(2u-1) = {d['q']:.10f} + {d['rho_term']:.10f} = {d['inner']:.10f}")

    print(f"\n    ④ raw = R_min^(l) + (R_max^(l) - R_min^(l)) × (③ 插值系数)")
    print(f"           = {d['r_min_l']:,.2f} + {span:,.2f} × {d['inner']:.10f}")
    print(f"           = {d['r_min_l']:,.2f} + {span * d['inner']:,.6f}")
    print(f"           = {d['raw']:,.6f}")

    print(f"\n    ⑤ clip(raw, R_min^(l), R_max^(l)) = clip({d['raw']:,.6f}, {d['r_min_l']:,.2f}, {d['r_max_l']:,.2f})")
    print(f"           = {d['clipped']:,.2f}")

    print(f"\n    ⑥ R_cap = ⌈min(B_t, ⑤)⌉ = ⌈min({B_t:,}, {d['clipped']:,.2f})⌉ = ⌈{d['min_bt_clip']:,.2f}⌉ = {d['R_cap']:,}")

    print(f"\n  ★ 本关 R_cap = {d['R_cap']:,} token")


# ============================================================
#                       执行 & 输出
# ============================================================

if __name__ == "__main__":
    normal = calc(B_t, K, R_min, R_max, rho, u, "normal")
    reward = calc(B_t, K, R_min, R_max, rho, u, "reward")

    print("=" * 58)
    print("    公式三：单局奖励上限（Envelope）── 双关卡对比")
    print("=" * 58)
    print(f"\n  【输入参数】")
    print(f"  K             = {K:>12,}")
    print(f"  R_min         = {R_min:>12,}")
    print(f"  R_max         = {R_max:>12,}")
    print(f"  rho           = {rho:>12.4f}")
    print(f"  B_t           = {B_t:>12,}")
    print(f"  u             = {u:>12.4f}")

    print_detail("普通关 (normal)", normal)
    print_detail("奖励关 (reward)", reward)

    diff = reward["R_cap"] - normal["R_cap"]
    if normal["R_cap"] > 0:
        pct = diff / normal["R_cap"] * 100
        pct_str = f"{pct:+.1f}%"
    else:
        pct_str = "N/A"

    print(f"\n  {'─' * 50}")
    print(f"  对比：奖励关比普通关多 {diff:+,} token ({pct_str})")
    print("=" * 58)
