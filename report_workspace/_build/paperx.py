"""Verbatim extraction of IEEE-paper text by anchors (pdftotext -raw keeps line-end hyphens)."""
import re
raw = open("/tmp/raw2.txt", encoding="utf-8").read()
body = raw[raw.index("Abstract"):raw.index("REFERENCES")]
lines = [l.replace("\f", "").rstrip() for l in body.split("\n")]
# vocabulary of unbroken words
vocab = set(w.lower() for w in re.findall(r"[A-Za-z]+", " ".join(l for l in lines if not l.endswith("-"))))
out = []
for l in lines:
    if out and out[-1].endswith("-") and l and (l[0].islower()):
        a = out[-1][:-1]; w1 = re.findall(r"[A-Za-z]+$", a); w2 = re.findall(r"^[A-Za-z]+", l)
        j = (w1[0] + w2[0]).lower() if w1 and w2 else ""
        out[-1] = (a + l) if j in vocab else (a + "-" + l)
        continue
    out.append(l)
text = re.sub(r"\s+", " ", " ".join(out))
FIX = {"com-prehensive":"comprehensive","de-pends":"depends","for-mulation":"formulation","formu-lated":"formulated","incor-porated":"incorporated","inva-sive":"invasive","itera-tively":"iteratively","match-ing":"matching","oversim-plified":"oversimplified","per-centage":"percentage","per-turbations":"perturbations","show-ing":"showing","signify-ing":"signifying","straightfor-ward":"straightforward"}
text = re.sub(r"(?<=[A-Za-z0-9])- (?=[A-Z])", "-", text)
for k, v in FIX.items(): text = text.replace(k, v)
text = text.replace("MS-BTD", "MSBTD")
def P(start, end=None):
    i = text.index(start)
    if end is None: return text[i:].strip()
    j = text.index(end, i) + len(end)
    return text[i:j].strip()
if __name__ == "__main__":
    print(len(text)); print(text[:1500])
