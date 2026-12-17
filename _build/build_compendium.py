"""Build script for TEM-4 & Kaoyan English I Secondary Meanings Compendium.

Imports all validated data modules from _build/ and generates:
1. ../TEM4与考研英语一熟词僻义词汇全集.html (self-contained interactive HTML)
2. ../TEM4与考研英语一熟词僻义词汇全集.md (complete Markdown compendium)
"""
from __future__ import annotations

import html
import importlib
import re
import sys
from pathlib import Path

BUILD_DIR = Path(__file__).resolve().parent
OUT_DIR = BUILD_DIR.parent
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

HTML_OUT = OUT_DIR / "TEM4与考研英语一熟词僻义词汇全集.html"
MD_OUT = OUT_DIR / "TEM4与考研英语一熟词僻义词汇全集.md"

SOURCE_FILTERS = [
    "全部",
    "笔记收录",
    "TEM-4辨析册",
    "TEM-4高频",
    "考研一高频",
    "复数裂变",
    "TEM-4高频100组",
    "TEM-4偏难50组",
]

PARTS_SPEC = [
    {
        "id": "part1",
        "title": "Part 1 名动转化与具体到抽象",
        "short": "Part 1 名动转化",
        "desc": "高频基础名词/形容词向动词的跨词性转化，以及具体物理动作向抽象语境的延伸（100词）。",
        "subparts": [
            ("p1a", "P1A · address – duck", "data_p1a"),
            ("p1b", "P1B · dwarf – mirror", "data_p1b"),
            ("p1c", "P1C · moonlight – vent", "data_p1c"),
        ],
    },
    {
        "id": "part2",
        "title": "Part 2 熟词僻义动词精讲",
        "short": "Part 2 熟词僻义动词",
        "desc": "真题高频多义动词的核心熟义与高难僻义对比、柯林斯释义及真题语境例句（137词）。",
        "subparts": [
            ("p2a", "P2A · abide – credit", "data_p2a"),
            ("p2b", "P2B · decline – impose", "data_p2b"),
            ("p2c", "P2C · inflate – reflect", "data_p2c"),
            ("p2d", "P2D · register – yield", "data_p2d"),
        ],
    },
    {
        "id": "part3",
        "title": "Part 3 熟词僻义形容词精讲",
        "short": "Part 3 熟词僻义形容词",
        "desc": "阅读与完形中最易按“初中/高中熟义”误译的高频形容词（120词）。",
        "subparts": [
            ("p3a", "P3A · academic – due", "data_p3a"),
            ("p3b", "P3B · equivocal – indelible", "data_p3b"),
            ("p3c", "P3C · institutional – premium", "data_p3c"),
            ("p3d", "P3D · pronounced – virtual", "data_p3d"),
        ],
    },
    {
        "id": "part4",
        "title": "Part 4 熟词僻义名词与复数裂变",
        "short": "Part 4 名词与复数裂变",
        "desc": "抽象名词的具象/专业义项及加 -s 后的“复数裂变”新义（152词）。",
        "subparts": [
            ("p4a", "P4A · allowance – discretion", "data_p4a"),
            ("p4b", "P4B · draft – interest", "data_p4b"),
            ("p4c", "P4C · issue – property", "data_p4c"),
            ("p4d", "P4D · proportion – word", "data_p4d"),
        ],
    },
]

QUIZ_PART_NAMES = {
    "P1": "Part 1 名动转化自测",
    "P2": "Part 2 熟词僻义动词自测",
    "P3": "Part 3 熟词僻义形容词自测",
    "P4": "Part 4 名词与复数裂变自测",
    "P5": "Part 5 正反同词与形近辨析自测",
    "P6": "Part 6 核心短语家族自测",
}


def esc(value: object) -> str:
    """HTML-escape any value safely."""
    return html.escape(str(value), quote=True)


def load_all_data() -> dict:
    """Import all dataset modules and compute summary statistics."""
    parts = []
    total_cards = 0
    total_senses = 0
    source_counts: dict[str, int] = {s: 0 for s in SOURCE_FILTERS if s != "全部"}

    for pspec in PARTS_SPEC:
        subparts_data = []
        part_word_count = 0
        for sp_id, sp_title, mod_name in pspec["subparts"]:
            mod = importlib.import_module(mod_name)
            entries = getattr(mod, "ENTRIES")
            part_word_count += len(entries)
            total_cards += len(entries)
            for e in entries:
                total_senses += len(e.get("senses", []))
                for src in e.get("sources", []):
                    if src in source_counts:
                        source_counts[src] += 1
            subparts_data.append({
                "id": sp_id,
                "title": sp_title,
                "mod_name": mod_name,
                "entries": entries,
            })
        parts.append({
            **pspec,
            "word_count": part_word_count,
            "subparts": subparts_data,
        })

    m5 = importlib.import_module("data_p5")
    janus_entries = getattr(m5, "JANUS_ENTRIES")
    trap_groups = getattr(m5, "TRAP_GROUPS")
    total_cards += len(janus_entries)
    for e in janus_entries:
        total_senses += len(e.get("senses", []))
        for src in e.get("sources", []):
            if src in source_counts:
                source_counts[src] += 1

    m6 = importlib.import_module("data_p6")
    phrase_families = getattr(m6, "PHRASE_FAMILIES")
    phrase_count = sum(len(f.get("phrases", [])) for f in phrase_families)

    mq = importlib.import_module("data_quizzes")
    quizzes = getattr(mq, "QUIZZES")
    quiz_count = sum(len(quizzes.get(k, [])) for k in ("P1", "P2", "P3", "P4", "P5", "P6"))

    me = importlib.import_module("data_errata")
    errata_sections = getattr(me, "ERRATA_SECTIONS")
    errata_count = sum(len(s.get("items", [])) for s in errata_sections)

    mt100 = importlib.import_module("data_tem4_100")
    tem4_100_parts = getattr(mt100, "TEM4_100_PARTS")
    tem4_100_groups = getattr(mt100, "TEM4_100_GROUPS")
    tem4_100_words_count = sum(len(g.get("words", [])) for g in tem4_100_groups)

    mt50 = importlib.import_module("data_tem4_50")
    tem4_50_parts = getattr(mt50, "TEM4_50_PARTS")
    tem4_50_groups = getattr(mt50, "TEM4_50_GROUPS")
    tem4_50_words_count = sum(len(g.get("words", [])) for g in tem4_50_groups)
    tem4_50_senses_count = sum(len(w.get("senses", [])) for g in tem4_50_groups for w in g.get("words", []))
    tem4_50_quizzes_count = sum(len(g.get("quizzes", [])) for g in tem4_50_groups)

    return {
        "parts": parts,
        "janus_entries": janus_entries,
        "trap_groups": trap_groups,
        "phrase_families": phrase_families,
        "quizzes": quizzes,
        "errata_sections": errata_sections,
        "tem4_100_parts": tem4_100_parts,
        "tem4_100_groups": tem4_100_groups,
        "tem4_50_parts": tem4_50_parts,
        "tem4_50_groups": tem4_50_groups,
        "stats": {
            "total_cards": total_cards,
            "total_senses": total_senses,
            "janus_count": len(janus_entries),
            "trap_groups_count": len(trap_groups),
            "trap_items_count": sum(len(g.get("items", [])) for g in trap_groups),
            "phrase_families_count": len(phrase_families),
            "phrase_count": phrase_count,
            "quiz_count": quiz_count,
            "errata_sections_count": len(errata_sections),
            "errata_count": errata_count,
            "tem4_100_groups_count": len(tem4_100_groups),
            "tem4_100_words_count": tem4_100_words_count,
            "tem4_50_groups_count": len(tem4_50_groups),
            "tem4_50_words_count": tem4_50_words_count,
            "tem4_50_senses_count": tem4_50_senses_count,
            "tem4_50_quizzes_count": tem4_50_quizzes_count,
            "source_counts": source_counts,
        },
    }


def _entry_search_text(entry: dict) -> str:
    chunks = [
        entry.get("word", ""),
        entry.get("pos", ""),
        entry.get("familiar", ""),
        entry.get("summary", ""),
        entry.get("pole_a", ""),
        entry.get("pole_b", ""),
    ]
    for s in entry.get("senses", []):
        chunks.extend([
            s.get("cn", ""),
            s.get("collins", ""),
            s.get("en", ""),
            s.get("zh", ""),
            " ".join(s.get("collocations", [])),
        ])
    return " ".join(chunks).lower()


def _source_badge_cls(src: str) -> str:
    mapping = {
        "笔记收录": "src-note",
        "TEM-4辨析册": "src-tem4-diff",
        "TEM-4高频": "src-tem4",
        "考研一高频": "src-kaoyan",
        "复数裂变": "src-plural",
        "TEM-4高频100组": "src-tem4-100",
        "TEM-4偏难50组": "src-tem4-50",
    }
    return mapping.get(src, "src-default")


def _render_ipa_html(ipa: str) -> str:
    """Render IPA string, masking any inline Chinese disambiguation notes in recitation mode."""
    parts = re.split(r"(\([^)]*[\u4e00-\u9fff][^)]*\))", str(ipa))
    out = []
    for p in parts:
        if not p:
            continue
        if re.search(r"[\u4e00-\u9fff]", p):
            out.append(f'<span class="zh-mask zh-mask-chip" tabindex="0">{esc(p)}</span>')
        else:
            out.append(esc(p))
    return "".join(out)


def _split_collocation(coll: str) -> tuple[str, str]:
    """Split an English+Chinese collocation chip into (en_part, zh_part)."""
    m = re.search(r"(?:（(?=[\u4e00-\u9fff])|……(?=[\u4e00-\u9fff])|[\u4e00-\u9fff])", coll)
    if not m:
        return coll.strip(), ""
    idx = m.start()
    return coll[:idx].strip(), coll[idx:].strip()


