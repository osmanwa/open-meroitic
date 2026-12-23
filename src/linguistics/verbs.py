"""Segmentation of the benediction verbs."""
import re
V = re.compile(r"^(?P<pre>p[ise]*s[ioe]?|pi?s[ioe]?|y[ie]|p|b[so]*[io]?)?(?P<stem>he|h|xr|hol|t[xk]|dotedi)(?P<pl>bxe?|bhe?|b)?(?P<add>k|ke)?(?P<mood>te|to)?(?P<part>se)?$")
MEAN = {"h": "drink", "he": "drink", "xr": "eat", "hol": "present", "tx": "present", "tk": "present"}
def parse(w):
    m = V.match(w)
    if not m or not (m["pre"] or m["add"] or m["mood"]): return None
    d = m.groupdict(); hidden = d["stem"] == "h" and not d["add"] and d["mood"] == "te" and not d["pl"]
    seg = [d["pre"], d["stem"], d["pl"], d["add"] or ("(k)" if hidden else None), d["mood"], d["part"]]
    return {"seg": "-".join(x for x in seg if x), "stem": d["stem"], "meaning": MEAN.get(d["stem"], ""), "plural_object": bool(d["pl"]), "hidden_k": hidden}
