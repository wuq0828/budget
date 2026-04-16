#!/usr/bin/env python3
"""
四件套联动执行器（新建文件，不改原有主结构）
1) 从 calc_intermediate.py 计算 tau / I_reward / p_l
2) 从 calc_rcap.py 计算普通关与奖励关 R_cap
3) 将上述结果传入 calc_four_piece.py 的 calc_four_piece() 做最终结算
"""

from calc_bridge import (
    B_t,
    K,
    P,
    R_max,
    R_min,
    S_max,
    beta,
    beta_c,
    beta_x,
    eta_b,
    eta_s,
    gamma,
    p_normal,
    p_reward,
    rho,
    streak_before,
    u,
    w,
    z,
)
from calc_four_piece import calc_four_piece
from calc_intermediate import calc_I_reward, calc_p_l, calc_tau
from calc_rcap import calc as calc_rcap


def build_level_payload(level_name, surprise_z):
    """组装单个关卡的联动输入。"""
    i_reward = calc_I_reward(level_name)
    p_l = calc_p_l(p_normal, p_reward, i_reward)
    tau = calc_tau(streak_before, S_max)

    rcap_ret = calc_rcap(
        B_t=B_t,
        K=K,
        R_min=R_min,
        R_max=R_max,
        rho=rho,
        u=u,
        level_type=level_name.lower(),
    )
    r_cap = rcap_ret["R_cap"]

    four_piece_ret = calc_four_piece(
        w=w,
        eta_b=eta_b,
        eta_s=eta_s,
        R_cap=r_cap,
        beta=beta,
        beta_c=beta_c,
        beta_x=beta_x,
        gamma=gamma,
        z=surprise_z,
        P=P,
        tau=tau,
    )

    return {
        "level_name": level_name,
        "I_reward": i_reward,
        "p_l": p_l,
        "tau": tau,
        "R_cap": r_cap,
        "four_piece": four_piece_ret,
    }


def print_result(d):
    fp = d["four_piece"]
    print(f"\n--- {d['level_name']} ---")
    print(f"tau      = {d['tau']:.4f}")
    print(f"I_reward = {d['I_reward']}")
    print(f"p^(l)    = {d['p_l']:.4f}")
    print(f"R_cap    = {d['R_cap']}")
    print(f"Clear    = {fp['clear']}")
    print(f"Surprise = {fp['surprise']}")
    print(f"Perf     = {fp['perf']}")
    print(f"Streak   = {fp['streak']}")
    print(f"Total    = {fp['total']}")


if __name__ == "__main__":
    # 普通关沿用桥接配置里的 z；奖励关默认看命中惊喜场景 z=1
    normal = build_level_payload("NORMAL", surprise_z=z)
    reward = build_level_payload("REWARD", surprise_z=1)

    print("=" * 64)
    print("四件套联动计算（intermediate -> rcap -> four_piece）")
    print("=" * 64)
    print_result(normal)
    print_result(reward)

    diff = reward["four_piece"]["total"] - normal["four_piece"]["total"]
    print("\n" + "-" * 64)
    print(f"奖励关与普通关总发放差值: {diff:+}")
    print("=" * 64)