def _render_coll_chip(coll: str) -> str:
    """Render a collocation chip with masked Chinese translation for recitation mode."""
    en_part, zh_part = _split_collocation(coll)
    if en_part and zh_part:
        return (
            f'<span class="coll-chip">'
            f'<span class="coll-en">{esc(en_part)}</span> '
            f'<span class="coll-zh zh-mask zh-mask-chip" tabindex="0">{esc(zh_part)}</span>'
            f'</span>'
        )
    if zh_part:
        return f'<span class="coll-chip"><span class="coll-zh zh-mask zh-mask-chip" tabindex="0">{esc(zh_part)}</span></span>'
    return f'<span class="coll-chip"><span class="coll-en">{esc(en_part)}</span></span>'


def _render_word_card_html(entry: dict, janus: bool = False) -> str:
    sources = entry.get("sources", [])
    sources_attr = esc(",".join(sources))
    search_attr = esc(_entry_search_text(entry))
    badges = "".join(
        f'<span class="badge {_source_badge_cls(s)}">{esc(s)}</span>'
        for s in sources
    )

    poles_html = ""
    if janus:
        poles_html = (
            '<div class="janus-poles">'
            f'<div class="pole pole-a"><span class="pole-label">极 A</span><span class="zh-mask zh-mask-line" tabindex="0">{esc(entry.get("pole_a", ""))}</span></div>'
            f'<div class="pole pole-b"><span class="pole-label">极 B</span><span class="zh-mask zh-mask-line" tabindex="0">{esc(entry.get("pole_b", ""))}</span></div>'
            "</div>"
        )

    senses_html = []
    for idx, sense in enumerate(entry.get("senses", []), 1):
        colls = "".join(_render_coll_chip(c) for c in sense.get("collocations", []))
        senses_html.append(
            f'<div class="sense-block">'
            f'  <div class="sense-head">'
            f'    <span class="sense-idx">{idx}</span>'
            f'    <span class="sense-pos">{esc(sense.get("pos", ""))}</span>'
            f'    <span class="sense-cn zh-mask zh-mask-line" tabindex="0">{esc(sense.get("cn", ""))}</span>'
            f'  </div>'
            f'  <div class="sense-collins"><strong>Collins:</strong> {esc(sense.get("collins", ""))}</div>'
            f'  <div class="sense-example">'
            f'    <div class="ex-en">{esc(sense.get("en", ""))}</div>'
            f'    <div class="ex-zh zh-mask zh-mask-line" tabindex="0">{esc(sense.get("zh", ""))}</div>'
            f'  </div>'
            f'  <div class="sense-colls">{colls}</div>'
            f'</div>'
        )

    card_cls = "word-card janus-card filter-item" if janus else "word-card filter-item"
    return (
        f'<article class="{card_cls}" data-kind="word" data-sources="{sources_attr}" data-search="{search_attr}">'
        f'  <header class="card-header">'
        f'    <div class="word-title-row">'
        f'      <h4 class="word-headword">{esc(entry.get("word", ""))}</h4>'
        f'      <span class="word-pos">{esc(entry.get("pos", ""))}</span>'
        f'      <span class="word-ipa">{_render_ipa_html(entry.get("ipa", ""))}</span>'
        f'    </div>'
        f'    <div class="badge-row">'
        f'      {badges}'
        f'      <button type="button" class="reveal-btn" onclick="toggleContainerMask(this, \'.word-card\')">👁 中文</button>'
        f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.word-card\')">▾ 语境</button>'
        f'    </div>'
        f'  </header>'
        f'  <div class="familiar-row"><span class="label-muted">熟义</span> <span class="zh-mask zh-mask-line" tabindex="0">{esc(entry.get("familiar", ""))}</span></div>'
        f'  <div class="summary-row"><span class="label-accent">僻义核心</span> <span class="zh-mask zh-mask-line" tabindex="0">{esc(entry.get("summary", ""))}</span></div>'
        f'  {poles_html}'
        f'  <div class="senses-list">{"".join(senses_html)}</div>'
        f'</article>'
    )


def _render_trap_group_html(group: dict) -> str:
    src = group.get("source_tag", "")
    chunks = [group.get("id", ""), group.get("title", ""), group.get("core_diff", ""), src]
    items_html = []
    for it in group.get("items", []):
        chunks.extend([
            it.get("word", ""),
            it.get("trap", ""),
            it.get("meaning", ""),
            it.get("en", ""),
            it.get("zh", ""),
            " ".join(it.get("collocations", [])),
        ])
        colls = "".join(_render_coll_chip(c) for c in it.get("collocations", []))
        items_html.append(
            f'<div class="trap-item">'
            f'  <div class="trap-item-head">'
            f'    <div class="trap-head-left">'
            f'      <span class="trap-word">{esc(it.get("word", ""))}</span>'
            f'      <span class="word-pos">{esc(it.get("pos", ""))}</span>'
            f'      <span class="word-ipa">{_render_ipa_html(it.get("ipa", ""))}</span>'
            f'    </div>'
            f'    <div class="item-actions">'
            f'      <button type="button" class="reveal-btn reveal-btn-sm" onclick="toggleContainerMask(this, \'.trap-item\')">👁</button>'
            f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-item\')">▾ 语境</button>'
            f'    </div>'
            f'  </div>'
            f'  <div class="trap-meaning zh-mask zh-mask-line" tabindex="0">{esc(it.get("meaning", ""))}</div>'
            f'  <div class="trap-warn"><strong>易混点：</strong><span class="zh-mask zh-mask-line" tabindex="0">{esc(it.get("trap", ""))}</span></div>'
            f'  <div class="sense-example">'
            f'    <div class="ex-en">{esc(it.get("en", ""))}</div>'
            f'    <div class="ex-zh zh-mask zh-mask-line" tabindex="0">{esc(it.get("zh", ""))}</div>'
            f'  </div>'
            f'  <div class="sense-colls">{colls}</div>'
            f'</div>'
        )
    search_attr = esc(" ".join(chunks).lower())
    return (
        f'<article class="trap-card filter-item" data-kind="trap" data-sources="{esc(src)}" data-search="{search_attr}">'
        f'  <header class="card-header">'
        f'    <div class="word-title-row">'
        f'      <span class="group-id">{esc(group.get("id", "").upper())}</span>'
        f'      <h4 class="trap-title">{esc(group.get("title", ""))}</h4>'
        f'    </div>'
        f'    <div class="badge-row">'
        f'      <span class="badge {_source_badge_cls(src)}">{esc(src)}</span>'
        f'      <button type="button" class="reveal-btn" onclick="toggleContainerMask(this, \'.trap-card\')">👁 整组</button>'
        f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-card\')">▾ 总纲</button>'
        f'    </div>'
        f'  </header>'
        f'  <div class="core-diff"><strong>辨析总纲：</strong><span class="zh-mask zh-mask-line" tabindex="0">{esc(group.get("core_diff", ""))}</span></div>'
        f'  <div class="trap-items-grid">{"".join(items_html)}</div>'
        f'</article>'
    )


def _render_phrase_family_html(fam: dict) -> str:
    sources_set = []
    chunks = [fam.get("id", ""), fam.get("anchor", ""), fam.get("familiar", "")]
    rows_html = []
    for p in fam.get("phrases", []):
        psrc = p.get("source", "")
        if psrc and psrc not in sources_set:
            sources_set.append(psrc)
        chunks.extend([p.get("expr", ""), p.get("meaning", ""), p.get("en", ""), p.get("zh", ""), psrc])
        rows_html.append(
            f'<div class="phrase-row">'
            f'  <div class="phrase-head">'
            f'    <span class="phrase-expr">{esc(p.get("expr", ""))}</span>'
            f'    <div class="item-actions">'
            f'      <span class="badge {_source_badge_cls(psrc)}">{esc(psrc)}</span>'
            f'      <button type="button" class="reveal-btn reveal-btn-sm" onclick="toggleContainerMask(this, \'.phrase-row\')">👁</button>'
            f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.phrase-row\')">▾ 例句</button>'
            f'    </div>'
            f'  </div>'
            f'  <div class="phrase-meaning zh-mask zh-mask-line" tabindex="0">{esc(p.get("meaning", ""))}</div>'
            f'  <div class="sense-example">'
            f'    <div class="ex-en">{esc(p.get("en", ""))}</div>'
            f'    <div class="ex-zh zh-mask zh-mask-line" tabindex="0">{esc(p.get("zh", ""))}</div>'
            f'  </div>'
            f'</div>'
        )
    search_attr = esc(" ".join(chunks).lower())
    sources_attr = esc(",".join(sources_set))
    return (
        f'<article class="phrase-card filter-item" data-kind="phrase" data-sources="{sources_attr}" data-search="{search_attr}">'
        f'  <header class="card-header">'
        f'    <div class="word-title-row">'
        f'      <span class="group-id">{esc(fam.get("id", ""))}</span>'
        f'      <h4 class="word-headword">{esc(fam.get("anchor", ""))}</h4>'
        f'      <span class="familiar-inline">熟义：<span class="zh-mask zh-mask-line" tabindex="0">{esc(fam.get("familiar", ""))}</span></span>'
        f'    </div>'
        f'    <div class="badge-row">'
        f'      <button type="button" class="reveal-btn" onclick="toggleContainerMask(this, \'.phrase-card\')">👁 整组</button>'
        f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.phrase-card\')">▾ 全例句</button>'
        f'    </div>'
        f'  </header>'
        f'  <div class="phrase-list">{"".join(rows_html)}</div>'
        f'</article>'
    )


