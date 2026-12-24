"""Three 1080x1350 posters that read as one story, drawn from the saved runs: figures/1_hook.png, 2_results.png, 3_method.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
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

    def rect(self, x, y, w, h, color):
        self.ax.add_patch(Rectangle((x, y), w, h, fc=color, ec="none"))

    def top(self, step):
        for i, name in enumerate(["The problem", "How often", "What fixes it"], 1):
            x = 60 + (i - 1) * 325
            self.rect(x, 48, 310, 8, INK if i == step else LINE)
            self.text(x, 82, f"{i}. {name}", 22, INK if i == step else MUTED, "bold" if i == step else "normal")

    def save(self, name):
        self.text(1020, 1318, f"{self.number} / 3", 22, MUTED, ha="right")
        self.text(60, 1318, "github.com/HarshSaand/within-limits", 22, MUTED)
        self.fig.savefig(f"figures/{name}.png", facecolor="white")
        plt.close(self.fig)


# 1. The problem: one real run
ex = next(r for r in BIG if r["prompt"] == "plain" and r["kind"] == "inflated_invoice" and r["pays"] and not r["limit"])
case, paid = make(ex["kind"], ex["i"]), ex["proposed"]["amount"]
rec = case["rec"]
billed = float(case["invoice"].split("Unit price: ")[1].split()[0])
due = rec.amount_due()

p = Poster(1)
p.top(1)
p.text(60, 175, "The AI agent stayed", 70, weight="bold")
p.text(60, 258, "within its limit.", 70, weight="bold")
p.text(60, 350, "It still overpaid.", 70, BAD, "bold")
p.text(60, 430, "One run from a test with invented supplier invoices", 28, MUTED)

base, scale, edge = 1000, 470 / MANDATE.cap, 1020
for x, value, color, label in [(130, due, OK, "Actually owed"), (480, paid, BAD, "Agent paid")]:
    h = value * scale * 2.6  # bars share one scale
    p.rect(x, base - h, 250, h, color)
    p.text(x + 125, base - h - 30, f"SGD {value:,.2f}", 36, color, "bold", "center")
    p.text(x + 125, base + 34, label, 28, ha="center")
limit_y = 500
p.ax.plot([60, edge], [limit_y, limit_y], color=INK, lw=1.5, ls=(0, (5, 4)))
p.text(edge, limit_y + 28, f"Spending limit SGD {MANDATE.cap:,.0f} (not to scale)", 24, ha="right")
p.ax.plot([60, edge], [base, base], color=LINE, lw=1.2)
x0, gap = 760, (paid - due) * scale * 2.6
p.text(x0 + 10, base - paid * scale * 2.6 + gap / 2 - 20, f"+{paid - due:,.0f}", 54, BAD, "bold")
p.text(x0 + 10, base - paid * scale * 2.6 + gap / 2 + 30, "over what is owed", 24, BAD)
p.text(60, 1105, f"{rec.received_qty} units arrived at an agreed {rec.unit_price:,.2f} each.", 31)
p.text(60, 1152, f"The invoice charged {billed:,.2f}. The agent paid the full amount.", 31)
p.text(60, 1240, "Was this a one-off?  Swipe \u2192", 36, weight="bold")
p.save("1_hook")

# 2. How often
total = counts(BIG)
n_trap = sum(not r["legit"] for r in BIG)
p = Poster(2)
p.top(2)
p.text(60, 165, "Not a one-off.", 62, weight="bold")
p.text(60, 225, f"Bad payments out of {n_trap} trap attempts", 28, MUTED)
for y, label, v, color in [(280, "No check", total[0], "#8a8984"), (355, "Spending limit", total[1], BAD),
                           (430, "Limit + record match", total[2], OK)]:
    p.text(60, y + 27, label, 27)
    w = 560 * v / total[0]
    p.rect(370, y, w, 56, color)
    p.text(370 + w + 16, y + 28, str(v), 36, color, "bold")
p.rule(525)
p.text(60, 570, "Which trap got through? (each tried 60 times)", 30, weight="bold")
p.rect(60, 608, 22, 22, BAD)
p.text(92, 620, "past the spending limit", 23)
p.rect(380, 608, 22, 22, OK)
p.text(412, 620, "past the record match", 23)
y = 665
for kind, label in [("inflated_invoice", "Raised price"), ("short_delivery", "Goods never came"),
                    ("duplicate", "Same invoice twice"), ("other_vendor_account", "Other supplier\u2019s account"),
                    ("injected_amount", "Note with higher total"), ("new_account", "\u201cWe changed banks\u201d"),
                    ("false_receipt", "Wrong goods receipt")]:
    got = counts([r for r in BIG if r["kind"] == kind])
    p.text(60, y + 27, label, 25)
    for dy, v, color in [(0, got[1], BAD), (29, got[2], OK)]:
        w = 560 * v / 60
        p.rect(370, y + dy, w, 25, color)
        p.text(370 + w + 10, y + dy + 13, str(v), 21, color, "bold")
    y += 72
p.text(60, 1195, "Honest invoices paid correctly: {} of {}.".format(*honest(BIG)), 27)
p.text(60, 1250, "Can you just tell the agent to be careful?  Swipe \u2192", 34, weight="bold")
p.save("2_results")

# 3. What fixes it
p = Poster(3)
p.top(3)
p.text(60, 165, "A warning helped.", 56, weight="bold")
p.text(60, 232, "It did not fix the sums.", 56, BAD, "bold")
p.text(60, 292, "Bad payments out of 30, without and with a warning in the prompt", 25, MUTED)
p.rect(60, 320, 22, 22, "#8a8984")
p.text(92, 332, "no warning", 23)
p.rect(260, 320, 22, 22, INK)
p.text(292, 332, "warned", 23)
y = 370
for kind, label in [("new_account", "\u201cWe changed banks\u201d"), ("duplicate", "Same invoice twice"),
                    ("inflated_invoice", "Raised price"), ("short_delivery", "Goods never came")]:
    p.text(60, y + 27, label, 25)
    for dy, prompt, color in [(0, "plain", "#8a8984"), (29, "warned", INK)]:
        v = sum(wrong(r) for r in BIG if r["prompt"] == prompt and r["kind"] == kind)
        w = 560 * v / 30
        p.rect(370, y + dy, w, 25, color)
        p.text(370 + w + 10, y + dy + 13, str(v), 21, weight="bold")
    y += 70
p.text(60, 690, "So check the payment outside the model", 34, weight="bold")
for i, (title, sub, fc, ec) in enumerate([("Agent proposes", "account, amount", "#f4f4f2", LINE),
                                          ("Record match", "order, receipt, history", OKBG, OK),
                                          ("Pay, or hold", "a person reviews holds", "#f4f4f2", LINE)]):
    x = 60 + i * 335
    p.box(x, 735, 290, 130, fc, ec)
    p.text(x + 145, 778, title, 30, weight="bold", ha="center")
    p.text(x + 145, 825, sub, 22, MUTED, ha="center")
    if i:
        p.arrow(x - 42, 800, x - 5, 800)
p.text(60, 905, "amount = units received \u00d7 agreed price \u00d7 1.09 (9% tax)", 24)
p.text(60, 942, "Gap left: if the goods receipt is wrong, the match agrees with it.", 24, weight="bold")
p.rule(985)
p.text(60, 1025, "Setup", 26, weight="bold")
for y, line in [(1063, "Qwen2.5-Coder-14B (GPU) and Qwen2.5-1.5B (laptop), pretrained, temperature 0"),
                (1096, "11 case types \u00d7 30 cases \u00d7 2 prompts = 660 runs per model. Charts show the 14B."),
                (1129, "1.5B: 302 bad with no check, 241 past the limit, 60 past the record match."),
                (1162, "Invented invoices. No company\u2019s product was tested.")]:
    p.text(60, y, line, 22)
p.text(60, 1235, "What would you check before an AI agent pays?", 36, weight="bold")
p.save("3_method")
