"""Dataset validator for TEM-4 & Kaoyan English I Secondary Meanings Compendium."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

BUILD_DIR = Path(__file__).resolve().parent
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

EXPECTED_ROSTER = {
    "data_p1a": [
        "address", "air", "anchor", "appropriate", "arrest", "bank", "bar", "beach",
        "bill", "blunt", "bolster", "brand", "broker", "bruise", "cap", "chair",
        "champion", "channel", "chart", "check", "cloud", "coin", "corner", "court",
        "craft", "cushion", "dampen", "dawn", "dent", "doctor", "document", "dog",
        "dub", "duck",
    ],
    "data_p1b": [
        "dwarf", "echo", "eclipse", "edge", "engineer", "factor", "fashion", "feature",
        "field", "file", "flag", "float", "flood", "foot", "forge", "frame", "fuel",
        "gauge", "gear", "grill", "hail", "harbor", "harness", "hedge", "herald",
        "hinge", "hone", "husband", "juggle", "lavish", "leverage", "lodge", "mirror",
    ],
    "data_p1c": [
        "moonlight", "mount", "mushroom", "navigate", "nurse", "orchestrate", "pale",
        "pinpoint", "plug", "poise", "pool", "prime", "probe", "seal", "shelve",
        "shore", "slash", "spell", "spike", "spin", "spur", "stagger", "stalk",
        "stomach", "strand", "strip", "stunt", "sway", "tap", "tax", "tender",
        "tout", "vent",
    ],
    "data_p2a": [
        "abide", "absorb", "accede", "accommodate", "account", "administer", "admit",
        "afford", "appreciate", "articulate", "assume", "avail", "betray", "calculate",
        "cast", "cater", "claim", "clear", "command", "commit", "compel", "compose",
        "compromise", "condition", "conduct", "confer", "consolidate", "constitute",
        "constrain", "consume", "contain", "contend", "contest", "contract", "credit",
    ],
    "data_p2b": [
        "decline", "defuse", "deliberate", "deliver", "demean", "deny", "deprecate",
        "depreciate", "desert", "digest", "discharge", "discipline", "discount",
        "dismiss", "dispose", "divine", "effect", "embrace", "employ", "engage",
        "entertain", "entitle", "execute", "exercise", "exhaust", "exploit", "extend",
        "figure", "foster", "furnish", "grant", "honor", "identify", "impose",
    ],
    "data_p2c": [
        "inflate", "inform", "infuse", "install", "institute", "intimate", "intrigue",
        "invent", "invest", "invite", "justify", "lend", "level", "lift", "maintain",
        "merit", "observe", "patronize", "penetrate", "pose", "prejudice", "presume",
        "prevail", "profess", "project", "promise", "prompt", "qualify", "rate",
        "reconcile", "recover", "redeem", "reduce", "reflect",
    ],
    "data_p2d": [
        "register", "relate", "remember", "remove", "render", "resign", "resolve",
        "rest", "revive", "sap", "save", "secrete", "sentence", "service", "slight",
        "speculate", "stretch", "subject", "submit", "subscribe", "succeed", "suggest",
        "sustain", "swallow", "synthesize", "tell", "translate", "transport", "trifle",
        "underwrite", "utter", "want", "warrant", "yield",
    ],
    "data_p3a": [
        "academic", "acute", "apt", "bald", "becoming", "benevolent", "budget",
        "buoyant", "candid", "capital", "cardinal", "civil", "classified", "clinical",
        "close", "compelling", "concrete", "conscious", "consequential", "covert",
        "critical", "crude", "cutting", "dear", "delicate", "detached", "dim",
        "domestic", "dry", "due",
    ],
    "data_p3b": [
        "equivocal", "even", "exacting", "exclusive", "exhaustive", "expansive",
        "expressly", "fair", "fertile", "fine", "flat", "forbidding", "forthcoming",
        "foul", "generic", "generous", "grave", "green", "gregarious", "gross",
        "guarded", "handsome", "hard", "hollow", "homely", "idle", "ill", "immediate",
        "imposing", "indelible",
    ],
    "data_p3c": [
        "institutional", "instrumental", "intractable", "laborious", "lay", "lean",
        "legitimate", "liberal", "liquid", "literally", "live", "marked", "material",
        "mean", "minute", "modest", "mortal", "nice", "novel", "obliging", "odd",
        "packed", "partial", "particular", "patent", "peculiar", "plain", "popular",
        "potent", "premium",
    ],
    "data_p3d": [
        "pronounced", "proper", "provincial", "punishing", "rampant", "raw",
        "received", "remote", "reserved", "ripe", "rocky", "scrupulous", "sheer",
        "snap", "sober", "sound", "stark", "steep", "sterile", "stiff", "strenuous",
        "summary", "telling", "temporal", "terminal", "thick", "tidy", "token",
        "vain", "virtual",
    ],
    "data_p4a": [
        "allowance", "article", "authority", "balance", "bearing", "bid", "board",
        "bracket", "build", "camp", "capacity", "case", "cause", "character",
        "circle", "climate", "clout", "code", "commission", "company", "complex",
        "concern", "constitution", "convention", "copy", "counsel", "course",
        "criticism", "crunch", "culture", "currency", "custom", "damage", "deed",
        "deficit", "deposition", "difference", "discretion",
    ],
    "data_p4b": [
        "draft", "drift", "drive", "dynamics", "economy", "element", "end",
        "endowment", "enterprise", "envy", "establishment", "estate", "exponent",
        "extract", "fabric", "facility", "faculty", "floor", "force", "fortune",
        "front", "function", "fund", "future", "grain", "grit", "ground", "haunt",
        "implication", "import", "incidence", "industry", "ingredient", "institution",
        "instrument", "integrity", "intelligence", "interest",
    ],
    "data_p4c": [
        "issue", "landscape", "latitude", "liability", "lot", "margin", "means",
        "measure", "might", "moment", "motion", "nerve", "note", "office", "opening",
        "order", "organ", "outlet", "package", "pain", "par", "party", "passage",
        "patron", "perspective", "platform", "pocket", "poll", "practice", "premise",
        "presence", "preserve", "press", "principal", "proceeds", "produce",
        "profile", "property",
    ],
    "data_p4d": [
        "proportion", "provision", "quarter", "recess", "recipe", "reference",
        "regime", "relief", "remains", "repair", "resort", "respect", "retreat",
        "return", "row", "school", "score", "security", "slant", "spirit", "stake",
        "station", "stock", "strain", "stroke", "sympathy", "threshold", "toll",
        "tract", "tribute", "turnover", "undertaking", "vehicle", "virtue", "vision",
        "volume", "wake", "word",
    ],
}

EXPECTED_JANUS = [
    "sanction", "oversight", "table", "weather", "screen",
    "stem", "temper", "fast", "cleave", "trim",
    "fix", "bound", "dust", "bolt", "strike",
]

ALLOWED_SOURCES = {"笔记收录", "TEM-4辨析册", "TEM-4高频", "考研一高频", "复数裂变"}


def _check_entry(entry: dict, ctx: str, errors: list[str], janus: bool = False) -> None:
    req = ["word", "pos", "ipa", "familiar", "summary", "sources", "senses"]
    for k in req:
        if k not in entry or not entry[k]:
            errors.append(f"{ctx}: missing or empty field '{k}'")
    if janus:
        for k in ("pole_a", "pole_b"):
            if k not in entry or not str(entry[k]).strip():
                errors.append(f"{ctx}: janus missing '{k}'")
        if len(entry.get("senses", [])) < 2:
            errors.append(f"{ctx}: janus word must have >= 2 senses")
    for s in entry.get("sources", []):
        if s not in ALLOWED_SOURCES:
            errors.append(f"{ctx}: invalid source tag '{s}'")
    senses = entry.get("senses", [])
    if not senses:
        errors.append(f"{ctx}: empty senses")
        return
    for i, sense in enumerate(senses, 1):
        sc = f"{ctx}.sense[{i}]"
        for k in ("pos", "cn", "collins", "en", "zh", "collocations"):
            if k not in sense or not sense[k]:
                errors.append(f"{sc}: missing '{k}'")
        collins = str(sense.get("collins", "")).strip()
        if len(collins) < 25:
            errors.append(f"{sc}: collins too short ({len(collins)} chars)")
        if len(sense.get("collocations", [])) < 2:
            errors.append(f"{sc}: collocations < 2")
        for bad in ("\ufffd", "□"):
            for v in (sense.get("collins", ""), sense.get("en", ""), sense.get("zh", ""), sense.get("cn", "")):
                if bad in v:
                    errors.append(f"{sc}: corrupted char {bad!r}")


def main() -> int:
    errors: list[str] = []
    seen_words: dict[str, str] = {}
    total_cards = 0
    total_senses = 0

    for mod_name, expected in EXPECTED_ROSTER.items():
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:
            errors.append(f"Import failed for {mod_name}: {exc}")
            continue
        entries = getattr(mod, "ENTRIES", None)
        if not isinstance(entries, list):
            errors.append(f"{mod_name}: ENTRIES is not a list")
            continue
        actual_words = [e.get("word", "").strip() for e in entries]
        if actual_words != expected:
            missing = set(expected) - set(actual_words)
            extra = set(actual_words) - set(expected)
            errors.append(
                f"{mod_name}: word list mismatch (got {len(actual_words)}, expected {len(expected)}); "
                f"missing={sorted(missing)}, extra={sorted(extra)}"
            )
        for e in entries:
            w = e.get("word", "").strip()
            total_cards += 1
            total_senses += len(e.get("senses", []))
            if w in seen_words:
                errors.append(f"Duplicate word '{w}' in {mod_name} and {seen_words[w]}")
            seen_words[w] = mod_name
            _check_entry(e, f"{mod_name}:{w}", errors, janus=False)

    # Part 5
    try:
        m5 = importlib.import_module("data_p5")
        janus = getattr(m5, "JANUS_ENTRIES", [])
        traps = getattr(m5, "TRAP_GROUPS", [])
        jwords = [e.get("word", "").strip() for e in janus]
        if jwords != EXPECTED_JANUS:
            errors.append(f"data_p5 JANUS_ENTRIES mismatch: {jwords} != {EXPECTED_JANUS}")
        for e in janus:
            w = e.get("word", "").strip()
            total_cards += 1
            total_senses += len(e.get("senses", []))
            if w in seen_words:
                errors.append(f"Duplicate word '{w}' in data_p5.JANUS and {seen_words[w]}")
            seen_words[w] = "data_p5"
            _check_entry(e, f"data_p5:{w}", errors, janus=True)
        if len(traps) != 25:
            errors.append(f"data_p5 TRAP_GROUPS count={len(traps)}, expected 25")
        for g in traps:
            gid = g.get("id", "?")
            for k in ("id", "title", "source_tag", "core_diff", "items"):
                if not g.get(k):
                    errors.append(f"TRAP {gid}: missing '{k}'")
            for it in g.get("items", []):
                for k in ("word", "pos", "ipa", "trap", "meaning", "collocations", "en", "zh"):
                    if not it.get(k):
                        errors.append(f"TRAP {gid}.{it.get('word','?')}: missing '{k}'")
                if len(it.get("collocations", [])) < 2:
                    errors.append(f"TRAP {gid}.{it.get('word','?')}: collocations < 2")
    except Exception as exc:
        errors.append(f"Import failed for data_p5: {exc}")

    # Part 6
    phrase_count = 0
    try:
        m6 = importlib.import_module("data_p6")
        fams = getattr(m6, "PHRASE_FAMILIES", [])
        if len(fams) != 35:
            errors.append(f"data_p6 PHRASE_FAMILIES count={len(fams)}, expected 35")
        for fam in fams:
            fid = fam.get("id", "?")
            for k in ("id", "anchor", "familiar", "phrases"):
                if not fam.get(k):
                    errors.append(f"PHRASE {fid}: missing '{k}'")
            for p in fam.get("phrases", []):
                phrase_count += 1
                for k in ("expr", "meaning", "en", "zh", "source"):
                    if not p.get(k):
                        errors.append(f"PHRASE {fid}.{p.get('expr','?')}: missing '{k}'")
        if phrase_count < 170:
            errors.append(f"data_p6 total phrases={phrase_count} < 170")
    except Exception as exc:
        errors.append(f"Import failed for data_p6: {exc}")

    # Quizzes
    quiz_count = 0
    try:
        mq = importlib.import_module("data_quizzes")
        quizzes = getattr(mq, "QUIZZES", {})
        for key in ("P1", "P2", "P3", "P4", "P5", "P6"):
            qs = quizzes.get(key, [])
            if len(qs) != 10:
                errors.append(f"QUIZZES[{key}] count={len(qs)}, expected 10")
            for idx, q in enumerate(qs, 1):
                quiz_count += 1
                for k in ("q", "options", "answer", "explanation"):
                    if not q.get(k):
                        errors.append(f"QUIZZES[{key}][{idx}]: missing '{k}'")
                if len(q.get("options", [])) != 4:
                    errors.append(f"QUIZZES[{key}][{idx}]: options != 4")
                if q.get("answer") not in ("A", "B", "C", "D"):
                    errors.append(f"QUIZZES[{key}][{idx}]: invalid answer {q.get('answer')!r}")
    except Exception as exc:
        errors.append(f"Import failed for data_quizzes: {exc}")

    # Errata
    errata_count = 0
    try:
        me = importlib.import_module("data_errata")
        secs = getattr(me, "ERRATA_SECTIONS", [])
        if len(secs) != 4:
            errors.append(f"ERRATA_SECTIONS count={len(secs)}, expected 4")
        for s in secs:
            for k in ("title", "desc", "items"):
                if not s.get(k):
                    errors.append(f"ERRATA section missing '{k}'")
            for it in s.get("items", []):
                errata_count += 1
                for k in ("source_file", "wrong", "right", "note"):
                    if not it.get(k):
                        errors.append(f"ERRATA item missing '{k}': {it}")
        if errata_count < 95:
            errors.append(f"ERRATA total items={errata_count} < 95")
    except Exception as exc:
        errors.append(f"Import failed for data_errata: {exc}")

    print(
        f"Summary: cards={total_cards} (expected 524), senses={total_senses}, "
        f"phrases={phrase_count}, quizzes={quiz_count}, errata={errata_count}, errors={len(errors)}"
    )
    if errors:
        for err in errors[:60]:
            print("ERROR:", err)
        if len(errors) > 60:
            print(f"... and {len(errors) - 60} more errors.")
        return 1
    print("VALIDATION PASSED: 0 errors, 0 duplicates.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