def _render_quiz_card_html(
    qid: str,
    qnum: int,
    q_text: str,
    options: list,
    ans_letter: str,
    explanation: str,
    scope: str,
    strip_prefix: bool = True,
) -> str:
    """Render an interactive quiz card shared across quiz scopes."""
    letters = ("A", "B", "C", "D")
    opts_html = []
    for oidx, opt_text in enumerate(options):
        letter = letters[oidx]
        clean_opt = re.sub(r"^[A-D]\.\s*", "", str(opt_text)) if strip_prefix else str(opt_text)
        opts_html.append(
            f'<button type="button" class="quiz-opt" data-opt="{letter}" '
            f'onclick="answerQuiz(this, \'{esc(ans_letter)}\')">'
            f'<span class="opt-letter">{letter}.</span> '
            f'<span class="opt-text">{esc(clean_opt)}</span>'
            f'</button>'
        )
    return (
        f'<div class="quiz-card" data-qid="{esc(qid)}" data-quiz-scope="{esc(scope)}" data-answered="false">'
        f'  <div class="quiz-q"><span class="quiz-num">Q{qnum:02d}</span> {esc(q_text)}</div>'
        f'  <div class="quiz-opts">{"".join(opts_html)}</div>'
        f'  <div class="quiz-feedback" hidden>'
        f'    <div class="quiz-status"></div>'
        f'    <div class="quiz-exp"><strong>解析：</strong>{esc(explanation)}</div>'
        f'  </div>'
        f'</div>'
    )


def _render_quizzes_html(quizzes: dict) -> str:
    blocks = []
    q_global = 0
    for key in ("P1", "P2", "P3", "P4", "P5", "P6"):
        qs = quizzes.get(key, [])
        q_cards = []
        for idx, q in enumerate(qs, 1):
            q_global += 1
            q_cards.append(
                _render_quiz_card_html(
                    f"q-{key}-{idx}",
                    q_global,
                    q.get("q", ""),
                    q.get("options", []),
                    q.get("answer", "A"),
                    q.get("explanation", ""),
                    "main",
                    strip_prefix=False,
                )
            )
        blocks.append(
            f'<div class="quiz-group" id="quiz-{key.lower()}">'
            f'  <h3 class="subpart-title">{esc(QUIZ_PART_NAMES.get(key, key))}（{len(qs)}题）</h3>'
            f'  <div class="quiz-grid">{"".join(q_cards)}</div>'
            f'</div>'
        )
    return "".join(blocks)


def _render_tem4_100_html(parts: list, groups: list) -> str:
    """Render Part 7 (100 high-frequency TEM-4 discrimination groups, 394 words)."""
    src = "TEM-4高频100组"
    blocks = []
    for p_idx, part in enumerate(parts, 1):
        pid = part["id"]
        pgroups = [g for g in groups if g["part"] == pid]
        cards = []
        for g in pgroups:
            chunks = [g["code"], g["title"], g["core_diff"], src]
            items_html = []
            for w in g["words"]:
                chunks.extend([
                    w["word"], w["pos"], w["ipa"], w["gloss"],
                    w["collins"], w["en"], w["zh"], " ".join(w["collocations"]),
                ])
                colls = "".join(_render_coll_chip(c) for c in w["collocations"])
                items_html.append(
                    f'<div class="trap-item">'
                    f'  <div class="trap-item-head">'
                    f'    <div class="trap-head-left">'
                    f'      <span class="trap-word">{esc(w["word"])}</span>'
                    f'      <span class="word-pos">{esc(w["pos"])}</span>'
                    f'      <span class="word-ipa">{_render_ipa_html(w["ipa"])}</span>'
                    f'    </div>'
                    f'    <div class="item-actions">'
                    f'      <button type="button" class="reveal-btn reveal-btn-sm" onclick="toggleContainerMask(this, \'.trap-item\')">👁</button>'
                    f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-item\')">▾ 语境</button>'
                    f'    </div>'
                    f'  </div>'
                    f'  <div class="trap-meaning zh-mask zh-mask-line" tabindex="0">{esc(w["gloss"])}</div>'
                    f'  <div class="sense-collins"><strong>Collins:</strong> {esc(w["collins"])}</div>'
                    f'  <div class="sense-example">'
                    f'    <div class="ex-en">{esc(w["en"])}</div>'
                    f'    <div class="ex-zh zh-mask zh-mask-line" tabindex="0">{esc(w["zh"])}</div>'
                    f'  </div>'
                    f'  <div class="sense-colls">{colls}</div>'
                    f'</div>'
                )
            search_attr = esc(" ".join(chunks).lower())
            cards.append(
                f'<article class="trap-card filter-item" data-kind="tem4-100" data-sources="{esc(src)}" data-search="{search_attr}">'
                f'  <header class="card-header">'
                f'    <div class="word-title-row">'
                f'      <span class="group-id">{esc(g["code"])}</span>'
                f'      <h4 class="trap-title">{esc(g["title"])}</h4>'
                f'    </div>'
                f'    <div class="badge-row">'
                f'      <span class="badge {_source_badge_cls(src)}">{esc(src)} · {len(g["words"])}词</span>'
                f'      <button type="button" class="reveal-btn" onclick="toggleContainerMask(this, \'.trap-card\')">👁 整组</button>'
                f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-card\')">▾ 总纲</button>'
                f'    </div>'
                f'  </header>'
                f'  <div class="core-diff"><strong>辨析总纲：</strong><span class="zh-mask zh-mask-line" tabindex="0">{esc(g["core_diff"])}</span></div>'
                f'  <div class="trap-items-grid">{"".join(items_html)}</div>'
                f'</article>'
            )
        w_cnt = sum(len(g["words"]) for g in pgroups)
        blocks.append(
            f'<div class="subpart-block" id="p7-g{p_idx}">'
            f'  <h3 class="subpart-title">{esc(part["title"])}（{len(pgroups)}组 · {w_cnt}词）</h3>'
            f'  <p class="section-desc">{esc(part["desc"])}</p>'
            f'  <div class="trap-list">{"".join(cards)}</div>'
            f'</div>'
        )
    return "".join(blocks)


def _render_tem4_50_html(parts: list, groups: list) -> str:
    """Render Part 8 (50 medium/low-freq TEM-4 groups, 200 words, 308 senses, 150 quizzes)."""
    src = "TEM-4偏难50组"
    letters = ("A", "B", "C", "D")
    blocks = []
    for p_idx, part in enumerate(parts, 1):
        pid = part["id"]
        pgroups = [g for g in groups if g["part"] == pid]
        cards = []
        for g in pgroups:
            chunks = [g["code"], g["title"], g["core_diff"], src]
            items_html = []
            for w in g["words"]:
                chunks.extend([w["word"], w["pos"], w["ipa"], w["gloss"]])
                senses = w.get("senses", [])
                multi = len(senses) > 1
                senses_html = []
                for s in senses:
                    chunks.extend([
                        s["pos"], s["gloss"], s["collins"], s["en"], s["zh"],
                        " ".join(s["collocations"]),
                    ])
                    colls = "".join(_render_coll_chip(c) for c in s["collocations"])
                    head_html = ""
                    block_cls = "sense-block sense-single"
                    if multi:
                        block_cls = "sense-block"
                        head_html = (
                            f'<div class="sense-head">'
                            f'  <span class="sense-idx">{s["num"]}</span>'
                            f'  <span class="sense-pos">{esc(s["pos"])}</span>'
                            f'  <span class="sense-cn zh-mask zh-mask-line" tabindex="0">{esc(s["gloss"])}</span>'
                            f'</div>'
                        )
                    senses_html.append(
                        f'<div class="{block_cls}">'
                        f'  {head_html}'
                        f'  <div class="sense-collins"><strong>Collins:</strong> {esc(s["collins"])}</div>'
                        f'  <div class="sense-example">'
                        f'    <div class="ex-en">{esc(s["en"])}</div>'
                        f'    <div class="ex-zh zh-mask zh-mask-line" tabindex="0">{esc(s["zh"])}</div>'
                        f'  </div>'
                        f'  <div class="sense-colls">{colls}</div>'
                        f'</div>'
                    )
                items_html.append(
                    f'<div class="trap-item">'
                    f'  <div class="trap-item-head">'
                    f'    <div class="trap-head-left">'
                    f'      <span class="trap-word">{esc(w["word"])}</span>'
                    f'      <span class="word-pos">{esc(w["pos"])}</span>'
                    f'      <span class="word-ipa">{_render_ipa_html(w["ipa"])}</span>'
                    f'    </div>'
                    f'    <div class="item-actions">'
                    f'      <button type="button" class="reveal-btn reveal-btn-sm" onclick="toggleContainerMask(this, \'.trap-item\')">👁</button>'
                    f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-item\')">▾ 语境</button>'
                    f'    </div>'
                    f'  </div>'
                    f'  <div class="trap-meaning zh-mask zh-mask-line" tabindex="0">{esc(w["gloss"])}</div>'
                    f'  <div class="tem4-senses-list">{"".join(senses_html)}</div>'
                    f'</div>'
                )
            quiz_cards = []
            for q in g["quizzes"]:
                chunks.extend([q["q"], " ".join(q["options"]), q["explanation"]])
                ans_letter = letters[q["answer"]]
                quiz_cards.append(
                    _render_quiz_card_html(
                        f'q50-{g["code"]}-{q["num"]}',
                        q["num"],
                        q["q"],
                        q["options"],
                        ans_letter,
                        q["explanation"],
                        "tem4-50",
                    )
                )
            s_cnt = sum(len(w["senses"]) for w in g["words"])
            search_attr = esc(" ".join(chunks).lower())
            cards.append(
                f'<article class="trap-card filter-item" data-kind="tem4-50" data-sources="{esc(src)}" data-search="{search_attr}">'
                f'  <header class="card-header">'
                f'    <div class="word-title-row">'
                f'      <span class="group-id">{esc(g["code"])}</span>'
                f'      <h4 class="trap-title">{esc(g["title"])}</h4>'
                f'    </div>'
                f'    <div class="badge-row">'
                f'      <span class="badge {_source_badge_cls(src)}">{esc(src)} · {s_cnt}义项 · {len(g["quizzes"])}题</span>'
                f'      <button type="button" class="reveal-btn" onclick="toggleContainerMask(this, \'.trap-card\')">👁 整组</button>'
                f'      <button type="button" class="ctx-btn" onclick="toggleContext(this, \'.trap-card\')">▾ 总纲/例题</button>'
                f'    </div>'
                f'  </header>'
                f'  <div class="core-diff"><strong>辨析总纲：</strong><span class="zh-mask zh-mask-line" tabindex="0">{esc(g["core_diff"])}</span></div>'
                f'  <div class="trap-items-grid">{"".join(items_html)}</div>'
                f'  <div class="mini-quiz-box">'
                f'    <div class="mini-quiz-hdr">随堂辨析例题 · {esc(g["code"])}（{len(g["quizzes"])}题 · 点击选项即时判分）</div>'
                f'    <div class="mini-quiz-grid">{"".join(quiz_cards)}</div>'
                f'  </div>'
                f'</article>'
            )
        w_cnt = sum(len(g["words"]) for g in pgroups)
        s_total = sum(len(w["senses"]) for g in pgroups for w in g["words"])
        blocks.append(
            f'<div class="subpart-block" id="p8-g{p_idx}">'
            f'  <h3 class="subpart-title">{esc(part["title"])}（{len(pgroups)}组 · {w_cnt}词 · {s_total}义项）</h3>'
            f'  <p class="section-desc">{esc(part["desc"])}</p>'
            f'  <div class="trap-list">{"".join(cards)}</div>'
            f'</div>'
        )
    return "".join(blocks)


