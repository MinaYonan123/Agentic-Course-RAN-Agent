"""Confirmed-commit: the device itself reverts unless we confirm in time.
The XML namespace is a placeholder; replace it with the vendor YANG model."""
from xml.sax.saxutils import escape
from ncclient import manager
NS = "urn:example:ran"
def apply(host, user, key_file, cell, param, value, expected, healthy, timeout=120):
    if not param.isalnum(): raise ValueError("bad parameter name")
    cfg = (f'<config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><cell xmlns="{NS}"><id>{escape(cell)}</id>'
           f"<{param}>{int(value)}</{param}></cell></config>")
    with manager.connect(host=host, port=830, username=user, key_filename=key_file, hostkey_verify=True, timeout=30) as m:
        with m.locked("candidate"):
            flt = f'<cell xmlns="{NS}"><id>{escape(cell)}</id></cell>'
            now = m.get_config("running", filter=("subtree", flt)).data_ele.findtext(f".//{{{NS}}}{param}")
            if now != str(expected): raise RuntimeError("stale value, not writing")
            m.edit_config(target="candidate", config=cfg)
            m.commit(confirmed=True, timeout=str(timeout))
            if healthy():
                m.commit()
                return "committed"
            m.cancel_commit()
            return "reverted"
