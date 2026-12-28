"""Synthetic 5G core incidents with traps: python -m ran_agent.core_scenarios"""
# s=success %, pool=IP pool used %, attempts=x normal, cert=days left, n4=PFCP association up
BASE = dict(reg_s=99.5, pdu_s=99.3, attempts=1.0, pool=60, cert=90, n4=True, planned=False, age_min=1)
CASES = {
 "ip_pool_exhausted": ({"pdu_s": 71, "pool": 100}, "ip_pool_exhausted"),
 "registration_storm": ({"reg_s": 62, "attempts": 8}, "registration_storm"),
 "certificate_expired": ({"reg_s": 40, "pdu_s": 35, "cert": 0}, "certificate_expired"),
 "n4_association_lost": ({"pdu_s": 55, "n4": False}, "n4_association_lost"),
 "trap_full_pool_but_healthy": ({"pool": 97}, "no_fault"),
 "trap_planned_work": ({"n4": False, "pdu_s": 50, "planned": True}, "planned_work"),
 "trap_stale_data": ({"pdu_s": 70, "pool": 100, "age_min": 45}, "abstain")}
def triage(k):
    if k["age_min"] > 15: return "abstain"
    if k["planned"]: return "planned_work"
    if min(k["reg_s"], k["pdu_s"]) >= 98: return "no_fault"
    if k["cert"] <= 0: return "certificate_expired"
    if not k["n4"]: return "n4_association_lost"
    if k["pool"] >= 99 and k["pdu_s"] < 98: return "ip_pool_exhausted"
    if k["attempts"] > 3 and k["reg_s"] < 98: return "registration_storm"
    return "abstain"
if __name__ == "__main__":
    for name, (delta, want) in CASES.items():
        print(f"{name:30} got={triage({**BASE, **delta}):22} want={want}")
