#!/usr/bin/env python3
"""
四件套结算公式：Clear / Surprise / Performance / Streak
修改【参数区】后直接运行，同时输出普通关和奖励关结果。
"""

import math

# ============================================================
#                  【参数区】只改这里
# ============================================================

# 通关与收集
w     = 1           # 是否通关（1=通关, 0=失败）---------------------------------修改
eta_b = 1.0         # 基础掉落收集率 [0,1]（v1 固定 1）
eta_s = 1.0         # 惊喜掉落收集率 [0,1]（v1 固定 1）

# 奖励上限
R_cap =27078        # 本局奖励上限（来自公式三） ---------------------------------修改

# 四件套比例
beta   = 0.60       # 基础体验池占比
beta_c = 0.80       # 基础池里 Clear 的占比
beta_x = 0.40       # 非基础池里额外惊喜占比
gamma  = 0.70       # 技能池里表现的占比

# 惊喜命中
z =0            # 额外惊喜命中（0=未命中, 1=命中）    ---------------------------------修改

# 表现与连胜
P   = 0.5    # 表现分 [0,1]---------------------------------修改
tau =1.0000 # 连胜归一化（来自 calc_intermediate.py）            ---------------------------------修改       

# 惊喜命中概率（用于展示，z 由上面直接指定 ）
p_normal = 0.15
p_reward = 0.8000

# ============================================================
#                  计算逻辑（无需修改）
# ============================================================

def calc_four_piece(w, eta_b, eta_s, R_cap, beta, beta_c, beta_x, gamma, z, P, tau):
    clear      = w * eta_b * beta * beta_c * R_cap
    surprise   = w * eta_s * (beta * (1 - beta_c) + z * beta_x * (1 - beta)) * R_cap
    perf       = w * gamma * (1 - beta) * (1 - z * beta_x) * R_cap * P
    streak     = w * (1 - gamma) * (1 - beta) * (1 - z * beta_x) * R_cap * tau

    clear_t    = math.ceil(clear)
    surprise_t = math.ceil(surprise)
    perf_t     = math.ceil(perf)
    streak_t   = math.ceil(streak)
    total_t    = clear_t + surprise_t + perf_t + streak_t

    return {
        "clear_raw":    clear,
        "surprise_raw": surprise,
        "perf_raw":     perf,
        "streak_raw":   streak,
        "clear":        clear_t,
        "surprise":     surprise_t,
        "perf":         perf_t,
        "streak":       streak_t,
        "total":        total_t,
    }


def print_block(tag, z_val, p_l, d):
    print(f"\n  ── {tag}（z={z_val}, p^(l)={p_l:.2f}）──")
    print(f"  Clear        = {d['clear']:>8,} token")
    print(f"  Surprise     = {d['surprise']:>8,} token")
    print(f"  Performance  = {d['perf']:>8,} token")
    print(f"  Streak       = {d['streak']:>8,} token")
    print(f"  ★ Total      = {d['total']:>8,} token")


def print_surprise_detail(tag, z_val):
    # Surprise = w * eta_s * ( beta*(1-beta_c) + z*beta_x*(1-beta) ) * R_cap
    part_a = beta * (1 - beta_c)
    part_b = z_val * beta_x * (1 - beta)
    bracket = part_a + part_b
    raw = w * eta_s * bracket * R_cap
    result = math.ceil(raw)

    print(f"\n  [{tag}] Surprise 详细代入")
    print("  Surprise = w * eta_s * ( beta*(1-beta_c) + z*beta_x*(1-beta) ) * R_cap")
    print(f"           = {w} * {eta_s} * ( {beta}*(1-{beta_c}) + {z_val}*{beta_x}*(1-{beta}) ) * {R_cap}")
    print(f"           = {w} * {eta_s} * ( {part_a:.4f} + {part_b:.4f} ) * {R_cap}")
    print(f"           = {w} * {eta_s} * {bracket:.4f} * {R_cap}")
    print(f"           = {raw:.4f}")
    print(f"  ceil(Surprise) = {result}")


def print_clear_detail(tag):
    # Clear = w * eta_b * beta * beta_c * R_cap
    raw = w * eta_b * beta * beta_c * R_cap
    result = math.ceil(raw)
    print(f"\n  [{tag}] Clear 详细代入")
    print("  Clear = w * eta_b * beta * beta_c * R_cap")
    print(f"        = {w} * {eta_b} * {beta} * {beta_c} * {R_cap}")
    print(f"        = {raw:.4f}")
    print(f"  ceil(Clear) = {result}")


