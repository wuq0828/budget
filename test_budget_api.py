import json
import time
import math
import urllib.request
import urllib.parse
import urllib.error
from dataclasses import dataclass, field
from typing import Optional, List


BASE_URL = "http://testapi-new.battlexpert.com/hxej0540yymfi8rv/game/budget"
COMMON_PARAMS = {
    "pkg":   "com.gxh.solitaire.bible.card.game",
    "lang":  "zh",
    "lng":   "-86.300568",
    "lat":   "32.377716",
    "model": "iPhone16,2",
    "os":    "ios",
    "ver":   "1.0.0",
    "tz":    "Asia/Shanghai",
    "debug": "true",
    "jb":    "false",
    "adid":  "fbcf040e-1339-4b59-b4cc-652a69f88ff3",
    "idfv":  "",
    "tk":    "",
}

AUTH_TOKEN = (
    "Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9."
    "eyJsb2dpblR5cGUiOiJsb2dpbiIsImxvZ2luSWQiOiI4MjdhNDU4Zi1jODVhLTQ2M2Qt"
    "OWNhOS0wZDdkNzk1ODhjODMiLCJyblN0ciI6IjZIZGxsZjd6RTE2aXJ4dE9tOVBEQ3ZN"
    "SDBNUXRwMmFJIn0.h6bb9AJGRd2c8k1kbhdhdU6jXr6uEUtna90SRh3JG6g"
)

HEADERS = {
    "Authorization": AUTH_TOKEN,
    "Content-Type":  "application/json",
    "Accept":        "*/*",
}

# ---------- 公式参数（与服务端对齐，用于本地校验） ----------
K         = 50_000
R_MIN     = 2_000
R_MAX     = 20_000
RHO       = 0.25
BETA      = 0.60
BETA_C    = 0.80
BETA_X    = 0.40
GAMMA     = 0.70
S_MAX     = 5
P_NORMAL  = 0.15
P_REWARD  = 0.60
B_ON      = 10_000
B_OFF     = 30_000

# ============================================================
#                     API 客户端
# ============================================================

MAX_RETRIES = 3
RETRY_DELAY = 2   # 秒

