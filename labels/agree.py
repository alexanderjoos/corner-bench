"""Must-see labels: blind sheet for a second labeler, then agreement.

  python3 labels/agree.py sheet          # writes labels/blind_sheet.csv (no author labels)
  # teammate fills the label column with must-see or can-scroll, saves as labels/labeler2.csv
  python3 labels/agree.py score labels/labeler2.csv
"""
import csv, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def keys():
    for f in sorted(glob.glob(os.path.join(ROOT, "tasks", "*.json"))):
        t = json.load(open(f))
        for k in t["keys"]:
            yield t, k

DESC = {"href": "a link/button to {p}", "text": "text matching: {p}"}

if sys.argv[1] == "sheet":
    with open(os.path.join(HERE, "blind_sheet.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["task", "key", "customer said", "what the key is", "label (must-see / can-scroll)"])
        for t, k in keys():
            w.writerow([t["id"], k["name"], t["user"], DESC[k.get("where", "text")].format(p=k["pattern"]), ""])
    print("wrote labels/blind_sheet.csv")
else:
    theirs = {(r["task"], r["key"]): r["label (must-see / can-scroll)"].strip().lower() for r in csv.DictReader(open(sys.argv[2]))}
    n = agree = 0
    rows = []
    for t, k in keys():
        mine = "must-see" if k.get("must_see", True) else "can-scroll"
        other = theirs.get((t["id"], k["name"]), "")
        if not other:
            continue
        n += 1
        agree += mine == other
        if mine != other:
            rows.append(f"- {t['id']} / {k['name']}: author {mine}, labeler2 {other}")
    p = agree / n if n else 0
    out = [f"# Must-see label agreement", "", f"Keys labeled by both: {n}", f"Agreement: {agree}/{n} = {100 * p:.0f}%", "",
           "Disagreements (excluded from must-see scoring by setting must_see=false in make_tasks.py):", ""] + (rows or ["- none"])
    open(os.path.join(HERE, "agreement.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))
