#!/usr/bin/env python3
"""
四件套中间变量计算：连胜归一化 τ、奖励关标记 I_reward、惊喜命中概率 p^(l)
修改【参数区】后直接运行，同时输出普通关和奖励关结果。
"""

# ============================================================
#                  【参数区】只改这里
# ============================================================

# 公式一：连胜归一化
streak_before = 6   # 开局前连胜数---------------------------------修改
S_max         = 5       # 连胜归一化上限

# 公式三：惊喜命中概率
p_normal = 0.15         # 普通关额外惊喜命中率
p_reward = 0.60         # 奖励关额外惊喜命中率


def calc_tau(streak_before, S_max):
    """公式一：tau = min((streak_before + 1) / S_max, 1)"""
    return min((streak_before + 1) / S_max, 1.0)


def calc_I_reward(level_type):
    """公式二：I_reward = 1 if level_type == REWARD else 0"""
    return 1 if level_type == "REWARD" else 0


def calc_p_l(p_normal, p_reward, I_reward):
    """公式三：p^(l) = p_normal + (p_reward - p_normal) * I_reward"""
    return p_normal + (p_reward - p_normal) * I_reward


def calc_all(streak_before, S_max, p_normal, p_reward, level_type):
    tau      = calc_tau(streak_before, S_max)
    I_reward = calc_I_reward(level_type)
    p_l      = calc_p_l(p_normal, p_reward, I_reward)
    return {
        "level_type": level_type,
        "tau":        tau,
        "I_reward":   I_reward,
        "p_l":        p_l,
    }


def print_detail(tag, d):
    print(f"\n  ── {tag} ──")
    print(f"  公式一  tau      = min(({streak_before}+1)/{S_max}, 1) = {d['tau']:.4f}")
    print(f"  公式二  I_reward = {'1 (是奖励关)' if d['I_reward'] else '0 (非奖励关)'}")
    print(f"  公式三  p^(l)    = {p_normal} + ({p_reward}-{p_normal})*{d['I_reward']} = {d['p_l']:.4f}")


# ============================================================
#                       执行 & 输出
# ============================================================

if __name__ == "__main__":
    normal = calc_all(streak_before, S_max, p_normal, p_reward, "NORMAL")
    reward = calc_all(streak_before, S_max, p_normal, p_reward, "REWARD")

    print("=" * 58)
    print("    四件套中间变量计算 ── 双关卡对比")
    print("=" * 58)
    print(f"\n  【输入参数】")
    print(f"  streak_before = {streak_before}")
    print(f"  S_max         = {S_max}")
    print(f"  p_normal      = {p_normal}")
    print(f"  p_reward      = {p_reward}")

    print_detail("普通关 (NORMAL)", normal)
    print_detail("奖励关 (REWARD)", reward)

    print(f"\n  {'─' * 50}")
    print(f"  对比：惊喜命中概率  普通关={normal['p_l']:.2f}  奖励关={reward['p_l']:.2f}  "
          f"(奖励关高 {reward['p_l'] - normal['p_l']:+.2f})")
    print(f"        连胜归一化 tau={normal['tau']:.4f}（两种关卡相同）")
    print("=" * 58)