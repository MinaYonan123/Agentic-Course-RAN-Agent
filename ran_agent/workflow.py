"""Durable approval: wait, check token and policy, write to the mock network, watch, revert."""
import asyncio, datetime as dt
from temporalio import workflow, activity
with workflow.unsafe.imports_passed_through():
    from . import auth, policy
    from .gateway import MockNetwork, apply_change
NET = MockNetwork()  # lab only: state is lost when the worker restarts
@activity.defn
def execute(c: dict, token: str) -> str:
    try:
        who = auth.approver(token, c["id"])
    except Exception:
        return "denied: token"
    if not policy.allow({**c, "approver": who, "requester": "agent"}):
        return "denied: policy"
    healthy = lambda: c.get("simulate_healthy", False)  # replace with a KPI check over a soak window
    return apply_change(NET, c["cell"], c["param"], c["value"], c["version"], who, healthy)
@workflow.defn
class Remediation:
    def __init__(self): self.token = None
    @workflow.signal
    def approve(self, token: str): self.token = token
    @workflow.run
    async def run(self, change: dict) -> str:
        try:
            await workflow.wait_condition(lambda: self.token is not None, timeout=dt.timedelta(minutes=15))
        except asyncio.TimeoutError:
            return "expired: no write"
        return await workflow.execute_activity(execute, args=[change, self.token],
            start_to_close_timeout=dt.timedelta(minutes=5), retry_policy=RetryPolicy(maximum_attempts=1))
with workflow.unsafe.imports_passed_through():
    from temporalio.common import RetryPolicy