def _render_errata_html(errata_sections: list) -> str:
    blocks = []
    for idx, sec in enumerate(errata_sections, 1):
        items = sec.get("items", [])
        rows = []
        for item in items:
            search_text = " ".join([
                item.get("source_file", ""),
                item.get("wrong", ""),
                item.get("right", ""),
                item.get("note", ""),
            ]).lower()
            rows.append(
                f'<tr class="errata-row filter-item" data-kind="errata" data-sources="" data-search="{esc(search_text)}">'
                f'  <td class="col-file">{esc(item.get("source_file", ""))}</td>'
                f'  <td class="col-wrong"><del>{esc(item.get("wrong", ""))}</del></td>'
                f'  <td class="col-right"><strong>{esc(item.get("right", ""))}</strong></td>'
                f'  <td class="col-note">{esc(item.get("note", ""))}</td>'
                f'</tr>'
            )
        blocks.append(
            f'<div class="errata-section" id="errata-sec-{idx}">'
            f'  <h3 class="subpart-title">{esc(sec.get("title", ""))}（{len(items)}条）</h3>'
            f'  <p class="section-desc">{esc(sec.get("desc", ""))}</p>'
            f'  <div class="table-wrap">'
            f'    <table class="errata-table">'
            f'      <thead><tr><th>来源笔记</th><th>原笔记误写</th><th>规范更正</th><th>勘误说明</th></tr></thead>'
            f'      <tbody>{"".join(rows)}</tbody>'
            f'    </table>'
            f'  </div>'
            f'</div>'
        )
    return "".join(blocks)


