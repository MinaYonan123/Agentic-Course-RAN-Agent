package ran.change_test

import data.ran.change

good := {"approver": "noc", "requester": "agent", "param": "pMax", "value": 40}

test_allow if change.allow with input as good

test_self_approval_denied if not change.allow with input as object.union(good, {"approver": "agent"})

test_out_of_bounds_denied if not change.allow with input as object.union(good, {"value": 99})
