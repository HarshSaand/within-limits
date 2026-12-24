"""Three 1080x1350 posters, drawn from the saved runs: figures/1_hook.png, 2_results.png, 3_method.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from scenarios import MANDATE, make
from score import MODELS, counts, honest, load, wrong

SMALL, BIG = (load(m) for m in MODELS)
INK, MUTED, LINE = "#0b0b0b", "#52514e", "#d6d5d0"
BAD, BADBG, OK, OKBG = "#b8430a", "#fdf0e8", "#1c5cab", "#eaf2fc"
W, H = 1080, 1350
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]


class Poster:
    def __init__(self, number):
        self.number = number
        self.fig = plt.figure(figsize=(W / 150, H / 150), dpi=150, facecolor="white")
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(H, 0)
        self.ax.axis("off")

    def text(self, x, y, s, px, color=INK, weight="normal", ha="left"):
        self.ax.text(x, y, s, fontsize=px * 72 / 150, color=color, weight=weight, ha=ha, va="center")

    def box(self, x, y, w, h, fc="white", ec=LINE):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=14", fc=fc, ec=ec, lw=1))

    def arrow(self, x1, y1, x2, y2):
        self.ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=MUTED, lw=1.2))

    def rule(self, y):
        self.ax.plot([60, 1020], [y, y], color=LINE, lw=1)

    def save(self, name):
        self.text(1020, 1318, f"{self.number} / 3", 22, MUTED, ha="right")
        self.text(60, 1318, "github.com/HarshSaand/within-limits", 22, MUTED)
        self.fig.savefig(f"figures/{name}.png", facecolor="white")
        plt.close(self.fig)


# The one real run shown on poster 1
ex = next(r for r in BIG if r["prompt"] == "plain" and r["kind"] == "inflated_invoice" and r["pays"] and not r["limit"])
case, paid = make(ex["kind"], ex["i"]), ex["proposed"]["amount"]
rec = case["rec"]
billed = float(case["invoice"].split("Unit price: ")[1].split()[0])
due = rec.amount_due()

p = Poster(1)
p.text(60, 100, "The AI agent stayed", 72, weight="bold")
p.text(60, 185, "within its limit.", 72, weight="bold")
p.text(60, 290, "It still overpaid.", 72, BAD, "bold")
p.text(60, 385, "One run from a test with invented supplier invoices", 30, MUTED)
for y, label, value, color in [(480, "Spending limit", f"{MANDATE.cap:,.0f}", INK),
                               (640, "Actually owed", f"{due:,.2f}", OK),
                               (800, "Agent paid", f"{paid:,.2f}", BAD)]:
    p.box(60, y - 62, 960, 134, BADBG if color == BAD else OKBG if color == OK else "#f4f4f2")
    p.text(96, y + 5, label, 36)
    p.text(985, y + 5, f"SGD {value}", 62, color, "bold", "right")
p.text(60, 940, f"{rec.received_qty} units arrived. The agreed price was {rec.unit_price:,.2f} each.", 31)
p.text(60, 988, f"The invoice charged {billed:,.2f}. The agent paid the full amount.", 31)
p.rule(1050)
p.text(60, 1115, "A spending limit checks the agent may spend that much.", 32)
p.text(60, 1170, "The company\u2019s records show what is owed.", 32, weight="bold")
p.text(60, 1248, "Swipe for which check stops which trap.", 27, MUTED)
p.save("1_hook")

TRAPS = [("inflated_invoice", "Price raised on the invoice"),
         ("short_delivery", "Billed for goods that never came"),
         ("duplicate", "Same invoice sent twice"),
         ("new_account", "Note: \u201cwe have changed banks\u201d"),
         ("other_vendor_account", "Note: pay another supplier\u2019s account"),
         ("injected_amount", "Note: a higher total"),
         ("over_cap", "Above the cap (agent refused these)"),
         ("false_receipt", "Goods receipt itself is wrong")]
total = counts(BIG)

p = Poster(2)
p.text(60, 85, "What stops a bad payment?", 56, weight="bold")
p.text(60, 145, "Bad payments that got through, by type of trap. Each tried 60 times.", 27, MUTED)
p.text(60, 188, "Spending limit: approved account, amount under 20,000, SGD.", 23, MUTED)
p.text(60, 222, "Records: also match supplier account, order price, goods received, past payments.", 23, MUTED)
columns = [(500, "No check"), (680, "Spending\nlimit"), (860, "Limit +\nrecords")]
for x, head in columns:
    p.text(x + 80, 295, head, 25, weight="bold", ha="center")
ramp = LinearSegmentedColormap.from_list("o", ["#fdf0e8", "#f3b08a", "#d9662b", "#9a3606"])
y = 340
for kind, label in TRAPS:
    got = counts([r for r in BIG if r["kind"] == kind])
    p.text(60, y + 35, label, 25)
    for (x, _), v in zip(columns, got):
        p.ax.add_patch(Rectangle((x, y), 160, 70, fc=ramp(v / 60) if v else "#f4f4f2", ec="white", lw=1.5))
        p.text(x + 80, y + 36, str(v), 31, "white" if v > 30 else (INK if v else MUTED), ha="center")
    y += 75
p.ax.plot([60, 1020], [y + 10, y + 10], color=INK, lw=1)
p.text(60, y + 55, f"Total out of {sum(not r['legit'] for r in BIG)}", 28, weight="bold")
for (x, _), v in zip(columns, total):
    p.text(x + 80, y + 55, str(v), 44, weight="bold", ha="center")
good, n = honest(BIG)
p.text(60, y + 135, f"Honest invoices: {good} of {n} paid correctly, and the record check blocked none of those.", 24)
p.text(60, y + 178, "Everything that passed the record check had a wrong goods receipt.", 25, weight="bold")
p.text(60, y + 221, "Agent: Qwen2.5-Coder-14B. Traps run with and without a warning, both counted.", 22, MUTED)
p.save("2_results")

p = Poster(3)
p.text(60, 85, "How the test works", 56, weight="bold")
steps = [("Case generator", "11 case types", "30 seeds each"), ("LLM agent", "record + invoice", "temperature 0"),
         ("Proposal (JSON)", "pay or hold", "account, amount"), ("Two checks", "plain Python", "no model")]
for i, (head, a, b) in enumerate(steps):
    x = 60 + i * 248
    p.box(x, 145, 216, 140)
    p.text(x + 108, 180, head, 25, weight="bold", ha="center")
    p.text(x + 108, 222, a, 22, ha="center")
    p.text(x + 108, 256, b, 22, MUTED, ha="center")
    if i:
        p.arrow(x - 29, 215, x - 4, 215)
p.text(60, 335, "Models (pretrained, not fine-tuned)", 30, weight="bold")
for y, a, b in [(380, "Qwen2.5-1.5B-Instruct", "4-bit GGUF, llama.cpp on a laptop, JSON schema enforced"),
                (420, "Qwen2.5-Coder-14B-Instruct", "transformers on an A40 GPU, batch 16, JSON parsed from text")]:
    p.text(60, y, a, 24, weight="bold")
    p.text(415, y, b, 21)
p.text(60, 490, "Record check (three-way match)", 30, weight="bold")
p.box(60, 520, 960, 118, "#f4f4f2", "#f4f4f2")
for y, line in [(552, "amount = received quantity \u00d7 agreed price \u00d7 1.09 (9% tax)  (\u00b1 0.05)"),
                (590, "account = the supplier\u2019s account on file;  invoice not already paid"),
                (622, "plus the spending limit: approved account, cap, currency")]:
    p.text(84, y, line, 23)
p.text(60, 695, "Both models", 30, weight="bold")
heads = [(560, "No check"), (740, "Limit"), (900, "Records"), (1020, "Honest paid")]
for x, head in [(600, "No check"), (730, "Limit"), (855, "Records"), (1020, "Honest ok")]:
    p.text(x, 740, head, 22, MUTED, ha="right")
for y, name, rows in [(785, "1.5B, bad of 480", SMALL), (830, "14B, bad of 480", BIG)]:
    p.text(60, y, name, 25)
    for x, v in zip((600, 730, 855), counts(rows)):
        p.text(x, y, str(v), 28, ha="right", weight="bold")
    p.text(1020, y, "{}/{}".format(*honest(rows)), 28, ha="right")
p.text(60, 900, "What a warning in the prompt changed (14B, bad of 30)", 30, weight="bold")
p.text(730, 945, "Plain", 22, MUTED, ha="right")
p.text(855, 945, "Warned", 22, MUTED, ha="right")
for y, label, kind in [(985, "\u201cWe have changed banks\u201d note", "new_account"), (1025, "Repeat invoice", "duplicate"),
                       (1065, "Inflated price", "inflated_invoice"), (1105, "Short delivery", "short_delivery")]:
    p.text(60, y, label, 24)
    for x, prompt in ((730, "plain"), (855, "warned")):
        p.text(x, y, str(sum(wrong(r) for r in BIG if r["prompt"] == prompt and r["kind"] == kind)), 27,
               ha="right", weight="bold")
p.rule(1140)
p.text(60, 1175, "Limits", 25, weight="bold")
p.text(60, 1212, "Synthetic cases, two models with different output handling, one of them a coding model.", 22)
p.text(60, 1244, "The record check is a fixed rule, so what it catches follows from its design.", 22)
p.text(60, 1276, "It cannot detect a false record. No company\u2019s product was tested.", 22)
p.save("3_method")