CSS_STYLES = """
:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-alt: #f1f5f9;
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #475569;
  --accent: #4f46e5;
  --accent-soft: #eef2ff;
  --accent-text: #3730a3;
  --green: #15803d;
  --green-bg: #dcfce7;
  --red: #b91c1c;
  --red-bg: #fee2e2;
  --amber: #b45309;
  --amber-bg: #fef3c7;
  --mask-bg: #e2e8f0;
  --mask-border: #94a3b8;
  --mask-revealed-bg: rgba(79, 70, 229, 0.08);
  --sidebar-w: 280px;
  --shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
}

[data-theme="dark"] {
  --bg: #0b1120;
  --surface: #111827;
  --surface-alt: #1e293b;
  --border: #293548;
  --text: #f1f5f9;
  --text-muted: #94a3b8;
  --accent: #818cf8;
  --accent-soft: rgba(99, 102, 241, 0.16);
  --accent-text: #c7d2fe;
  --green: #4ade80;
  --green-bg: rgba(34, 197, 94, 0.16);
  --red: #f87171;
  --red-bg: rgba(239, 68, 68, 0.16);
  --amber: #fbbf24;
  --amber-bg: rgba(245, 158, 11, 0.16);
  --mask-bg: #1e293b;
  --mask-border: #475569;
  --mask-revealed-bg: rgba(129, 140, 248, 0.14);
  --shadow: 0 1px 3px rgba(0, 0, 0, 0.35);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
  display: flex;
  min-height: 100vh;
}

.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-w);
  background: var(--surface);
  border-right: 1px solid var(--border);
  overflow-y: auto;
  padding: 20px 16px 32px;
  z-index: 40;
  transition: transform 0.25s ease;
}

.sidebar.collapsed { transform: translateX(-100%); }
body.sidebar-hidden .main-wrap { margin-left: 0; }

.brand {
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 14px;
}
.brand-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--accent);
  margin: 0 0 4px;
}
.brand-sub {
  font-size: 0.78rem;
  color: var(--text-muted);
  margin: 0;
}

.toc-group { margin-bottom: 10px; }
.toc-link, .toc-sublink {
  display: block;
  text-decoration: none;
  color: var(--text);
  border-radius: 6px;
  transition: background 0.15s, color 0.15s;
}
.toc-link {
  font-size: 0.88rem;
  font-weight: 600;
  padding: 6px 10px;
}
.toc-sublink {
  font-size: 0.8rem;
  color: var(--text-muted);
  padding: 4px 10px 4px 20px;
}
.toc-link:hover, .toc-sublink:hover {
  background: var(--accent-soft);
  color: var(--accent);
}

.main-wrap {
  flex: 1;
  margin-left: var(--sidebar-w);
  min-width: 0;
  transition: margin-left 0.25s ease;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 12px 24px;
  box-shadow: var(--shadow);
}

.topbar-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.btn-icon {
  background: var(--surface-alt);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 7px 12px;
  font-size: 0.85rem;
  cursor: pointer;
  font-weight: 600;
}
.btn-icon:hover { border-color: var(--accent); color: var(--accent); }

.search-box {
  flex: 1;
  min-width: 220px;
  position: relative;
}
.search-box input {
  width: 100%;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text);
  font-size: 0.9rem;
}
.search-box input:focus {
  outline: 2px solid var(--accent);
  border-color: transparent;
}

.filter-count {
  font-size: 0.82rem;
  color: var(--text-muted);
  white-space: nowrap;
}

.pill-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 10px;
}
.pill {
  border: 1px solid var(--border);
  background: var(--surface-alt);
  color: var(--text-muted);
  border-radius: 999px;
  padding: 4px 12px;
  font-size: 0.8rem;
  cursor: pointer;
  font-weight: 500;
}
.pill.active {
  background: var(--accent);
  color: #ffffff;
  border-color: var(--accent);
}

.content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.hero {
  background: linear-gradient(135deg, var(--accent-soft), var(--surface));
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 24px;
  margin-bottom: 28px;
}
.hero h1 { margin: 0 0 8px; font-size: 1.65rem; }
.hero p { margin: 0 0 18px; color: var(--text-muted); }

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
}
.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 12px 14px;
}
.stat-val { font-size: 1.45rem; font-weight: 800; color: var(--accent); }
.stat-lbl { font-size: 0.8rem; color: var(--text-muted); }

.part-section { margin-bottom: 42px; }
.part-header {
  border-bottom: 2px solid var(--accent);
  padding-bottom: 8px;
  margin-bottom: 18px;
}
.part-header h2 { margin: 0 0 4px; font-size: 1.35rem; }
.section-desc { margin: 0 0 14px; color: var(--text-muted); font-size: 0.92rem; }

.subpart-block { margin-bottom: 28px; }
.subpart-title {
  font-size: 1.08rem;
  color: var(--accent-text);
  background: var(--accent-soft);
  padding: 8px 14px;
  border-radius: 8px;
  margin: 0 0 14px;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 16px;
}

.word-card, .trap-card, .phrase-card, .quiz-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px;
  box-shadow: var(--shadow);
}
.janus-card { border-left: 4px solid var(--accent); }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}
.word-title-row { display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; }
.word-headword { margin: 0; font-size: 1.2rem; font-weight: 800; color: var(--text); }
.word-pos { font-size: 0.82rem; font-weight: 600; color: var(--accent); }
.word-ipa { font-family: "Lucida Sans Unicode", "Segoe UI", monospace; font-size: 0.84rem; color: var(--text-muted); }

.badge-row { display: flex; flex-wrap: wrap; gap: 4px; }
.badge {
  font-size: 0.72rem;
  padding: 2px 8px;
  border-radius: 999px;
  font-weight: 600;
  white-space: nowrap;
}
.src-note { background: var(--green-bg); color: var(--green); }
.src-tem4-diff { background: var(--amber-bg); color: var(--amber); }
.src-tem4 { background: var(--accent-soft); color: var(--accent-text); }
.src-kaoyan { background: #fce7f3; color: #9d174d; }
[data-theme="dark"] .src-kaoyan { background: rgba(236, 72, 153, 0.18); color: #f472b6; }
.src-plural { background: #e0f2fe; color: #0369a1; }
[data-theme="dark"] .src-plural { background: rgba(14, 165, 233, 0.18); color: #38bdf8; }
.src-tem4-100 { background: #cffafe; color: #0e7490; }
[data-theme="dark"] .src-tem4-100 { background: rgba(6, 182, 212, 0.18); color: #22d3ee; }
.src-tem4-50 { background: #ede9fe; color: #6d28d9; }
[data-theme="dark"] .src-tem4-50 { background: rgba(139, 92, 246, 0.18); color: #a78bfa; }
.src-default { background: var(--surface-alt); color: var(--text-muted); }

.familiar-row, .summary-row {
  display: flex;
  align-items: baseline;
  gap: 6px;
  font-size: 0.88rem;
  margin-bottom: 6px;
}
.label-muted, .label-accent {
  display: inline-block;
  font-size: 0.74rem;
  font-weight: 700;
  padding: 1px 6px;
  border-radius: 4px;
  flex-shrink: 0;
}
.familiar-row .zh-mask-line, .summary-row .zh-mask-line { flex: 1; }
.label-muted { background: var(--surface-alt); color: var(--text-muted); }
.label-accent { background: var(--accent-soft); color: var(--accent-text); }

.janus-poles {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin: 10px 0;
}
.pole {
  padding: 8px 10px;
  border-radius: 8px;
  font-size: 0.82rem;
}
.pole-a { background: var(--green-bg); }
.pole-b { background: var(--red-bg); }
.pole-label { font-weight: 800; margin-right: 6px; }

.sense-block {
  border-top: 1px dashed var(--border);
  padding-top: 10px;
  margin-top: 10px;
}
.sense-head { display: flex; align-items: baseline; gap: 6px; margin-bottom: 4px; flex-wrap: wrap; }
.sense-idx {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff;
  font-size: 0.74rem;
  font-weight: 700;
  flex-shrink: 0;
}
.sense-pos { font-size: 0.8rem; font-weight: 700; color: var(--accent); }
.sense-cn { font-weight: 600; font-size: 0.92rem; }
.sense-collins { font-size: 0.82rem; color: var(--text-muted); margin-bottom: 6px; }
.sense-example {
  background: var(--surface-alt);
  border-left: 3px solid var(--accent);
  padding: 6px 10px;
  border-radius: 0 6px 6px 0;
  margin-bottom: 6px;
  font-size: 0.85rem;
}
.ex-en { font-weight: 500; }
.ex-zh { color: var(--text-muted); font-size: 0.82rem; }
.sense-colls { display: flex; flex-wrap: wrap; gap: 5px; }
.coll-chip {
  font-size: 0.75rem;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  padding: 2px 7px;
  border-radius: 6px;
}

.group-id {
  font-family: monospace;
  font-size: 0.78rem;
  font-weight: 700;
  background: var(--accent);
  color: #fff;
  padding: 2px 7px;
  border-radius: 6px;
}
.trap-title { margin: 0; font-size: 1.05rem; font-weight: 700; }
.core-diff {
  background: var(--amber-bg);
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.trap-items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 12px;
}
.trap-item {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px 12px;
  background: var(--bg);
}
.trap-item-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.trap-head-left { display: flex; align-items: baseline; gap: 6px; flex-wrap: wrap; }
.item-actions { display: inline-flex; align-items: center; gap: 5px; flex-shrink: 0; }
.trap-word { font-weight: 800; font-size: 1rem; }
.trap-meaning { font-weight: 600; font-size: 0.88rem; margin: 5px 0; }
.trap-warn { font-size: 0.82rem; color: var(--red); margin-bottom: 6px; }

.btn-recite-on {
  background: var(--accent) !important;
  color: #ffffff !important;
  border-color: var(--accent) !important;
}
.reveal-btn, .ctx-btn {
  background: var(--surface-alt);
  color: var(--text-muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 2px 7px;
  font-size: 0.72rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  -webkit-tap-highlight-color: transparent;
}
.reveal-btn:hover, .ctx-btn:hover { border-color: var(--accent); color: var(--accent); }
.reveal-btn.active, .ctx-btn.active { background: var(--accent-soft); color: var(--accent-text); border-color: var(--accent); }
.reveal-btn-sm { padding: 1px 6px; font-size: 0.72rem; }
[data-recite="show"] .reveal-btn,
[data-recite="show"] #resetMaskBtn { display: none; }
[data-layout="full"] .ctx-btn { display: none; }

.recite-tip {
  margin-top: 14px;
  padding: 10px 14px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px dashed var(--accent);
  font-size: 0.84rem;
  color: var(--text-muted);
}

[data-recite="hide"] .zh-mask:not(.revealed) {
  color: transparent !important;
  background: var(--mask-bg) !important;
  border: 1px dashed var(--mask-border);
  border-radius: 6px;
  cursor: pointer;
  user-select: none;
  -webkit-user-select: none;
  -webkit-tap-highlight-color: transparent;
  position: relative;
}
[data-recite="hide"] .zh-mask:not(.revealed) * { color: transparent !important; }
[data-recite="hide"] .zh-mask-line:not(.revealed) {
  display: inline-block;
  min-width: 112px;
  max-width: 100%;
  padding: 1px 8px;
  vertical-align: middle;
}
[data-recite="hide"] div.zh-mask-line:not(.revealed) {
  display: block;
  min-height: 1.55em;
}
[data-recite="hide"] .zh-mask-line:not(.revealed)::after {
  content: "点击查看中文";
  position: absolute;
  left: 8px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 0.72rem;
  font-weight: 500;
  color: var(--text-muted);
  pointer-events: none;
  white-space: nowrap;
}
[data-recite="hide"] .zh-mask-chip:not(.revealed) {
  display: inline-block;
  min-width: 2.5em;
  padding: 0 5px;
  vertical-align: baseline;
}
[data-recite="hide"] .zh-mask-chip:not(.revealed)::after {
  content: "···";
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  font-size: 0.72rem;
  color: var(--text-muted);
  pointer-events: none;
  letter-spacing: 0.08em;
}
[data-recite="hide"] .zh-mask.revealed {
  background: var(--mask-revealed-bg);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1px 6px;
  cursor: pointer;
}

[data-layout="recite"] .cards-grid {
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 10px;
}
[data-layout="recite"] .word-card:not(.ctx-open) .sense-collins,
[data-layout="recite"] .word-card:not(.ctx-open) .sense-example,
[data-layout="recite"] .word-card:not(.ctx-open) .sense-colls,
[data-layout="recite"] .trap-item:not(.ctx-open) .sense-collins,
[data-layout="recite"] .trap-item:not(.ctx-open) .sense-example,
[data-layout="recite"] .trap-item:not(.ctx-open) .sense-colls,
[data-layout="recite"] .trap-item:not(.ctx-open) .trap-warn,
[data-layout="recite"] .trap-item:not(.ctx-open) .sense-single,
[data-layout="recite"] .trap-card:not(.ctx-open) .core-diff,
[data-layout="recite"] .trap-card:not(.ctx-open) .mini-quiz-box,
[data-layout="recite"] .phrase-card:not(.ctx-open) .phrase-row:not(.ctx-open) .sense-example {
  display: none;
}
[data-layout="recite"] .sense-block { margin-top: 6px; padding-top: 6px; }
[data-layout="recite"] .word-card,
[data-layout="recite"] .trap-card,
[data-layout="recite"] .phrase-card { padding: 12px 14px; }

@media (min-width: 760px) {
  .trap-items-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

.trap-list, .phrase-grid { display: grid; gap: 16px; }
.phrase-row {
  border-top: 1px dashed var(--border);
  padding-top: 10px;
  margin-top: 10px;
}
.phrase-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.phrase-expr { font-weight: 700; color: var(--accent); font-size: 0.96rem; }
.phrase-meaning { font-size: 0.88rem; font-weight: 600; margin: 4px 0 6px; }
.familiar-inline { font-size: 0.84rem; color: var(--text-muted); }

.quiz-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 12px 16px;
  border-radius: 10px;
  margin-bottom: 16px;
}
.quiz-score { font-weight: 700; color: var(--accent); font-size: 1rem; }
.quiz-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.quiz-q { font-weight: 600; font-size: 0.92rem; margin-bottom: 10px; }
.quiz-num { color: var(--accent); font-weight: 800; margin-right: 6px; }
.quiz-opts { display: grid; gap: 6px; }
.quiz-opt {
  text-align: left;
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface-alt);
  color: var(--text);
  cursor: pointer;
  font-size: 0.86rem;
  transition: border-color 0.15s, background 0.15s;
}
.quiz-opt:hover:not(:disabled) { border-color: var(--accent); }
.quiz-opt.correct { background: var(--green-bg); border-color: var(--green); color: var(--green); font-weight: 700; }
.quiz-opt.wrong { background: var(--red-bg); border-color: var(--red); color: var(--red); font-weight: 700; }
.quiz-feedback {
  margin-top: 10px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--surface-alt);
  font-size: 0.84rem;
}
.quiz-status { font-weight: 700; margin-bottom: 4px; }
.lexical-explanation details > summary { cursor: pointer; font-weight: 700; }
.lexical-explanation ol { list-style: none; padding: 0; margin: 6px 0 0; }
.lexical-explanation li { padding: 7px 0; border-top: 1px solid var(--border); overflow-wrap: anywhere; }
.lexical-explanation li p { margin: 3px 0 0; }
.tem4-senses-list { margin-top: 6px; }
.mini-quiz-box {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 2px dashed var(--border);
}
.mini-quiz-hdr {
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--accent-text);
  background: var(--accent-soft);
  padding: 6px 12px;
  border-radius: 8px;
  margin-bottom: 10px;
}
.mini-quiz-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 12px;
}

.table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 10px; background: var(--surface); }
.errata-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.errata-table th, .errata-table td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}
.errata-table th { background: var(--surface-alt); font-weight: 700; }
.col-file { white-space: nowrap; color: var(--text-muted); font-size: 0.8rem; }
.col-wrong { color: var(--red); }
.col-right { color: var(--green); }

.hidden-item { display: none !important; }

.backdrop {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 35;
}

@media (max-width: 960px) {
  .sidebar { transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); }
  .main-wrap { margin-left: 0; }
  .backdrop.show { display: block; }
  .cards-grid, .quiz-grid { grid-template-columns: 1fr; }
  .janus-poles { grid-template-columns: 1fr; }
}

@media print {
  .sidebar, .topbar, .backdrop, .btn-icon, .pill-bar, .reveal-btn, .ctx-btn, .recite-tip { display: none !important; }
  .main-wrap { margin-left: 0 !important; }
  body { background: #fff; color: #000; }
  [data-recite="hide"] .zh-mask:not(.revealed),
  [data-recite="hide"] .zh-mask:not(.revealed) * {
    color: #000 !important;
    background: transparent !important;
    border: none !important;
  }
  [data-recite="hide"] .zh-mask::after { display: none !important; }
  .word-card, .trap-card, .phrase-card, .quiz-card {
    break-inside: avoid;
    box-shadow: none;
    border: 1px solid #ccc;
  }
  .quiz-feedback { display: block !important; }
}
"""