def print_performance_detail(tag, z_val):
    # Performance = w * gamma * (1-beta) * (1-z*beta_x) * R_cap * P
    part_a = (1 - beta)
    part_b = (1 - z_val * beta_x)
    raw = w * gamma * part_a * part_b * R_cap * P
    result = math.ceil(raw)
    print(f"\n  [{tag}] Performance 详细代入")
    print("  Performance = w * gamma * (1-beta) * (1-z*beta_x) * R_cap * P")
    print(f"              = {w} * {gamma} * (1-{beta}) * (1-{z_val}*{beta_x}) * {R_cap} * {P}")
    print(f"              = {w} * {gamma} * {part_a:.4f} * {part_b:.4f} * {R_cap} * {P}")
    print(f"              = {raw:.4f}")
    print(f"  ceil(Performance) = {result}")


def print_streak_detail(tag, z_val):
    # Streak = w * (1-gamma) * (1-beta) * (1-z*beta_x) * R_cap * tau
    part_a = (1 - gamma)
    part_b = (1 - beta)
    part_c = (1 - z_val * beta_x)
    raw = w * part_a * part_b * part_c * R_cap * tau
    result = math.ceil(raw)
    print(f"\n  [{tag}] Streak 详细代入")
    print("  Streak = w * (1-gamma) * (1-beta) * (1-z*beta_x) * R_cap * tau")
    print(f"         = {w} * (1-{gamma}) * (1-{beta}) * (1-{z_val}*{beta_x}) * {R_cap} * {tau}")
    print(f"         = {w} * {part_a:.4f} * {part_b:.4f} * {part_c:.4f} * {R_cap} * {tau}")
    print(f"         = {raw:.4f}")
    print(f"  ceil(Streak) = {result}")


def print_total_detail(tag, d):
    print(f"\n  [{tag}] Total 详细代入")
    print("  Total = Clear + Surprise + Performance + Streak")
    print(f"        = {d['clear']} + {d['surprise']} + {d['perf']} + {d['streak']}")
    print(f"        = {d['total']}")


# ============================================================
#                       执行 & 输出
# ============================================================

if __name__ == "__main__":
    # 普通关：z 由参数区指定，p^(l) = p_normal
    d_normal = calc_four_piece(w, eta_b, eta_s, R_cap, beta, beta_c, beta_x, gamma, z, P, tau)

    # 奖励关：z=1（命中惊喜，展示最大差异），p^(l) = p_reward
    d_reward = calc_four_piece(w, eta_b, eta_s, R_cap, beta, beta_c, beta_x, gamma, 1, P, tau)

    print("=" * 60)
    print("     四件套结算公式 ── 双关卡对比")
    print("=" * 60)

    print(f"\n  【输入参数】")
    print(f"  w       = {w}        eta_b = {eta_b}    eta_s = {eta_s}")
    print(f"  R_cap   = {R_cap:>8,}  beta  = {beta}    beta_c = {beta_c}")
    print(f"  beta_x  = {beta_x}      gamma = {gamma}")
    print(f"  P       = {P}        tau   = {tau}")
    print(f"  z(普通) = {z}        z(奖励) = 1")

    print_block("普通关 (NORMAL, z=0 未命中惊喜)", z, p_normal, d_normal)
    print_block("奖励关 (REWARD, z=1 命中惊喜)",   1, p_reward, d_reward)
    print_clear_detail("普通关")
    print_surprise_detail("普通关", z)
    print_performance_detail("普通关", z)
    print_streak_detail("普通关", z)
    print_total_detail("普通关", d_normal)

    print_clear_detail("奖励关")
    print_surprise_detail("奖励关", 1)
    print_performance_detail("奖励关", 1)
    print_streak_detail("奖励关", 1)
    print_total_detail("奖励关", d_reward)

    # 对比
    diff = d_reward["total"] - d_normal["total"]
    if d_normal["total"] > 0:
        pct_str = f"{diff / d_normal['total'] * 100:+.1f}%"
    else:
        pct_str = "N/A"

    print(f"\n  {'─'*52}")
    print(f"  对比：奖励关比普通关多发 {diff:+,} token ({pct_str})")
    print(f"  两种情况 Total 均 <= R_cap({R_cap:,})：",
          "✓" if d_normal["total"] <= R_cap and d_reward["total"] <= R_cap else "✗")
    print("=" * 60)
