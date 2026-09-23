#!/usr/bin/env python3
"""
Publish new lectures to the Cross-Clamp Chronicles website.

What it does:
  1. Reads YouTube links from  ../YouTube_Upload_Sheet.xlsx
  2. Matches each row to a lecture in  curriculum.json  (by title; manual
     ALIASES below win over fuzzy matching)
  3. Fills in the lecture's "youtube" URL (and flips status -> recorded)
  4. Rebuilds index.html / lectures.html / chronicles.html via build_site.py
  5. Commits and pushes (GitHub Pages then deploys automatically)

Safe by default: running it with no flags is a DRY RUN — it shows exactly
what it would change and pushes nothing. Add --apply to actually write,
build, and push.

Usage:
    python3 publish.py            # dry run: show the plan, change nothing
    python3 publish.py --apply    # write curriculum.json, build, commit, push
    python3 publish.py --apply --no-push   # write + build + commit, but don't push
"""
import json, sys, subprocess, difflib, re, shutil, datetime, pathlib

HERE  = pathlib.Path(__file__).parent
CURR  = HERE / "curriculum.json"
SHEET = HERE.parent / "YouTube_Upload_Sheet.xlsx"

APPLY   = "--apply"   in sys.argv
NO_PUSH = "--no-push" in sys.argv
MATCH_THRESHOLD = 0.62          # below this = flagged for manual review

# ---- Manual overrides: sheet "Lecture" text -> curriculum.json slug ----------
# Add a line here for any lecture the fuzzy matcher gets wrong or can't find.
ALIASES = {
    "Echo — LV Systolic Function": "Echo_LV_Function",
    "Blood Conservation & Coagulopathy": "Blood_Conservation",
    "TEE Artifacts and Pitfalls": "TEE_Artifacts_Pitfalls",
    "Temporary Mechanical Circulatory Support (IABP, Impella, ECMO)": "Temporary_MCS",
    "Durable LVAD": "Mechanical_Circulatory_Support",
}

def norm(t):
    t = (t or "").lower()
    t = t.replace("&", "and")
    t = re.sub(r"[‐-―/+,:()]", " ", t)   # dashes, slash, plus, punctuation
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    t = re.sub(r"\b(in|the|of|and|a|for|with|to)\b", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def load_sheet():
    import openpyxl
    wb = openpyxl.load_workbook(SHEET, data_only=True)
    ws = wb.active
    hdr = [str(c.value or "").strip().lower() for c in ws[1]]
    def col(name):
        for i, h in enumerate(hdr):
            if name in h: return i
        return None
    ci_name, ci_link, ci_status = col("lecture"), col("youtube"), col("status")
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        name = r[ci_name] if ci_name is not None else None
        link = r[ci_link] if ci_link is not None else None
        stat = (str(r[ci_status]).strip().lower() if ci_status is not None and r[ci_status] else "")
        if name and link and "http" in str(link):
            rows.append({"name": str(name).strip(), "url": str(link).strip(), "status": stat})
    return rows

def best_match(name, lectures):
    if name in ALIASES:
        slug = ALIASES[name]
        return (slug, 1.0) if slug in lectures else (None, 0.0)
    n = norm(name)
    scored = []
    for slug, lec in lectures.items():
        r = difflib.SequenceMatcher(None, n, norm(lec.get("title", ""))).ratio()
        scored.append((r, slug))
    scored.sort(reverse=True)
    return (scored[0][1], scored[0][0]) if scored else (None, 0.0)

def main():
    data = json.load(open(CURR, encoding="utf-8"))
    lectures = data["lectures"]
    sheet = load_sheet()

    updates, uploaded_gate, already, review = [], [], [], []
    used = set()
    for row in sheet:
        slug, score = best_match(row["name"], lectures)
        if not slug or score < MATCH_THRESHOLD:
            review.append((row, slug, score)); continue
        lec = lectures[slug]
        cur = (lec.get("youtube") or "").strip()
        if cur == row["url"]:
            already.append((row["name"], slug)); used.add(slug); continue
        updates.append({"slug": slug, "name": row["name"], "old": cur,
                        "new": row["url"], "score": score,
                        "status_now": lec.get("status"), "sheet_status": row["status"]})
        used.add(slug)

    # ---- report ----
    print(f"\nSheet rows with links: {len(sheet)}   |   curriculum lectures: {len(lectures)}\n")
    print(f"WILL UPDATE ({len(updates)}):")
    for u in updates:
        tag = "" if u["score"] >= 0.8 else f"  (fuzzy {u['score']:.2f} — verify)"
        change = "NEW" if not u["old"] else "CHANGED"
        print(f"  [{change:7}] {u['slug']:30} <- {u['new']}{tag}")
    if already:
        print(f"\nALREADY LIVE ({len(already)}): " + ", ".join(s for _, s in already))
    if review:
        print(f"\nNEEDS REVIEW ({len(review)}) — add an ALIASES line for each:")
        for row, slug, score in review:
            guess = f"closest: {slug} ({score:.2f})" if slug else "no candidate"
            print(f"  '{row['name']}'  ->  {guess}")
    print()

    if not updates:
        print("Nothing to update. Site is already in sync." if not review
              else "No confident updates. Resolve NEEDS REVIEW items above.")
        return

    if not APPLY:
        print("DRY RUN — nothing written. Re-run with --apply to publish:")
        print("    python3 publish.py --apply\n")
        return

    # ---- apply ----
    shutil.copyfile(CURR, CURR.with_suffix(".json.bak"))
    for u in updates:
        lec = lectures[u["slug"]]
        lec["youtube"] = u["new"]
        if lec.get("status") in (None, "", "planned", "gap", "in_progress"):
            lec["status"] = "recorded"
    json.dump(data, open(CURR, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Wrote curriculum.json (backup: curriculum.json.bak)")

    subprocess.run([sys.executable, str(HERE / "build_site.py")], check=True, cwd=HERE)

    subprocess.run(["git", "add", "-A"], check=True, cwd=HERE)
    msg = f"Publish {len(updates)} lecture video link(s) — {datetime.date.today()}"
    subprocess.run(["git", "commit", "-m", msg], check=True, cwd=HERE)
    if NO_PUSH:
        print("Committed. Skipped push (--no-push). Run 'git push' when ready.")
    else:
        subprocess.run(["git", "push"], check=True, cwd=HERE)
        print("Pushed. GitHub Pages will redeploy in ~1 minute.")

if __name__ == "__main__":
    main()