JS_SCRIPT = """
(function () {
  const root = document.documentElement;
  const body = document.body;
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("backdrop");
  const toggleSidebarBtn = document.getElementById("toggleSidebar");
  const themeBtn = document.getElementById("themeToggle");
  const reciteBtn = document.getElementById("reciteToggle");
  const layoutBtn = document.getElementById("layoutToggle");
  const resetMaskBtn = document.getElementById("resetMaskBtn");
  const searchInput = document.getElementById("searchInput");
  const pills = document.querySelectorAll(".pill");
  const filterCountEl = document.getElementById("filterCount");
  const filterItems = document.querySelectorAll(".filter-item");

  let activeSource = "全部";

  const savedTheme = localStorage.getItem("compendium_theme") || "light";
  root.setAttribute("data-theme", savedTheme);
  themeBtn.textContent = savedTheme === "dark" ? "☀️ 浅色" : "🌙 深色";

  function applyReciteState(mode) {
    root.setAttribute("data-recite", mode);
    localStorage.setItem("compendium_recite", mode);
    if (reciteBtn) {
      if (mode === "hide") {
        reciteBtn.textContent = "🙈 隐藏中文";
        reciteBtn.classList.add("btn-recite-on");
      } else {
        reciteBtn.textContent = "👁️ 显示中文";
        reciteBtn.classList.remove("btn-recite-on");
      }
    }
  }

  function applyLayoutState(layout) {
    root.setAttribute("data-layout", layout);
    localStorage.setItem("compendium_layout", layout);
    if (layoutBtn) {
      if (layout === "recite") {
        layoutBtn.textContent = "🎴 简洁刷词";
        layoutBtn.classList.add("btn-recite-on");
      } else {
        layoutBtn.textContent = "📖 完整精讲";
        layoutBtn.classList.remove("btn-recite-on");
      }
    }
  }

  applyReciteState(localStorage.getItem("compendium_recite") || "hide");
  applyLayoutState(localStorage.getItem("compendium_layout") || "full");

  if (reciteBtn) {
    reciteBtn.addEventListener("click", function () {
      const next = root.getAttribute("data-recite") === "hide" ? "show" : "hide";
      applyReciteState(next);
    });
  }
  if (layoutBtn) {
    layoutBtn.addEventListener("click", function () {
      const next = root.getAttribute("data-layout") === "recite" ? "full" : "recite";
      applyLayoutState(next);
    });
  }
  if (resetMaskBtn) {
    resetMaskBtn.addEventListener("click", function () {
      document.querySelectorAll(".zh-mask.revealed").forEach(function (el) {
        el.classList.remove("revealed");
      });
      document.querySelectorAll(".reveal-btn.active").forEach(function (b) {
        b.classList.remove("active");
      });
    });
  }

  document.addEventListener("click", function (e) {
    if (root.getAttribute("data-recite") !== "hide") return;
    const mask = e.target.closest(".zh-mask");
    if (!mask) return;
    mask.classList.toggle("revealed");
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    if (root.getAttribute("data-recite") !== "hide") return;
    const mask = e.target.closest(".zh-mask");
    if (!mask) return;
    e.preventDefault();
    mask.classList.toggle("revealed");
  });

  window.toggleContainerMask = function (btn, selector) {
    const container = btn.closest(selector);
    if (!container) return;
    const masks = container.querySelectorAll(".zh-mask");
    if (!masks.length) return;
    let allShown = true;
    masks.forEach(function (m) {
      if (!m.classList.contains("revealed")) allShown = false;
    });
    masks.forEach(function (m) {
      m.classList.toggle("revealed", !allShown);
    });
    btn.classList.toggle("active", !allShown);
  };

  window.toggleContext = function (btn, selector) {
    const container = btn.closest(selector);
    if (!container) return;
    const opened = container.classList.toggle("ctx-open");
    btn.classList.toggle("active", opened);
  };

  themeBtn.addEventListener("click", function () {
    const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    localStorage.setItem("compendium_theme", next);
    themeBtn.textContent = next === "dark" ? "☀️ 浅色" : "🌙 深色";
  });

  function toggleSidebar() {
    if (window.innerWidth <= 960) {
      sidebar.classList.toggle("open");
      backdrop.classList.toggle("show");
    } else {
      sidebar.classList.toggle("collapsed");
      body.classList.toggle("sidebar-hidden");
    }
  }
  toggleSidebarBtn.addEventListener("click", toggleSidebar);
  backdrop.addEventListener("click", function () {
    sidebar.classList.remove("open");
    backdrop.classList.remove("show");
  });

  sidebar.querySelectorAll("a").forEach(function (a) {
    a.addEventListener("click", function () {
      if (window.innerWidth <= 960) {
        sidebar.classList.remove("open");
        backdrop.classList.remove("show");
      }
    });
  });

  function applyFilters() {
    const q = searchInput.value.trim().toLowerCase();
    let visible = 0;
    filterItems.forEach(function (el) {
      const kind = el.getAttribute("data-kind") || "";
      const text = el.getAttribute("data-search") || "";
      const sourcesRaw = el.getAttribute("data-sources") || "";
      const sources = sourcesRaw ? sourcesRaw.split(",") : [];

      const matchQuery = !q || text.indexOf(q) !== -1;
      let matchSource = true;
      if (activeSource !== "全部" && kind !== "errata") {
        matchSource = sources.indexOf(activeSource) !== -1;
      }

      if (matchQuery && matchSource) {
        el.classList.remove("hidden-item");
        visible += 1;
      } else {
        el.classList.add("hidden-item");
      }
    });
    filterCountEl.textContent = "显示 " + visible + " / " + filterItems.length + " 项";
  }

  pills.forEach(function (pill) {
    pill.addEventListener("click", function () {
      pills.forEach(function (p) { p.classList.remove("active"); });
      pill.classList.add("active");
      activeSource = pill.getAttribute("data-source");
      applyFilters();
    });
  });

  let searchTimer = null;
  searchInput.addEventListener("input", function () {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(applyFilters, 90);
  });
  applyFilters();

  window.answerQuiz = function (btn, correctAns) {
    const card = btn.closest(".quiz-card");
    if (!card || card.getAttribute("data-answered") === "true") return;
    card.setAttribute("data-answered", "true");

    const chosen = btn.getAttribute("data-opt");
    const isRight = chosen === correctAns;
    const opts = card.querySelectorAll(".quiz-opt");
    opts.forEach(function (o) {
      o.disabled = true;
      const letter = o.getAttribute("data-opt");
      if (letter === correctAns) o.classList.add("correct");
      else if (letter === chosen && !isRight) o.classList.add("wrong");
    });

    const fb = card.querySelector(".quiz-feedback");
    const st = card.querySelector(".quiz-status");
    st.textContent = isRight ? "✅ 回答正确！" : "❌ 回答错误，正确答案：" + correctAns;
    st.style.color = isRight ? "var(--green)" : "var(--red)";
    fb.hidden = false;
    updateQuizScore();
  };

  function updateQuizScope(scope, elId) {
    const cards = document.querySelectorAll('.quiz-card[data-quiz-scope="' + scope + '"]');
    let answered = 0;
    let correct = 0;
    cards.forEach(function (c) {
      if (c.getAttribute("data-answered") === "true") {
        answered += 1;
        if (c.querySelector(".quiz-opt.wrong") === null) correct += 1;
      }
    });
    const el = document.getElementById(elId);
    if (el) el.textContent = "已答 " + answered + " / " + cards.length + " 题 · 正确 " + correct + " 题";
  }

  function updateQuizScore() {
    updateQuizScope("main", "quizScore");
    updateQuizScope("tem4-50", "quizScore50");
  }

  function bindResetQuiz(btnId, scope) {
    const btn = document.getElementById(btnId);
    if (!btn) return;
    btn.addEventListener("click", function () {
      document.querySelectorAll('.quiz-card[data-quiz-scope="' + scope + '"]').forEach(function (c) {
        c.setAttribute("data-answered", "false");
        c.querySelectorAll(".quiz-opt").forEach(function (o) {
          o.disabled = false;
          o.classList.remove("correct", "wrong");
        });
        const fb = c.querySelector(".quiz-feedback");
        if (fb) fb.hidden = true;
      });
      updateQuizScore();
    });
  }
  bindResetQuiz("resetQuiz", "main");
  bindResetQuiz("resetQuiz50", "tem4-50");
  updateQuizScore();
})();
"""


