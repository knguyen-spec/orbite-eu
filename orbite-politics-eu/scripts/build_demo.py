"""Build demo.html, a single file that opens in any browser, from the same data as the app.

    python scripts/build_demo.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from orbite import check, data, timing  # noqa: E402


def build() -> str:
    P, L, M = data.promises(), data.ladder(), data.measures()
    lab = {s["id"]: s["label"] for s in L["steps"]}
    ev = [{"step": e["step"], "label": lab[e["step"]], "date": e["date"].isoformat()} for e in L["case"]["events"]]
    w = timing.defaults()
    d = {"questions": P["questions"], "candidates": P["candidates"], "events": ev, "gap": w["decree"], "waits": w,
         "rules": check.RULES, "dates": rf"\b20[2-4]\d\b|{check.FULL_DATE}", "ask": check.ASK, "routes": data.ROUTES,
         "measures": [[m["candidate"], m["theme"], m["measure"], m["route"], m["low"], m["high"], m["obstacle"]] for m in M]}
    count = {r: sum(m["route"] == r for m in M) for r in data.ROUTES}
    t = (ROOT / "scripts" / "demo_template.html").read_text(encoding="utf-8")
    hot = (ROOT / "scripts" / "keep_inputs.html").read_text(encoding="utf-8").strip()
    return (t.replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/")).replace("__GAP__", str(w["decree"]))
            .replace("__READ__", f"{P['read_on']:%d %B %Y}").replace("__HOT__", hot).replace("__ALL__", str(len(M)))
            .replace("__DECREE__", str(count["decree"])).replace("__HARD__", str(count["constitution"] + count["treaty or EU"])))


if __name__ == "__main__":
    (ROOT / "demo.html").write_text(build(), encoding="utf-8")
    print("demo.html written")
