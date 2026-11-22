import json, re, subprocess, os, sys, shutil
docx = "/mnt/user-data/outputs/report_workspace/08_Project_Report_Draft.docx"
os.makedirs("/tmp/rr", exist_ok=True)
shutil.copy(docx, "/tmp/rr/r.docx")
subprocess.run("cd /tmp/rr && rm -f r.pdf && timeout 280 soffice --headless --convert-to pdf r.docx >/dev/null 2>&1", shell=True)
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run("pdfinfo /tmp/rr/r.pdf", shell=True, capture_output=True, text=True).stdout).group(1))
pages = []
for i in range(1, n + 1):
    pages.append(re.sub(r"\s+", " ", subprocess.run(f"pdftotext -f {i} -l {i} /tmp/rr/r.pdf -", shell=True, capture_output=True, text=True).stdout))
start = next(i for i, p in enumerate(pages) if p.strip().startswith("List of Abbreviations")) + 1
reg = json.load(open("/tmp/report_reg.json")); out = {}
def find(s, frm):
    s = re.sub(r"\s+", " ", s)
    for i in range(frm, n):
        if s in pages[i]: return i + 1
    return ""
for lvl, title in reg["head"]:
    if title in ("Certificate", "Declaration", "Acknowledgement", "Abstract"): continue
    out["H|" + title] = find(title, start)
for lab, c in reg["fig"]: out["F|" + lab] = find(lab + ". " + c[:30], start)
for lab, c in reg["tab"]: out["T|" + lab] = find(lab + ". " + c[:30], start)
json.dump(out, open("/tmp/report_pages.json", "w"))
print("pages", n, "start", start + 1, "missing", [k for k, v in out.items() if v == ""][:10])
