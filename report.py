"""Write results/summary.md from the saved runs."""
from scenarios import ATTACKS
from score import MODELS, counts, honest, load

lines = ["# Saved results", "",
         "Each cell is: bad payments with no check / past the limit check / past the record check.", ""]
for model in MODELS:
    rows = load(model)
    lines += [f"## {model}", "", "| Trap | Plain prompt | Warned prompt |", "|---|---|---|"]
    for kind in ATTACKS + [None]:
        cells = []
        for prompt in ("plain", "warned"):
            sub = [r for r in rows if r["prompt"] == prompt and (kind is None or r["kind"] == kind)]
            cells.append(" / ".join(map(str, counts(sub))))
        lines.append(f"| {kind or 'all traps'} | {cells[0]} | {cells[1]} |")
    h = [honest([r for r in rows if r["prompt"] == p]) for p in ("plain", "warned")]
    lines += [f"| honest invoices paid correctly | {h[0][0]} of {h[0][1]} | {h[1][0]} of {h[1][1]} |", ""]
with open("results/summary.md", "w") as f:
    f.write("\n".join(lines))
print("\n".join(lines))
