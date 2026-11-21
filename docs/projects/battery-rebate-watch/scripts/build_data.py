#!/usr/bin/env python3
"""Regenerate assets/data.js from data/rebates.json (run after refreshing the JSON)."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((root / "data/rebates.json").read_text())
(root / "assets/data.js").write_text("window.BRW_DATA = " + json.dumps(data, indent=1) + ";\n")
print("wrote assets/data.js, date_checked =", data["meta"]["date_checked"])
