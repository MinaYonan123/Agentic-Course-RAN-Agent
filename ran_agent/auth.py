"""Approver identity from a signed token. Swap for OIDC (Keycloak) in production."""
import os, time, jwt
def key(): 
    k = os.environ["APPROVAL_KEY"]
    if len(k) < 32: raise ValueError("APPROVAL_KEY needs 32+ characters")
    return k
def issue(user, change_id, ttl=600):
    return jwt.encode({"sub": user, "role": "noc-approver", "change": change_id, "exp": time.time() + ttl}, key(), algorithm="HS256")
def approver(token, change_id):
    c = jwt.decode(token, key(), algorithms=["HS256"], options={"require": ["exp", "sub"]})
    if c.get("role") != "noc-approver" or c.get("change") != change_id:
        raise PermissionError("token not valid for this change")
    return c["sub"]
