#!/usr/bin/env python3
"""Generate tools/fill_form.js from profile.json (written by /job-apply-setup).

  python3 tools/make_fill_form.py

profile.json keys used: first, last, full, preferred, email, phone, linkedin, github, portfolio,
city, location, zip, school, degree, major, gpa, grad, company. Empty values are fine (that field is just left alone).
"""
import json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
keys = ["first", "last", "full", "preferred", "email", "phone", "linkedin", "github", "portfolio",
        "city", "location", "zip", "school", "degree", "major", "gpa", "grad", "company"]
p = json.load(open(os.path.join(root, "profile.json"), encoding="utf-8"))
V = {k: str(p.get(k, "") or "") for k in keys}
src = open(os.path.join(root, "tools", "fill_form.template.js"), encoding="utf-8").read()
open(os.path.join(root, "tools", "fill_form.js"), "w", encoding="utf-8").write(
    src.replace("__PROFILE_JSON__", json.dumps(V, indent=4) + ";", 1).replace(";;", ";"))
print("wrote tools/fill_form.js for", V["full"] or "(no name)")