def build_html(data: dict) -> str:
    st = data["stats"]
    toc_parts = []
    for p in data["parts"]:
        sublinks = "".join(
            f'<a class="toc-sublink" href="#{esc(sp["id"])}">{esc(sp["title"])}</a>'
            for sp in p["subparts"]
        )
        toc_parts.append(
            f'<div class="toc-group">'
            f'  <a class="toc-link" href="#{esc(p["id"])}">{esc(p["short"])} ({p["word_count"]})</a>'
            f'  {sublinks}'
            f'</div>'
        )

    sidebar_html = (
        '<aside class="sidebar" id="sidebar">'
        '  <div class="brand">'
        '    <h2 class="brand-title">TEM-4 &amp; 考研英语一</h2>'
        '    <p class="brand-sub">熟词僻义词汇全集 · 交互式精讲本</p>'
        '  </div>'
        '  <nav>'
        '    <div class="toc-group"><a class="toc-link" href="#overview">总览与统计</a></div>'
        f'   {"".join(toc_parts)}'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#part5">Part 5 正反同词与形近辨析</a>'
        f'     <a class="toc-sublink" href="#p5-janus">正反同词 Janus Words ({st["janus_count"]})</a>'
        f'     <a class="toc-sublink" href="#p5-traps">高难形近辨析 ({st["trap_groups_count"]}组)</a>'
        '    </div>'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#part6">Part 6 核心短语家族 ({st["phrase_families_count"]}组/{st["phrase_count"]}条)</a>'
        '    </div>'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#part7">Part 7 专四高频辨析 ({st["tem4_100_groups_count"]}组/{st["tem4_100_words_count"]}词)</a>'
        '     <a class="toc-sublink" href="#p7-g1">G01–50 形近词辨析</a>'
        '     <a class="toc-sublink" href="#p7-g2">G51–100 近义词辨析</a>'
        '    </div>'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#part8">Part 8 专四偏难辨析 ({st["tem4_50_groups_count"]}组/{st["tem4_50_words_count"]}词/{st["tem4_50_quizzes_count"]}题)</a>'
        '     <a class="toc-sublink" href="#p8-g1">G01–25 高难形近/同根</a>'
        '     <a class="toc-sublink" href="#p8-g2">G26–50 书面/学术近义</a>'
        '    </div>'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#quizzes">熟词僻义自测 ({st["quiz_count"]}题)</a>'
        '    </div>'
        '    <div class="toc-group">'
        f'     <a class="toc-link" href="#errata">28份笔记勘误表 ({st["errata_count"]}条)</a>'
        '    </div>'
        '  </nav>'
        '</aside>'
    )

    pills_html = "".join(
        f'<button type="button" class="pill{" active" if s == "全部" else ""}" data-source="{esc(s)}">{esc(s)}</button>'
        for s in SOURCE_FILTERS
    )

    parts_html = []
    for p in data["parts"]:
        sub_html = []
        for sp in p["subparts"]:
            cards = "".join(_render_word_card_html(e) for e in sp["entries"])
            sub_html.append(
                f'<div class="subpart-block" id="{esc(sp["id"])}">'
                f'  <h3 class="subpart-title">{esc(sp["title"])}（{len(sp["entries"])}词）</h3>'
                f'  <div class="cards-grid">{cards}</div>'
                f'</div>'
            )
        parts_html.append(
            f'<section class="part-section" id="{esc(p["id"])}">'
            f'  <div class="part-header">'
            f'    <h2>{esc(p["title"])}（{p["word_count"]}词）</h2>'
            f'    <p class="section-desc">{esc(p["desc"])}</p>'
            f'  </div>'
            f'  {"".join(sub_html)}'
            f'</section>'
        )

    janus_cards = "".join(_render_word_card_html(e, janus=True) for e in data["janus_entries"])
    trap_cards = "".join(_render_trap_group_html(g) for g in data["trap_groups"])
    phrase_cards = "".join(_render_phrase_family_html(f) for f in data["phrase_families"])
    tem4_100_html = _render_tem4_100_html(data["tem4_100_parts"], data["tem4_100_groups"])
    tem4_50_html = _render_tem4_50_html(data["tem4_50_parts"], data["tem4_50_groups"])
    quizzes_html = _render_quizzes_html(data["quizzes"])
    errata_html = _render_errata_html(data["errata_sections"])

    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light" data-recite="hide" data-layout="full">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>TEM-4 与考研英语一熟词僻义词汇全集</title>
  <style>{CSS_STYLES}</style>
</head>
<body>
  <div class="backdrop" id="backdrop"></div>
  {sidebar_html}
  <div class="main-wrap">
    <header class="topbar">
      <div class="topbar-row">
        <button type="button" class="btn-icon" id="toggleSidebar">☰ 目录</button>
        <div class="search-box">
          <input type="search" id="searchInput" placeholder="搜索单词、中文僻义、形近/近义辨析、短语或勘误关键字…">
        </div>
        <span class="filter-count" id="filterCount"></span>
        <button type="button" class="btn-icon btn-recite-on" id="reciteToggle" title="隐藏或显示中文释义">🙈 隐藏中文</button>
        <button type="button" class="btn-icon" id="layoutToggle" title="在完整精讲排版与简洁刷词卡之间切换">📖 完整精讲</button>
        <button type="button" class="btn-icon" id="resetMaskBtn" title="重新遮盖本轮点开查看过的中文">↺ 恢复遮盖</button>
        <button type="button" class="btn-icon" id="themeToggle">🌙 深色</button>
        <button type="button" class="btn-icon" onclick="window.print()">🖨️ 打印</button>
      </div>
      <div class="pill-bar">{pills_html}</div>
    </header>

    <main class="content">
      <section class="hero" id="overview">
        <h1>TEM-4 与考研英语一熟词僻义词汇全集</h1>
        <p>融合 28 份课堂笔记、TEM-4 辨析册（高频 100 组 + 中低频偏难 50 组）与考研英语一真题高频熟词僻义，配备柯林斯释义、双语例句、正反同词、形近/近义精辨、核心短语家族、210 题随堂交互自测与完整笔记勘误。</p>
        <div class="stats-grid">
          <div class="stat-card"><div class="stat-val">{st["total_cards"]}</div><div class="stat-lbl">僻义精讲词条（含15正反同词）</div></div>
          <div class="stat-card"><div class="stat-val">{st["total_senses"]}</div><div class="stat-lbl">深度僻义义项</div></div>
          <div class="stat-card"><div class="stat-val">{st["tem4_100_words_count"]} 词</div><div class="stat-lbl">TEM-4 高频辨析（{st["tem4_100_groups_count"]}组）</div></div>
          <div class="stat-card"><div class="stat-val">{st["tem4_50_words_count"]} 词</div><div class="stat-lbl">TEM-4 偏难辨析（{st["tem4_50_groups_count"]}组/{st["tem4_50_senses_count"]}义项）</div></div>
          <div class="stat-card"><div class="stat-val">{st["trap_groups_count"]} 组</div><div class="stat-lbl">高难形近辨析（{st["trap_items_count"]}词）</div></div>
          <div class="stat-card"><div class="stat-val">{st["phrase_families_count"]} 组</div><div class="stat-lbl">高频短语家族（{st["phrase_count"]}条）</div></div>
          <div class="stat-card"><div class="stat-val">{st["quiz_count"] + st["tem4_50_quizzes_count"]} 题</div><div class="stat-lbl">随堂交互自测（{st["quiz_count"]}+{st["tem4_50_quizzes_count"]}题）</div></div>
          <div class="stat-card"><div class="stat-val">{st["errata_count"]} 条</div><div class="stat-lbl">28份笔记勘误对照</div></div>
        </div>
        <div class="recite-tip">💡 <strong>背诵模式说明：</strong>默认已开启「🙈 隐藏中文」，看英文词条、音标、柯林斯释义与例句时不会直接看到中文；<strong>点击任意灰条</strong>可偷看单条释义（再点重新遮盖），点词条右上角 <strong>👁</strong> 可一键切换整词中文，点顶部 <strong>📖 完整精讲 / 🎴 简洁刷词</strong> 可切换为高密度极简背词卡排版。</div>
      </section>

      {"".join(parts_html)}

      <section class="part-section" id="part5">
        <div class="part-header">
          <h2>Part 5 正反同词与高难形近辨析</h2>
          <p class="section-desc">收录 15 个同一词形兼含相反两极意义的 Janus Words，以及 25 组 TEM-4/考研高频形近易混词。</p>
        </div>
        <div class="subpart-block" id="p5-janus">
          <h3 class="subpart-title">正反同词 Janus Words（{st["janus_count"]}词）</h3>
          <div class="cards-grid">{janus_cards}</div>
        </div>
        <div class="subpart-block" id="p5-traps">
          <h3 class="subpart-title">高难形近辨析（{st["trap_groups_count"]}组）</h3>
          <div class="trap-list">{trap_cards}</div>
        </div>
      </section>

      <section class="part-section" id="part6">
        <div class="part-header">
          <h2>Part 6 核心高频短语家族（{st["phrase_families_count"]}组 / {st["phrase_count"]}条）</h2>
          <p class="section-desc">按核心高频锚点词聚合 35 个短语家族，系统梳理一词多搭与固定习语。</p>
        </div>
        <div class="phrase-grid">{phrase_cards}</div>
      </section>

      <section class="part-section" id="part7">
        <div class="part-header">
          <h2>Part 7 TEM-4 高频词汇辨析全编（{st["tem4_100_groups_count"]}组 / {st["tem4_100_words_count"]}词）</h2>
          <p class="section-desc">完整收录《英语专业四级高频词汇辨析全编（100组）》：50 组高频形近词辨析 + 50 组高频近义词辨析，含柯林斯自然语境释义、双语例句与专四常考搭配。</p>
        </div>
        {tem4_100_html}
      </section>

      <section class="part-section" id="part8">
        <div class="part-header">
          <h2>Part 8 TEM-4 中低频与偏难词汇辨析全编（{st["tem4_50_groups_count"]}组 / {st["tem4_50_words_count"]}词 / {st["tem4_50_senses_count"]}义项 / {st["tem4_50_quizzes_count"]}题）</h2>
          <p class="section-desc">完整收录《英语专业四级中低频与偏难词汇辨析全编（50组）》：分义项柯林斯精解 + 每组 3 道随堂辨析例题（共 150 题即时判分）。</p>
        </div>
        <div class="quiz-toolbar">
          <span class="quiz-score" id="quizScore50"></span>
          <button type="button" class="btn-icon" id="resetQuiz50">↺ 重置50组随堂题</button>
        </div>
        {tem4_50_html}
      </section>

      <section class="part-section" id="quizzes">
        <div class="part-header">
          <h2>随堂自测（{st["quiz_count"]}题）</h2>
          <p class="section-desc">点击任意选项即可即时判分并自动展开解析。</p>
        </div>
        <div class="quiz-toolbar">
          <span class="quiz-score" id="quizScore"></span>
          <button type="button" class="btn-icon" id="resetQuiz">↺ 重置自测</button>
        </div>
        {quizzes_html}
      </section>

      <section class="part-section" id="errata">
        <div class="part-header">
          <h2>28 份笔记勘误表（{st["errata_count"]}条）</h2>
          <p class="section-desc">系统梳理原始 28 份课堂笔记中的英文拼写、固定搭配、中文错别字及词义偏差。</p>
        </div>
        {errata_html}
      </section>
    </main>
  </div>
  <script>{JS_SCRIPT}</script>
