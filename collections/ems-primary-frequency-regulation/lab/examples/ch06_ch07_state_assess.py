# @AI_GENERATED
"""06-07 章：测频冻结与状态机、积分电量考核。运行：python lab/examples/ch06_ch07_state_assess.py"""
import _common  # noqa: F401
from ems_lab.pfr_core import CHAIN_LOCAL, FN, assess, freq_event_f1, frozen_scenario, integral_mwh, run_event

o = frozen_scenario()
wrong = integral_mwh(o["t"], [p if fr == FN else 0 for p, fr in zip(o["naive"], o["f_real"])], 0, 80)
print(f"[手算 6.1] 按最后值计算的误放电 {wrong:.4f} MWh；状态机日志首末:", o["state"][55].value, o["state"][650].value)
t, f = freq_event_f1()
r = run_event(t, f, CHAIN_LOCAL)
print(f"[手算 7.1] 窗口 {r['window']}，W_theory {r['w_theory']:.4f}，W_actual {r['w_actual']:.4f}，{r['assess']}")
e1 = run_event(t, f, CHAIN_LOCAL, soc0=0.105)
print(f"[手算 7.2] E1：{e1['assess']}")
print("  方向错误:", assess(r["w_theory"], -r["w_actual"]))
# @AI_GENERATED: end
