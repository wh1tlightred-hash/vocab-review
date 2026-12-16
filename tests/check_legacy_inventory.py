"""Regression-check the data published before the owner workspace upgrade."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

class Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes = Counter()
        self.questions = []
    def handle_starttag(self, tag, attr):
        values = dict(attr)
        if not values.get("class"):
            return
        names = values["class"].split()
        self.classes.update(names)
        if "quiz-card" in names:
            self.questions.append(values.get("data-qid"))

root = Path(__file__).resolve().parent.parent
legacy = next(root.glob("TEM4*.html"))
p = Inventory()
p.feed(legacy.read_text(encoding="utf-8"))
expected = {"word-card": 524, "trap-item": 657, "phrase-row": 175, "quiz-card": 210, "errata-row": 207}
for name, count in expected.items():
    actual = p.classes[name]
    assert actual >= count, f"{name}: expected at least {count}, got {actual}"
assert None not in p.questions and len(set(p.questions)) == len(p.questions), "Question IDs must be present and unique"
assert sum(q.startswith("q50-") for q in p.questions) >= 150
print("Legacy inventory OK:", {name: p.classes[name] for name in expected})