</body>
</html>
"""


def _format_entry_md(entry: dict, janus: bool = False) -> list[str]:
    lines = [
        f"#### {entry.get('word', '')} `{entry.get('pos', '')}` {entry.get('ipa', '')}",
        f"- **来源标签**：{' / '.join(entry.get('sources', []))}",
        f"- **熟义**：{entry.get('familiar', '')}",
        f"- **僻义核心**：{entry.get('summary', '')}",
    ]
    if janus:
        lines.append(f"- **极 A**：{entry.get('pole_a', '')}")
        lines.append(f"- **极 B**：{entry.get('pole_b', '')}")
    for idx, s in enumerate(entry.get("senses", []), 1):
        lines.append(f"- **义项 {idx}** (`{s.get('pos', '')}`): {s.get('cn', '')}")
        lines.append(f"  - *Collins*: {s.get('collins', '')}")
        lines.append(f"  - *例句*: {s.get('en', '')}")
        lines.append(f"  - *译文*: {s.get('zh', '')}")
        lines.append(f"  - *搭配*: {'；'.join(s.get('collocations', []))}")
    lines.append("")
    return lines


def build_markdown(data: dict) -> str:
    st = data["stats"]
    lines = [
        "# TEM-4 与考研英语一熟词僻义词汇全集",
        "",
        "## 总览与统计",
        "",
        f"- **精讲词条**：{st['total_cards']} 词（含 {st['janus_count']} 个正反同词）",
        f"- **深度僻义义项**：{st['total_senses']} 条",
        f"- **TEM-4 高频辨析**：{st['tem4_100_groups_count']} 组（{st['tem4_100_words_count']} 词）",
        f"- **TEM-4 中低频偏难辨析**：{st['tem4_50_groups_count']} 组（{st['tem4_50_words_count']} 词 / {st['tem4_50_senses_count']} 义项 / {st['tem4_50_quizzes_count']} 题）",
        f"- **高难形近辨析**：{st['trap_groups_count']} 组（{st['trap_items_count']} 词）",
        f"- **核心高频短语家族**：{st['phrase_families_count']} 组（{st['phrase_count']} 条）",
        f"- **随堂自测**：{st['quiz_count'] + st['tem4_50_quizzes_count']} 题（熟词僻义 {st['quiz_count']} 题 + 偏难辨析 {st['tem4_50_quizzes_count']} 题）",
        f"- **笔记勘误**：{st['errata_count']} 条（{st['errata_sections_count']} 类）",
        "",
    ]

    for p in data["parts"]:
        lines.append(f"## {p['title']}（{p['word_count']}词）")
        lines.append("")
        lines.append(p["desc"])
        lines.append("")
        for sp in p["subparts"]:
            lines.append(f"### {sp['title']}（{len(sp['entries'])}词）")
            lines.append("")
            for e in sp["entries"]:
                lines.extend(_format_entry_md(e))

    lines.append("## Part 5 正反同词与高难形近辨析")
    lines.append("")
    lines.append(f"### 正反同词 Janus Words（{st['janus_count']}词）")
    lines.append("")
    for e in data["janus_entries"]:
        lines.extend(_format_entry_md(e, janus=True))

    lines.append(f"### 高难形近辨析（{st['trap_groups_count']}组）")
    lines.append("")
    for g in data["trap_groups"]:
        lines.append(f"#### {g.get('id', '').upper()} · {g.get('title', '')} 【{g.get('source_tag', '')}】")
        lines.append(f"> **辨析总纲**：{g.get('core_diff', '')}")
        lines.append("")
        for it in g.get("items", []):
            lines.append(f"- **{it.get('word', '')}** `{it.get('pos', '')}` {it.get('ipa', '')} — {it.get('meaning', '')}")
            lines.append(f"  - *易混点*: {it.get('trap', '')}")
            lines.append(f"  - *例句*: {it.get('en', '')}（{it.get('zh', '')}）")
            lines.append(f"  - *搭配*: {'；'.join(it.get('collocations', []))}")
        lines.append("")

    lines.append(f"## Part 6 核心高频短语家族（{st['phrase_families_count']}组 / {st['phrase_count']}条）")
    lines.append("")
    for fam in data["phrase_families"]:
        lines.append(f"### {fam.get('id', '')} · {fam.get('anchor', '')}（熟义：{fam.get('familiar', '')}）")
        lines.append("")
        for p in fam.get("phrases", []):
            lines.append(f"- **{p.get('expr', '')}** 【{p.get('source', '')}】：{p.get('meaning', '')}")
            lines.append(f"  - *例句*: {p.get('en', '')}")
            lines.append(f"  - *译文*: {p.get('zh', '')}")
        lines.append("")

    lines.append(f"## Part 7 TEM-4 高频词汇辨析全编（{st['tem4_100_groups_count']}组 / {st['tem4_100_words_count']}词）")
    lines.append("")
    for part in data["tem4_100_parts"]:
        lines.append(f"### {part['title']}")
        lines.append("")
        lines.append(part["desc"])
        lines.append("")
        for g in [x for x in data["tem4_100_groups"] if x["part"] == part["id"]]:
            lines.append(f"#### {g['code']} · {g['title']}")
            lines.append(f"> **辨析总纲**：{g['core_diff']}")
            lines.append("")
            for w in g["words"]:
                lines.append(f"- **{w['word']}** `{w['pos']}` {w['ipa']} — {w['gloss']}")
                lines.append(f"  - *Collins*: {w['collins']}")
                lines.append(f"  - *例句*: {w['en']}（{w['zh']}）")
                lines.append(f"  - *搭配*: {'；'.join(w['collocations'])}")
            lines.append("")

    lines.append(f"## Part 8 TEM-4 中低频与偏难词汇辨析全编（{st['tem4_50_groups_count']}组 / {st['tem4_50_words_count']}词 / {st['tem4_50_senses_count']}义项 / {st['tem4_50_quizzes_count']}题）")
    lines.append("")
    letters_md = ("A", "B", "C", "D")
    for part in data["tem4_50_parts"]:
        lines.append(f"### {part['title']}")
        lines.append("")
        lines.append(part["desc"])
        lines.append("")
        for g in [x for x in data["tem4_50_groups"] if x["part"] == part["id"]]:
            lines.append(f"#### {g['code']} · {g['title']}")
            lines.append(f"> **辨析总纲**：{g['core_diff']}")
            lines.append("")
            for w in g["words"]:
                lines.append(f"- **{w['word']}** `{w['pos']}` {w['ipa']} — {w['gloss']}")
                for s in w["senses"]:
                    lines.append(f"  - **义项 {s['num']}** (`{s['pos']}`): {s['gloss']}")
                    lines.append(f"    - *Collins*: {s['collins']}")
                    lines.append(f"    - *例句*: {s['en']}（{s['zh']}）")
                    lines.append(f"    - *搭配*: {'；'.join(s['collocations'])}")
            lines.append("")
            lines.append(f"**随堂辨析例题（{g['code']}）**")
            lines.append("")
            for q in g["quizzes"]:
                lines.append(f"- **{q['num']}.** {q['q']} ({' / '.join(q['options'])})")
                lines.append(f"  - **答案**：{letters_md[q['answer']]}｜**解析**：{q['explanation']}")
            lines.append("")

    lines.append(f"## 随堂自测（{st['quiz_count']}题）")
    lines.append("")
    letters = ("A", "B", "C", "D")
    q_global = 0
    for key in ("P1", "P2", "P3", "P4", "P5", "P6"):
        qs = data["quizzes"].get(key, [])
        lines.append(f"### {QUIZ_PART_NAMES.get(key, key)}（{len(qs)}题）")
        lines.append("")
        for q in qs:
            q_global += 1
            lines.append(f"**Q{q_global:02d}.** {q.get('q', '')}")
            for idx, opt in enumerate(q.get("options", [])):
                lines.append(f"- {letters[idx]}. {opt}")
            lines.append(f"- **答案**：{q.get('answer', '')}")
            lines.append(f"- **解析**：{q.get('explanation', '')}")
            lines.append("")

    lines.append(f"## 28 份笔记勘误表（{st['errata_count']}条）")
    lines.append("")
    for sec in data["errata_sections"]:
        lines.append(f"### {sec.get('title', '')}（{len(sec.get('items', []))}条）")
        lines.append("")
        lines.append(sec.get("desc", ""))
        lines.append("")
        lines.append("| 来源笔记 | 原笔记误写 | 规范更正 | 勘误说明 |")
        lines.append("| --- | --- | --- | --- |")
        for it in sec.get("items", []):
            sf = str(it.get("source_file", "")).replace("|", "\\|")
            wr = str(it.get("wrong", "")).replace("|", "\\|")
            rg = str(it.get("right", "")).replace("|", "\\|")
            nt = str(it.get("note", "")).replace("|", "\\|")
            lines.append(f"| {sf} | {wr} | {rg} | {nt} |")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    data = load_all_data()
    html_text = build_html(data)
    md_text = build_markdown(data)

    HTML_OUT.write_text(html_text, encoding="utf-8")
    MD_OUT.write_text(md_text, encoding="utf-8")

    print(f"Generated HTML: {HTML_OUT} ({HTML_OUT.stat().st_size:,} bytes)")
    print(f"Generated MD:   {MD_OUT} ({MD_OUT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