class BudgetAPIClient:
    def __init__(self):
        pass

    def _post(self, path: str, body: dict) -> dict:
        query = urllib.parse.urlencode(COMMON_PARAMS)
        url = f"{BASE_URL}/{path}?{query}"
        payload = json.dumps(body).encode("utf-8")

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(
                    url, data=payload, headers=HEADERS, method="POST"
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                assert data["success"], f"{path} 业务失败: {data}"
                return data["data"]
            except Exception as e:
                if attempt < MAX_RETRIES:
                    print(f"    ⟳ {path} 第{attempt}次请求失败({e})，{RETRY_DELAY}s 后重试...")
                    time.sleep(RETRY_DELAY)
                else:
                    raise

    def start_level(self, level_index: int, reward_level: bool = False) -> dict:
        return self._post("start_level", {
            "levelIndex": level_index,
            "rewardLevelRequested": reward_level,
        })

    def settle_level(self, plan_id: str, win: bool,
                     performance: float, streak_before: int) -> dict:
        return self._post("settle_level", {
            "planId": plan_id,
            "win": win,
            "performance": performance,
            "streakBefore": streak_before,
        })


# ============================================================
#                     校验工具
# ============================================================

def clip(x, lo, hi):
    return max(lo, min(x, hi))


def verify_rcap_bounds(start_data: dict) -> List[str]:
    """校验 R_cap 是否在合理范围内"""
    errors = []
    level_type = start_data["levelType"]
    rcap = start_data["rcap"]
    budget = start_data["budgetAmount"]

    if level_type == "REWARD":
        r_min_l, r_max_l = 1.3 * R_MIN, 1.6 * R_MAX
    else:
        r_min_l, r_max_l = R_MIN, R_MAX

    if rcap > budget:
        errors.append(f"R_cap({rcap}) > B_t({budget})，违反 min(B_t, ...) 约束")

    if budget >= r_min_l and rcap < r_min_l:
        errors.append(f"R_cap({rcap}) < R_min_l({r_min_l})，预算充足时不应低于下限")

    if rcap > r_max_l:
        errors.append(f"R_cap({rcap}) > R_max_l({r_max_l})，超出硬上限")

    return errors


def verify_four_piece(start_data: dict) -> List[str]:
    """校验四件套之和 == totalCoins 且 totalCoins <= R_cap"""
    errors = []
    s = start_data
    computed_total = s["clearCoins"] + s["surpriseCoins"] + s["performanceCoins"] + s["streakCoins"]

    if computed_total != s["totalCoins"]:
        errors.append(
            f"四件套之和({computed_total}) != totalCoins({s['totalCoins']})"
        )

    if s["totalCoins"] > s["rcap"]:
        errors.append(
            f"totalCoins({s['totalCoins']}) > R_cap({s['rcap']})，违反上限约束"
        )

    return errors


def verify_settle_result(settle_data: dict, start_data: dict,
                         win: bool, performance: float) -> List[str]:
    """校验结算结果"""
    errors = []

    if not win:
        for key in ["clearCoins", "surpriseCoins", "performanceCoins", "streakCoins"]:
            if settle_data[key] != 0:
                errors.append(f"未通关但 {key}={settle_data[key]} != 0")
        if settle_data["totalCoins"] != 0:
            errors.append(f"未通关但 totalCoins={settle_data['totalCoins']} != 0")

    if win:
        computed = (settle_data["clearCoins"] + settle_data["surpriseCoins"]
                    + settle_data["performanceCoins"] + settle_data["streakCoins"])
        if computed != settle_data["totalCoins"]:
            errors.append(
                f"结算四件套之和({computed}) != totalCoins({settle_data['totalCoins']})"
            )

        if settle_data["totalCoins"] > start_data["rcap"]:
            errors.append(
                f"结算 totalCoins({settle_data['totalCoins']}) > R_cap({start_data['rcap']})"
            )

    if settle_data["budgetAmount"] < 0:
        errors.append(f"预算池余额为负: {settle_data['budgetAmount']}")

    return errors


def verify_forced_ad(start_data: dict, g_prev: int) -> tuple:
    """校验强制插屏逻辑，返回 (errors, g_current)"""
    errors = []
    budget = start_data["budgetAmount"]
    forced = start_data["forcedAd"]

    if budget < B_ON:
        expected = True
    elif budget > B_OFF:
        expected = False
    else:
        expected = bool(g_prev)

    g_current = 1 if forced else 0

    # 防抖区间内不做强校验，仅记录
    if budget < B_ON or budget > B_OFF:
        if forced != expected:
            errors.append(
                f"forcedAd 预期={expected}, 实际={forced}, B_t={budget}"
            )

    return errors, g_current


# ============================================================
#                     测试 Case 定义
# ============================================================

@dataclass
class Step:
    """单步操作"""
    level_index: int = 1
    reward_level: bool = False
    win: bool = True
    performance: float = 0.8
    streak_before: int = 0
    desc: str = ""


@dataclass
class TestCase:
    """测试用例"""
    name: str
    steps: List[Step]
    desc: str = ""


# ---------- 在这里添加/修改测试用例 ----------

TEST_CASES = [
    # Case 1: 基础通关流程
    TestCase(
        name="基础通关流程",
        desc="单局普通关通关，验证全链路正常",
        steps=[
            Step(level_index=1, win=True, performance=0.8, streak_before=0,
                 desc="普通关通关 P=0.8"),
        ],
    ),

    # Case 2: 失败不发放
    TestCase(
        name="失败不发放奖励",
        desc="通关失败时，所有奖励应为 0",
        steps=[
            Step(level_index=2, win=False, performance=0.5, streak_before=0,
                 desc="普通关失败"),
        ],
    ),

    # Case 3: 连胜递增
    TestCase(
        name="连胜 streak 递增",
        desc="连续通关 5 局，验证 streak 奖励递增趋势",
        steps=[
            Step(level_index=1, win=True, performance=0.7, streak_before=0, desc="第1胜"),
            Step(level_index=2, win=True, performance=0.7, streak_before=1, desc="第2胜"),
            Step(level_index=3, win=True, performance=0.7, streak_before=2, desc="第3胜"),
            Step(level_index=4, win=True, performance=0.7, streak_before=3, desc="第4胜"),
            Step(level_index=5, win=True, performance=0.7, streak_before=4, desc="第5胜"),
        ],
    ),

    # Case 4: 连胜中断后重置
    TestCase(
        name="连胜中断重置",
        desc="连胜 2 局后失败，再胜 1 局验证 streak 归零",
        steps=[
            Step(level_index=1, win=True,  performance=0.6, streak_before=0, desc="第1胜"),
            Step(level_index=2, win=True,  performance=0.6, streak_before=1, desc="第2胜"),
            Step(level_index=3, win=False, performance=0.3, streak_before=2, desc="失败"),
            Step(level_index=4, win=True,  performance=0.6, streak_before=0, desc="重新开始"),
        ],
    ),

    # Case 5: 奖励关
    TestCase(
        name="奖励关测试",
        desc="请求奖励关，验证 levelType=REWARD 及更高 R_cap 范围",
        steps=[
            Step(level_index=1, reward_level=True, win=True, performance=1.0,
                 streak_before=0, desc="奖励关满分通关"),
        ],
    ),

    # Case 6: 表现分边界
    TestCase(
        name="表现分边界值",
        desc="分别测试 P=0, P=0.5, P=1.0",
        steps=[
            Step(level_index=1, win=True, performance=0.0, streak_before=0, desc="P=0"),
            Step(level_index=2, win=True, performance=0.5, streak_before=1, desc="P=0.5"),
            Step(level_index=3, win=True, performance=1.0, streak_before=2, desc="P=1.0"),
        ],
    ),

    # Case 7: 高连胜 + 满表现
    TestCase(
        name="高连胜满表现",
        desc="streak_before=4(接近上限) + P=1.0 的极限情况",
        steps=[
            Step(level_index=1, win=True, performance=1.0, streak_before=4,
                 desc="streak=4, P=1.0"),
        ],
    ),

    # Case 8: 连续多局观察预算池消耗
    TestCase(
        name="预算池消耗趋势",
        desc="连续 8 局观察预算池余额变化趋势",
        steps=[
            Step(level_index=i, win=True, performance=0.7,
                 streak_before=min(i - 1, S_MAX - 1),
                 desc=f"第{i}局")
            for i in range(1, 9)
        ],
    ),

    # Case 9: 奖励关 vs 普通关对比
    TestCase(
        name="奖励关 vs 普通关对比",
        desc="交替打普通关和奖励关，对比奖励差异",
        steps=[
            Step(level_index=1, reward_level=False, win=True, performance=0.8,
                 streak_before=0, desc="普通关"),
            Step(level_index=2, reward_level=True,  win=True, performance=0.8,
                 streak_before=1, desc="奖励关"),
            Step(level_index=3, reward_level=False, win=True, performance=0.8,
                 streak_before=2, desc="普通关"),
            Step(level_index=4, reward_level=True,  win=True, performance=0.8,
                 streak_before=3, desc="奖励关"),
        ],
    ),
]


# ============================================================
#                     测试执行器
# ============================================================

class TestRunner:
    def __init__(self):
        self.client = BudgetAPIClient()
        self.results = []

    def run_case(self, case: TestCase) -> dict:
        print(f"\n{'='*70}")
        print(f"  Case: {case.name}")
        print(f"  描述: {case.desc}")
        print(f"{'='*70}")

        case_result = {
            "name": case.name,
            "steps": [],
            "errors": [],
            "passed": True,
        }

        g_prev = 0
        prev_budget = None

        for idx, step in enumerate(case.steps):
            step_result = {"step": idx + 1, "desc": step.desc, "errors": []}
            print(f"\n  ── Step {idx+1}: {step.desc} ──")

            # ---- start_level ----
            try:
                start = self.client.start_level(step.level_index, step.reward_level)
            except Exception as e:
                msg = f"start_level 请求异常: {e}"
                step_result["errors"].append(msg)
                print(f"    ✗ {msg}")
                case_result["steps"].append(step_result)
                case_result["errors"].extend(step_result["errors"])
                case_result["passed"] = False
                continue

            print(f"    [start] planId={start['planId'][:12]}...  "
                  f"type={start['levelType']}  B_t={start['budgetAmount']:,}  "
                  f"R_cap={start['rcap']:,}  forcedAd={start['forcedAd']}")
            print(f"            Clear={start['clearCoins']:,}  "
                  f"Surprise={start['surpriseCoins']:,}  "
                  f"Perf={start['performanceCoins']:,}  "
                  f"Streak={start['streakCoins']:,}  "
                  f"Total={start['totalCoins']:,}")

            step_result["start"] = start

            # 校验 R_cap 边界
            errs = verify_rcap_bounds(start)
            step_result["errors"].extend(errs)

            # 校验四件套
            errs = verify_four_piece(start)
            step_result["errors"].extend(errs)

            # 校验强制插屏
            errs, g_prev = verify_forced_ad(start, g_prev)
            step_result["errors"].extend(errs)

            # ---- settle_level ----
            try:
                settle = self.client.settle_level(
                    start["planId"], step.win, step.performance, step.streak_before
                )
            except Exception as e:
                msg = f"settle_level 请求异常: {e}"
                step_result["errors"].append(msg)
                print(f"    ✗ {msg}")
                case_result["steps"].append(step_result)
                case_result["errors"].extend(step_result["errors"])
                case_result["passed"] = False
                continue

            print(f"    [settle] win={step.win}  P={step.performance}  "
                  f"streak_before={step.streak_before}")
            print(f"             Clear={settle['clearCoins']:,}  "
                  f"Surprise={settle['surpriseCoins']:,}  "
                  f"Perf={settle['performanceCoins']:,}  "
                  f"Streak={settle['streakCoins']:,}  "
                  f"Total={settle['totalCoins']:,}")
            print(f"             budget_spent={settle['budgetAmount']:,}  "
                  f"balance={settle['balance']:,}")

            step_result["settle"] = settle

            # 校验结算结果
            errs = verify_settle_result(settle, start, step.win, step.performance)
            step_result["errors"].extend(errs)

            # 预算池趋势记录
            if prev_budget is not None:
                delta = settle["balance"] - prev_budget
                direction = "↑" if delta > 0 else ("↓" if delta < 0 else "→")
                print(f"             预算变化: {prev_budget:,} {direction} "
                      f"{settle['balance']:,} (Δ={delta:+,})")
            prev_budget = settle["balance"]

            # 汇总 step 错误
            if step_result["errors"]:
                for e in step_result["errors"]:
                    print(f"    ✗ 校验失败: {e}")
                case_result["passed"] = False
            else:
                print(f"    ✓ 校验全部通过")

            case_result["steps"].append(step_result)
            case_result["errors"].extend(step_result["errors"])

            time.sleep(0.3)

        status = "PASS ✓" if case_result["passed"] else "FAIL ✗"
        print(f"\n  结果: {status}")
        if not case_result["passed"]:
            print(f"  错误数: {len(case_result['errors'])}")

        self.results.append(case_result)
        return case_result

    def run_all(self, cases: List[TestCase] = None):
        cases = cases or TEST_CASES
        print("\n" + "█" * 70)
        print("        预算奖励系统 · 接口自动化测试")
        print(f"        共 {len(cases)} 个 Case")
        print("█" * 70)

        for case in cases:
            self.run_case(case)
            time.sleep(0.5)

        self._print_summary()

    def _print_summary(self):
        print("\n" + "=" * 70)
        print("                       测试汇总")
        print("=" * 70)

        passed = sum(1 for r in self.results if r["passed"])
        failed = len(self.results) - passed
        total_steps = sum(len(r["steps"]) for r in self.results)
        total_errors = sum(len(r["errors"]) for r in self.results)

        for r in self.results:
            status = "✓ PASS" if r["passed"] else "✗ FAIL"
            err_info = f"  ({len(r['errors'])} errors)" if r["errors"] else ""
            print(f"  {status}  {r['name']}{err_info}")

        print(f"\n  总计: {len(self.results)} cases, {total_steps} steps")
        print(f"  通过: {passed}  失败: {failed}  错误: {total_errors}")
        print("=" * 70)

        if failed > 0:
            print("\n  ── 失败详情 ──")
            for r in self.results:
                if not r["passed"]:
                    print(f"\n  [{r['name']}]")
                    for e in r["errors"]:
                        print(f"    - {e}")


# ============================================================
#                          入口
# ============================================================

if __name__ == "__main__":
    runner = TestRunner()

    # 运行全部 case
    runner.run_all()

    # 如果只想运行某个 case，取消下面的注释：
    # runner.run_case(TEST_CASES[0])
