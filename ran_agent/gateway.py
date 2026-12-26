"""The only write path: policy, approval, version check, revert. The network is a mock."""
LIMITS = {"a3Offset": (-6, 6), "pMax": (30, 46)}
class Refused(Exception): pass
class MockNetwork:
    def __init__(self): self.values, self.version = {}, {}
    def read(self, cell, p): return self.values.get((cell, p), 0), self.version.get(cell, 0)
    def write(self, cell, p, v):
        self.values[(cell, p)] = v
        self.version[cell] = self.version.get(cell, 0) + 1
def apply_change(net, cell, param, value, version, approved_by, healthy):
    if not approved_by: raise Refused("no human approval")
    if param not in LIMITS or not LIMITS[param][0] <= value <= LIMITS[param][1]:
        raise Refused("outside policy")
    old, current = net.read(cell, param)
    if version != current: raise Refused("stale version")
    net.write(cell, param, value)
    try:
        ok = healthy()
    except Exception:
        ok = False
    if not ok:
        net.write(cell, param, old)
        return "reverted"
    return "committed"
