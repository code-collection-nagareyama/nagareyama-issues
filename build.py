#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""data/issues.json から docs/ の静的サイトと GitHub Issue ひな型を生成する。

    python build.py

生成物は docs/ 以下と .github/ISSUE_TEMPLATE/（カードごとの yml）。
GitHub Pages / Cloudflare Pages は main ブランチの /docs を公開する設定を想定。
"""

import html
import json
import os
import shutil
from urllib.parse import quote, urlencode

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "issues.json")
OUT = os.path.join(ROOT, "docs")

SITE_TITLE = "Nagareyama Issues"
SITE_BRAND = "Nagareyama Issues"
SITE_TAGLINE = "データをもとに描きだした課題"
UDC_URL = "https://urbandata-challenge.jp/udc2026_entry"
UDC_LABEL = "アーバンデータチャレンジ2026 ／ SSoT for Nagareyama Team"
GITHUB_REPO = "code-collection-nagareyama/nagareyama-issues"
SITE_ORIGIN = "https://nagareyama-issues.pages.dev"
ISSUE_TEMPLATE_DIR = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE")
ISSUE_TEMPLATE_OTHER = "zz-other.yml"

ISSUE_KIND_OPTIONS = [
    "事実・データの誤り",
    "表現・書きぶりの改善",
    "足りない視点・論点",
    "活用のアイデア",
    "その他",
]
ISSUE_BLOCK_OPTIONS = [
    "カード全体",
    "1. だれの、どの場面か",
    "2. 困っている場面",
    "3. ユーザーストーリー",
    "4. 根拠",
    "5. 活用のかたち",
    "6. どう測るか",
    "7. 実現度と足りないデータ",
]

# テーマの並び順を決めるためだけの一覧。
# 以前はテーマごとに色を割り当てていたが、1テーマにつきカードは1枚で、
# 色がまとまりを示していなかった。サイトの緑ひとつに寄せ、テーマは文字で見分ける。
THEME_ORDER = [
    "移動・交通",
    "暮らし・商業",
    "安全・道路",
    "防災",
    "防災 × 福祉",
    "子育て",
    "施設・行政",
    "財政",
    "健康・救急",
    "環境",
]

# ---------------------------------------------------------------- icons
# 48x48 のグリッドに線で描く。fill は none、stroke は currentColor。
# シーン図とカードで共通に使うため <symbol> として1回だけ吐く。
ICONS = {
    "elder": """<circle cx="17" cy="11" r="5.5"/><path d="M17 17v12M9.5 21h15M17 29l-4.5 13M17 29l4.5 13"/><path d="M33 20v23M28.5 21h4.5"/>""",
    "parentchild": """<circle cx="15" cy="10" r="5"/><path d="M15 15v11M8 20h14M15 26l-4 13M15 26l4 13"/><circle cx="33" cy="21" r="4"/><path d="M33 25v7M28 28h10M33 32l-2.5 8M33 32l2.5 8"/><path d="M22 28h6"/>""",
    "people": """<circle cx="12" cy="14" r="4.5"/><path d="M5 34c0-5 3-9 7-9s7 4 7 9"/><circle cx="36" cy="14" r="4.5"/><path d="M29 34c0-5 3-9 7-9s7 4 7 9"/><circle cx="24" cy="20" r="5.5"/><path d="M15 42c0-6 4-11 9-11s9 5 9 11"/>""",
    "bus": """<rect x="6" y="10" width="36" height="23" rx="4"/><path d="M6 21h36M15 15v6M24 15v6M33 15v6"/><circle cx="14" cy="37" r="3.5"/><circle cx="34" cy="37" r="3.5"/>""",
    "busstop": """<rect x="11" y="5" width="26" height="14" rx="3"/><path d="M24 19v25M16 44h16"/><path d="M17 12h14"/>""",
    "basket": """<path d="M9 17h30l-3.5 22a2 2 0 0 1-2 2h-19a2 2 0 0 1-2-2z"/><path d="M17 17l4-10M31 17l-4-10"/><path d="M19 24v10M29 24v10"/>""",
    "shop": """<path d="M7 18h34v21a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2z"/><path d="M6 18l4-9h28l4 9"/><path d="M19 41V28h10v13"/>""",
    "home": """<path d="M7 23L24 9l17 14"/><path d="M12 22v18h24V22"/><path d="M20 40V29h8v11"/>""",
    "building": """<rect x="11" y="6" width="26" height="36" rx="2"/><path d="M17 14h4M27 14h4M17 22h4M27 22h4M17 30h4M27 30h4"/><path d="M20 42v-6h8v6"/>""",
    "school": """<path d="M8 21L24 11l16 10"/><path d="M11 21v20h26V21"/><path d="M24 11V4h8v5h-8"/><path d="M20 41V30h8v11"/>""",
    "hospital": """<rect x="8" y="13" width="32" height="29" rx="3"/><path d="M24 20v15M16.5 27.5h15"/><path d="M17 13V7h14v6"/>""",
    "heart": """<path d="M24 41C10 31 7 22 13 16.5c4.6-4.2 9.7-.8 11 3 1.3-3.8 6.4-7.2 11-3C41 22 38 31 24 41z"/><path d="M25 19l-4.5 8h6l-3.5 8"/>""",
    "flood": """<path d="M13 25l11-10 11 10"/><path d="M17 25v8M31 25v8"/><path d="M5 34c4-4 8-4 12 0s8 4 12 0 8-4 12 0"/><path d="M5 42c4-4 8-4 12 0s8 4 12 0 8-4 12 0"/>""",
    "shelter": """<path d="M8 20L24 8l16 12"/><path d="M12 20v20h24V20"/><path d="M24 40V25"/><path d="M18 31l6-6 6 6"/>""",
    "trash": """<path d="M11 15h26l-2.2 25a2 2 0 0 1-2 1.8H15.2a2 2 0 0 1-2-1.8z"/><path d="M7 15h34"/><path d="M18 15v-4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v4"/><path d="M20 22v12M28 22v12"/>""",
    "calendar": """<rect x="7" y="11" width="34" height="31" rx="3"/><path d="M7 21h34M16 6v9M32 6v9"/><circle cx="17" cy="29" r="1.8"/><circle cx="24" cy="29" r="1.8"/><circle cx="31" cy="29" r="1.8"/><circle cx="17" cy="36" r="1.8"/>""",
    "clock": """<circle cx="24" cy="24" r="17"/><path d="M24 12v12l8 6"/>""",
    "map": """<path d="M6 14l12-5 12 5 12-5v25l-12 5-12-5-12 5z"/><path d="M18 9v25M30 14v25"/>""",
    "coin": """<circle cx="24" cy="24" r="16"/><path d="M17 15l7 9 7-9"/><path d="M24 24v13M18 27h12M18 32h12"/>""",
    "doc": """<path d="M12 5h16l9 9v29a2 2 0 0 1-2 2H12a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/><path d="M28 5v10h9"/><path d="M17 24h14M17 31h14M17 38h8"/>""",
    "phone": """<rect x="14" y="4" width="20" height="40" rx="4"/><path d="M20 9h8"/><circle cx="24" cy="38" r="2"/>""",
    "search": """<circle cx="21" cy="21" r="13"/><path d="M30.5 30.5L42 42"/>""",
    "question": """<circle cx="24" cy="24" r="17"/><path d="M19 19a5 5 0 1 1 6.5 4.8c-1 .4-1.5 1.2-1.5 2.2v2"/><circle cx="24" cy="34" r="1.8"/>""",
    "alert": """<path d="M24 7l19 33H5z"/><path d="M24 19v11"/><circle cx="24" cy="35" r="1.8"/>""",
    "wall": """<rect x="6" y="11" width="36" height="26" rx="2"/><path d="M6 20h36M6 28h36"/><path d="M18 11v9M30 11v9M13 20v8M25 20v8M37 20v8M18 28v9M30 28v9"/>""",
    "chart": """<path d="M9 7v33h33"/><rect x="14" y="26" width="6" height="14"/><rect x="24" y="18" width="6" height="22"/><rect x="34" y="11" width="6" height="29"/>""",
    "park": """<path d="M24 42V26"/><circle cx="24" cy="18" r="11"/><path d="M24 30l-7-6M24 33l7-6"/>""",
    "bicycle": """<circle cx="12" cy="33" r="8"/><circle cx="36" cy="33" r="8"/><path d="M12 33l8-14h9M20 19l10 14M27 19h7"/>""",
    "car": """<path d="M9 29l4-11a3 3 0 0 1 3-2h16a3 3 0 0 1 3 2l4 11"/><rect x="6" y="29" width="36" height="9" rx="3"/><circle cx="15" cy="40" r="2.5"/><circle cx="33" cy="40" r="2.5"/>""",
}

ICON_LABEL = {
    "elder": "高齢者",
    "parentchild": "親子",
    "people": "人びと",
    "bus": "バス",
    "busstop": "バス停",
    "basket": "買い物",
    "shop": "店舗",
    "home": "住まい",
    "building": "施設",
    "school": "学校",
    "hospital": "病院",
    "heart": "救急",
    "flood": "浸水",
    "shelter": "避難所",
    "trash": "ごみ",
    "calendar": "日程",
    "clock": "時間",
    "map": "地図",
    "coin": "財政",
    "doc": "書類",
    "phone": "スマホ",
    "search": "検索",
    "question": "わからない",
    "alert": "注意",
    "wall": "壁",
    "chart": "グラフ",
    "park": "緑地",
    "bicycle": "自転車",
    "car": "車",
}

STAGES = [("いま", "now"), ("ぶつかる壁", "wall"), ("こうしたい", "wish")]


def esc(s):
    return html.escape(str(s), quote=True)


# 行頭に置かない文字（禁則処理）。前の行にぶら下げる。
NO_LINE_START = "、。，．・：；）］｝」』〉》ー！？!?,.）】"


def wrap_jp(text, per_line=15, max_lines=4):
    """句読点の直後を優先して折り返す。無いときだけ字数で切る。"""
    prefer = "。、．，!？"
    chunks, buf = [], ""
    for ch in text:
        buf += ch
        if ch in prefer:
            chunks.append(buf)
            buf = ""
    if buf:
        chunks.append(buf)

    lines, cur = [], ""
    for chunk in chunks:
        if cur and len(cur) + len(chunk) > per_line + 2:
            lines.append(cur)
            cur = ""
        cur += chunk
        while len(cur) > per_line + 4:
            cut = per_line
            while cut < len(cur) and cur[cut] in NO_LINE_START:
                cut += 1
            if cut >= len(cur):
                break
            lines.append(cur[:cut])
            cur = cur[cut:]
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        last = lines[max_lines - 1]
        lines = lines[: max_lines - 1] + [last[: max(1, per_line - 1)] + "…"]
    return lines


def icon_defs():
    parts = []
    for name, body in ICONS.items():
        parts.append(
            f'<symbol id="i-{name}" viewBox="0 0 48 48" fill="none" stroke="currentColor" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{body}</symbol>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" '
        'style="position:absolute" aria-hidden="true"><defs>' + "".join(parts) + "</defs></svg>"
    )


def use_icon(name, size=24, cls=""):
    if name not in ICONS:
        name = "question"
    c = f' class="{cls}"' if cls else ""
    return (
        f'<svg{c} width="{size}" height="{size}" viewBox="0 0 48 48" aria-hidden="true">'
        f'<use href="#i-{name}"/></svg>'
    )


def scene_svg(panels, vertical=False):
    """困っているシーンの3コマ図。全カード同じ骨格で、アイコンと文だけが変わる。

    vertical=True は狭い画面用に縦へ積んだもの。横並びは最低640px要るため、
    スマホでは図の中で横スクロールさせないと読めなかった。
    """
    pw = 240
    gap = 34
    rows = [wrap_jp(p["text"], per_line=14, max_lines=4) for p in panels[:3]]
    if vertical:
        # 縦積みではコマの高さを本文の行数に合わせる。3コマの高さをそろえる
        # 必要があるのは横並びのときだけで、縦でそろえると下が大きく空く。
        hs = [max(176, 138 + (len(ln) - 1) * 21 + 26) for ln in rows]
        pos, y = [], 6
        for h in hs:
            pos.append((0, y))
            y += h + gap
        W, H = pw, y - gap + 6
        cls = "scene scene-v"
    else:
        ph = 232
        hs = [ph] * 3
        W, H = 780, 244
        pos = [(x, 6) for x in (0, 270, 540)]
        cls = "scene scene-h"
    out = [
        f'<svg class="{cls}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="困っている場面の3コマ図" xmlns="http://www.w3.org/2000/svg">'
    ]
    for i, p in enumerate(panels[:3]):
        x, y = pos[i]
        label, kind = STAGES[i]
        out.append(f'<g class="pnl pnl-{kind}" transform="translate({x},{y})">')
        ph = hs[i]
        out.append(f'<rect class="pnl-bg" x="0" y="0" width="{pw}" height="{ph}" rx="14"/>')
        out.append(f'<rect class="pnl-tab" x="14" y="14" width="{len(label)*13+18}" height="24" rx="12"/>')
        out.append(f'<text class="pnl-tablabel" x="{14+ (len(label)*13+18)/2}" y="30" text-anchor="middle">{esc(label)}</text>')
        out.append(f'<g class="pnl-icon" transform="translate({pw/2-30},52)">')
        out.append(f'<svg x="0" y="0" width="60" height="60" viewBox="0 0 48 48"><use href="#i-{p["icon"] if p["icon"] in ICONS else "question"}"/></svg>')
        out.append("</g>")
        lines = rows[i]
        y0 = 138
        for j, ln in enumerate(lines):
            out.append(
                f'<text class="pnl-text" x="{pw/2}" y="{y0 + j*21}" text-anchor="middle">{esc(ln)}</text>'
            )
        out.append("</g>")
        if i < 2:
            if vertical:
                ay = y + ph + 8
                out.append(
                    f'<g class="arrow"><path d="M{pw/2} {ay}v14"/>'
                    f'<path d="M{pw/2-5} {ay+9}l5 5 5-5"/></g>'
                )
            else:
                ax = x + pw + 6
                out.append(
                    f'<g class="arrow"><path d="M{ax} 122h14"/>'
                    f'<path d="M{ax+9} 117l5 5-5 5"/></g>'
                )
    out.append("</svg>")
    return "".join(out)


def scene_both(panels):
    """広い画面は横並び、狭い画面は縦積み。CSS でどちらか一方だけを出す。"""
    return scene_svg(panels) + scene_svg(panels, vertical=True)


def yq(s):
    """JSON 文字列は YAML の二重引用符としても使える。"""
    return json.dumps(s, ensure_ascii=False)


def yaml_block(text, indent):
    pad = " " * indent
    lines = text.replace("\r\n", "\n").replace("\r", "\n").rstrip().split("\n")
    return "\n".join(pad + line.rstrip() if line.strip() else "" for line in lines)


def yaml_str_list(items, indent):
    pad = " " * indent
    return "\n".join(f"{pad}- {yq(x)}" for x in items)


def card_label(it):
    return f"{it['id']} {it['title']}"


def card_page_url(it):
    return f"{SITE_ORIGIN}/issues/{it['slug']}.html"


def issue_template_filename(it):
    return f"{it['id'].lower()}-{it['slug']}.yml"


def github_issue_url(it):
    """カード詳細から、そのカード用の Issue テンプレートを開く。"""
    params = urlencode(
        {
            "template": issue_template_filename(it),
            "title": f"[{it['id']}] ",
        },
        quote_via=quote,
        safe="",
    )
    return f"https://github.com/{GITHUB_REPO}/issues/new?{params}"


def github_issue_chooser_url():
    return f"https://github.com/{GITHUB_REPO}/issues/new/choose"


def issue_form_fields(card_value=None, card_options=None):
    """kind / block / note と、対象カード欄。"""
    if card_options is not None:
        card_field = (
            "  - type: dropdown\n"
            "    id: card\n"
            "    attributes:\n"
            f"      label: {yq('対象のカード')}\n"
            f"      description: {yq('どの課題カードについての気づきか。サイト全体の話なら「特定しない」を選んでください。')}\n"
            "      options:\n"
            f"{yaml_str_list(card_options, 8)}\n"
            "    validations:\n"
            "      required: true\n"
        )
    else:
        card_field = (
            "  - type: input\n"
            "    id: card\n"
            "    attributes:\n"
            f"      label: {yq('対象のカード')}\n"
            f"      description: {yq('このひな型はこのカード用です。変えなくて大丈夫です。')}\n"
            f"      value: {yq(card_value)}\n"
            "    validations:\n"
            "      required: true\n"
        )
    return (
        card_field
        + "  - type: dropdown\n"
        "    id: kind\n"
        "    attributes:\n"
        f"      label: {yq('気づきの種類')}\n"
        "      options:\n"
        f"{yaml_str_list(ISSUE_KIND_OPTIONS, 8)}\n"
        "    validations:\n"
        "      required: true\n"
        "  - type: dropdown\n"
        "    id: block\n"
        "    attributes:\n"
        f"      label: {yq('主にどのブロックか')}\n"
        f"      description: {yq('カードの7ブロックのうち、いちばん近いもの。')}\n"
        "      options:\n"
        f"{yaml_str_list(ISSUE_BLOCK_OPTIONS, 8)}\n"
        "  - type: textarea\n"
        "    id: note\n"
        "    attributes:\n"
        f"      label: {yq('気づいたこと')}\n"
        f"      description: {yq('該当箇所や出典があると助かります。')}\n"
        "      placeholder: |\n"
        + yaml_block("例: 根拠のオープンデータで○○とあるが、カタログでは△△になっている。", 8)
        + "\n    validations:\n"
        "      required: true\n"
    )


def card_template_intro(it):
    od_lines = "\n".join(
        f"- {e['name']}（{e['cat']}）" for e in it["evidence"]["opendata"]
    )
    pain = it["pain"]
    return "\n".join(
        [
            f"## {card_label(it)}",
            f"テーマ: {it['theme']}",
            "",
            it["catch"],
            "",
            f"- だれ: {it['persona']['label']}",
            f"- いつ / どこで: {pain['when']} / {pain['where']}",
            f"- 何に困るか: {pain['what']}",
            "",
            "### 根拠に使っているオープンデータ",
            od_lines,
            "",
            f"カードの全文: {card_page_url(it)}",
            "",
            "上の内容を見ながら、気づいたことを下の欄に書いてください。",
        ]
    )


def render_card_issue_template(it):
    intro = card_template_intro(it)
    return (
        "# Generated by build.py from data/issues.json. Do not edit by hand.\n"
        f"name: {yq(card_label(it))}\n"
        f"description: {yq(it['theme'] + 'の課題カードへの気づき')}\n"
        f"title: {yq('[' + it['id'] + '] ')}\n"
        'labels: ["question"]\n'
        "body:\n"
        "  - type: markdown\n"
        "    attributes:\n"
        "      value: |\n"
        f"{yaml_block(intro, 8)}\n"
        f"{issue_form_fields(card_value=card_label(it))}"
    )


def render_other_issue_template(issues):
    options = [card_label(it) for it in issues] + ["特定しない（サイト全体・その他）"]
    intro = (
        "特定の課題カードに当てはまらないときや、カードをまだ決めていないときに使います。\n"
        "カードが分かっている場合は、一覧からそのカードのひな型を選ぶか、"
        f"サイト（{SITE_ORIGIN}）のカードページから起票してください。"
    )
    return (
        "# Generated by build.py from data/issues.json. Do not edit by hand.\n"
        f"name: {yq('サイト全体・その他')}\n"
        f"description: {yq('カードを特定できないとき、サイト全体への気づき')}\n"
        f"title: {yq('[その他] ')}\n"
        'labels: ["question"]\n'
        "body:\n"
        "  - type: markdown\n"
        "    attributes:\n"
        "      value: |\n"
        f"{yaml_block(intro, 8)}\n"
        f"{issue_form_fields(card_options=options)}"
    )


def write_issue_templates(issues):
    os.makedirs(ISSUE_TEMPLATE_DIR, exist_ok=True)
    written = {ISSUE_TEMPLATE_OTHER}
    other_path = os.path.join(ISSUE_TEMPLATE_DIR, ISSUE_TEMPLATE_OTHER)
    with open(other_path, "w", encoding="utf-8") as fh:
        fh.write(render_other_issue_template(issues))
    for it in issues:
        name = issue_template_filename(it)
        written.add(name)
        path = os.path.join(ISSUE_TEMPLATE_DIR, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_card_issue_template(it))
    for fn in os.listdir(ISSUE_TEMPLATE_DIR):
        if not fn.endswith((".yml", ".yaml")):
            continue
        if fn in ("config.yml",) or fn in written:
            continue
        os.remove(os.path.join(ISSUE_TEMPLATE_DIR, fn))
    return written


def report_button(it, extra_class=""):
    cls = "gh-issue" + (f" {extra_class}" if extra_class else "")
    return (
        f'<a class="{cls}" href="{esc(github_issue_url(it))}" '
        f'target="_blank" rel="noopener noreferrer">'
        f'このカードへの気づきを起票する<span class="vh">（新しいタブで開きます）</span></a>'
    )


def meter(value, maximum=5, label=""):
    dots = "".join(
        f'<span class="dot{" on" if i < value else ""}"></span>' for i in range(maximum)
    )
    name = f"{label}: {value}/{maximum}" if label else f"{value}/{maximum}"
    return f'<span class="meter" role="img" aria-label="{esc(name)}" title="{esc(name)}">{dots}</span>'


# ---------------------------------------------------------------- layout
def nav_link(label, href, current, name):
    cls = "nav-link active" if current == name else "nav-link"
    cur = ' aria-current="page"' if current == name else ""
    return f'<a class="{cls}" href="{href}"{cur}>{label}</a>'


# Google Search Console の所有確認（トップページだけに置く。消すと確認が外れる）
GOOGLE_VERIFY = '\n<meta name="google-site-verification" content="6wdu4fyJrDrQLyj5YKwZfVMJETxjMl-nwqYjIBVXrlc">'
OG_IMAGE = "assets/og-issues.png"  # static/ から写す。1200×630
OG_ALT = "緑の流山市の形と「データから描いた、流山の社会課題 10枚」の文字"
OTHER_SERVICES = [
    ("流山の議会とオープンデータを、AIで調べる・作る", "https://nagareyama-gikai-search.demo-dashboard.workers.dev/",
     "議会の資料と市のオープンデータを、Claude や ChatGPT につないで調べる仕組み"),
    ("Nagareyama SafeRoute", "https://nagareyama-bousai-map.demo-dashboard.workers.dev/",
     "大雨のとき避難所まで歩いて何分かの目安と、議会での防災の議論"),
    ("note の連載", "https://note.com/ssot4nagareyama", "使い方と、作り方の記録"),
]


def page_url(path):
    """Cloudflare Pages は .html を外したURLで配る。path は "" / "template" / "issues/<slug>"。"""
    return f"{SITE_ORIGIN}/{path}"


def og_tags(title, desc, path):
    url = page_url(path)
    return f"""<!-- OGP -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_ORIGIN}/{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(OG_ALT)}">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<!-- /OGP -->"""


def other_services_html():
    items = "\n".join(
        f'        <li><a href="{url}" target="_blank" rel="noopener noreferrer">{esc(name)}</a>：{esc(note)}</li>'
        for name, url, note in OTHER_SERVICES
    )
    return f"""      <p class="footer-title footer-services-title">SSoT for Nagareyama のほかのサービス</p>
      <ul class="footer-services">
{items}
      </ul>"""


def page(title, body, css_depth=0, desc="", nav="index", path=""):
    up = "../" * css_depth
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{og_tags(title, desc, path)}{GOOGLE_VERIFY if path == "" else ""}
<link rel="stylesheet" href="{up}assets/site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%97%BE%3C/text%3E%3C/svg%3E">
</head>
<body>
{icon_defs()}
<a class="skip" href="#main">本文へ移動</a>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{up}index.html">{SITE_BRAND}</a>
    <nav class="nav" aria-label="サイト内のリンク">
      {nav_link("課題一覧", up + "index.html", nav, "index")}
      {nav_link("テンプレート", up + "template.html", nav, "template")}
      {nav_link("データ出典", up + "sources.html", nav, "sources")}
    </nav>
  </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-title">{SITE_BRAND}</p>
      <p>開発・運営：SSoT for Nagareyama Team<br>
        <a href="{UDC_URL}" target="_blank" rel="noopener noreferrer">アーバンデータチャレンジ2026</a> の取り組みとして開発</p>
      <ul class="footer-links">
        <li><a href="{up}template.html">テンプレート</a></li>
        <li><a href="{up}sources.html">データ出典</a></li>
        <li><a href="https://github.com/{GITHUB_REPO}" target="_blank" rel="noopener noreferrer">GitHub リポジトリ</a></li>
      </ul>
{other_services_html()}
    </div>
    <div class="footer-small">
      <p>出典：<a href="https://www.city.nagareyama.chiba.jp/opendata/1042063/1042065.html" target="_blank" rel="noopener noreferrer">流山市オープンデータカタログサイト</a>（259データセット）、流山市議会 会議録（2018〜2026年）、ながれやままちづくり達成度アンケート自由記述（13,561件）をもとに、SSoT for Nagareyama Team が加工して作成</p>
      <p>本サイトは流山市・流山市議会の公式サイトではありません。課題の整理と活用のアイデアは SSoT for Nagareyama Team によるもので、流山市の見解ではありません。会議録の要約は機械処理を含みます。引用は原典を確認してください。</p>
    </div>
  </div>
</footer>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
"""


def render_index(d):
    m = d["meta"]
    ctx = "".join(
        f'<div class="stat"><div class="stat-v">{esc(c["value"])}</div>'
        f'<div class="stat-l">{esc(c["label"])}</div>'
        f'<div class="stat-n">{esc(c["note"])}</div></div>'
        for c in m["context"]
    )
    themes = sorted({i["theme"] for i in d["issues"]}, key=THEME_ORDER.index)
    chips = (
        '<button type="button" class="chip chip-all on" data-all="1"'
        ' aria-pressed="true">すべて</button>'
    ) + "".join(
        f'<button type="button" class="chip" data-theme="{esc(t)}" aria-pressed="false"'
        f'>{esc(t)}</button>'
        for t in themes
    )
    cards = []
    for it in d["issues"]:
        f = it["feasibility"]
        cards.append(f"""
<a class="card" href="issues/{esc(it['slug'])}.html" data-theme="{esc(it['theme'])}" data-data="{f['data']}" data-diff="{f['difficulty']}" aria-labelledby="lbl-{esc(it['id'])}">
  <div class="card-head">
    <span class="card-id">{esc(it['id'])}</span>
    <span class="card-theme">{esc(it['theme'])}</span>
  </div>
  <div class="card-body">
    <span class="card-ico">{use_icon(it['persona'].get('icon','question'), 34)}</span>
    <div>
      <h3 id="lbl-{esc(it['id'])}">{esc(it['title'])}</h3>
      <p class="card-catch">{esc(it['catch'])}</p>
    </div>
  </div>
  <div class="card-foot">
    <span class="badges">
      <span class="badge">OD {len(it['evidence']['opendata'])}</span>
      <span class="badge">議会 {len(it['evidence']['council'])}</span>
      <span class="badge">声 {len(it['evidence'].get('voice', []))}</span>
    </span>
    <span class="meters">
      <span class="meter-lbl">データ</span>{meter(f['data'], label='データ充足度')}
      <span class="meter-lbl">難易度</span>{meter(f['difficulty'], label='実装難易度')}
    </span>
  </div>
</a>""")

    backlog = "".join(
        f'<li><strong>{esc(b["title"])}</strong><span>{esc(b["note"])}</span></li>'
        for b in d.get("backlog", [])
    )

    body = f"""
<section class="hero">
  <p class="kicker">{UDC_LABEL}</p>
  <h1>{esc(m['subtitle'])}</h1>
  <p class="lede">
    市が公開している{m['counts']['datasets']}データセット（{m['counts']['files']}ファイル・{esc(m['counts']['bytes_label'])}）と、
    {esc(m['counts']['minutes_years'])}年の市議会会議録、まちづくり達成度アンケートの自由記述{m['counts']['survey_comments']:,}件を突き合わせて、
    想定される社会課題を10枚のカードに描きました。
    すべてのカードは<a href="template.html">同じスキーム</a>に沿っています。
    読んで気づいたことは、各カードのページから GitHub Issue に起票できます。
    GitHub の <a href="{esc(github_issue_chooser_url())}">New issue</a> からも、カードごとのひな型を選べます。
  </p>
  <p class="lede note">
    <a href="{UDC_URL}" target="_blank" rel="noopener noreferrer">アーバンデータチャレンジ2026</a>
    の取り組みとして、SSoT for Nagareyama Team が開発・運営しています。
    アーバンデータチャレンジは、自治体などが公開するデータを使って地域の課題に取り組む作品を募るコンテストです。
  </p>
  <div class="stats">{ctx}</div>
</section>

<section class="filters" aria-label="絞り込みと並び替え" id="filters" hidden>
  <div class="filter-row">
    <span class="filter-lbl" id="lbl-theme">テーマ <small>複数選べます</small></span>
    <div class="chips" role="group" aria-labelledby="lbl-theme">{chips}</div>
  </div>
  <div class="filter-row">
    <span class="filter-lbl" id="lbl-sort">並び替え</span>
    <div class="chips" role="group" aria-labelledby="lbl-sort">
      <button type="button" class="chip sort on" data-sort="id" aria-pressed="true">番号順</button>
      <button type="button" class="chip sort" data-sort="data" aria-pressed="false">データが揃っている順</button>
      <button type="button" class="chip sort" data-sort="easy" aria-pressed="false">作りやすい順</button>
    </div>
  </div>
  <p class="filter-count" aria-live="polite"><span id="count">{len(d['issues'])}</span> 件</p>
</section>

<p class="empty" id="empty" hidden>えらんだテーマのカードはありません。
  <button type="button" class="chip" id="empty-reset">すべて表示する</button></p>

<h2 class="vh">課題カード一覧</h2>
<section class="grid" id="grid">{''.join(cards)}</section>

<section class="backlog">
  <h2>次に整理したい候補</h2>
  <p class="sub">同じスキームで書ける材料はあるが、今回の10枚には入れなかったもの。</p>
  <ul class="backlog-list">{backlog}</ul>
</section>
"""
    desc = (
        f"{m['subtitle']}。流山市のオープンデータと市議会の議論を突き合わせ、"
        "想定される社会課題を10枚のカードに整理しました。"
        "アーバンデータチャレンジ2026の取り組みとして SSoT for Nagareyama Team が開発しました。"
    )
    return page(f"{SITE_TITLE} — {m['subtitle']}", body, 0, desc, nav="index", path="")


def render_issue(it, prev_it, next_it):
    f = it["feasibility"]
    p = it["persona"]
    pain = it["pain"]

    stories = "".join(
        f"""<li class="story">
  <span class="story-part"><span class="story-k">だれとして</span>{esc(s['as'])}</span>
  <span class="story-part"><span class="story-k">何がしたい</span>{esc(s['want'])}</span>
  <span class="story-part"><span class="story-k">なぜなら</span>{esc(s['so'])}</span>
</li>"""
        for s in it["stories"]
    )

    od = "".join(
        f'<li><div class="ev-name">{esc(e["name"])}</div>'
        f'<div class="ev-cat">{esc(e["cat"])}</div>'
        f'<div class="ev-fact">{esc(e["fact"])}</div></li>'
        for e in it["evidence"]["opendata"]
    )
    council = "".join(
        f'<li><div class="ev-name">{esc(e["topic"])} <span class="ev-yr">{esc(e["years"])}</span></div>'
        f'<div class="ev-fact">{esc(e["gist"])}</div></li>'
        for e in it["evidence"]["council"]
    )
    voices = "".join(
        f'<li><blockquote>{esc(v["quote"])}</blockquote>'
        f'<cite>{esc(v["year"])}年・{esc(v["area"])}</cite></li>'
        for v in it["evidence"].get("voice", [])
    )
    voice_block = (
        f'<div class="ev-col"><h3><span class="ev-tag">市民の声</span>まちづくり達成度アンケート 自由記述</h3><ul class="voices">{voices}</ul></div>'
        if voices
        else ""
    )

    what = "".join(f"<li>{esc(w)}</li>" for w in it["solution"]["what"])
    kpi = "".join(f"<li>{esc(k)}</li>" for k in it["kpi"])
    missing = "".join(f"<li>{esc(x)}</li>" for x in f["missing"])

    flow_ds = "".join(
        f'<span class="flow-chip">{esc(e["name"])}</span>' for e in it["evidence"]["opendata"]
    )

    nav = []
    if prev_it:
        nav.append(f'<a class="pn prev" href="{esc(prev_it["slug"])}.html"><span>← {esc(prev_it["id"])}</span>{esc(prev_it["title"])}</a>')
    else:
        nav.append("<span></span>")
    if next_it:
        nav.append(f'<a class="pn next" href="{esc(next_it["slug"])}.html"><span>{esc(next_it["id"])} →</span>{esc(next_it["title"])}</a>')
    else:
        nav.append("<span></span>")

    body = f"""
<article class="issue">
  <nav class="crumbs" aria-label="現在位置"><a href="../index.html">課題一覧</a> <span>/</span> {esc(it['id'])}</nav>

  <header class="issue-head">
    <span class="card-theme big">{esc(it['theme'])}</span>
    <h1>{esc(it['title'])}</h1>
    <p class="issue-catch">{esc(it['catch'])}</p>
    <p class="issue-actions">{report_button(it)}</p>
  </header>

  <section class="block persona-block">
    <h2><span class="n">1</span>だれの、どの場面か</h2>
    <div class="persona">
      <span class="persona-ico">{use_icon(p.get('icon','question'), 44)}</span>
      <div>
        <div class="persona-label">{esc(p['label'])}</div>
        <p>{esc(p['situation'])}</p>
      </div>
    </div>
    <dl class="pain">
      <div><dt>いつ</dt><dd>{esc(pain['when'])}</dd></div>
      <div><dt>どこで</dt><dd>{esc(pain['where'])}</dd></div>
      <div><dt>何に困るか</dt><dd>{esc(pain['what'])}</dd></div>
      <div><dt>今はどうしているか</dt><dd>{esc(pain['now'])}</dd></div>
    </dl>
  </section>

  <section class="block">
    <h2><span class="n">2</span>困っている場面</h2>
    <div class="scene-wrap">{scene_both(it['scene']['panels'])}</div>
  </section>

  <section class="block">
    <h2><span class="n">3</span>ユーザーストーリー</h2>
    <ul class="stories">{stories}</ul>
  </section>

  <section class="block">
    <h2><span class="n">4</span>根拠</h2>
    <div class="evidence">
      <div class="ev-col">
        <h3><span class="ev-tag">オープンデータ</span>使えるデータセット</h3>
        <ul class="ev-list">{od}</ul>
      </div>
      <div class="ev-col">
        <h3><span class="ev-tag">議会</span>会議録から読み取れる論点</h3>
        <ul class="ev-list">{council}</ul>
      </div>
      {voice_block}
    </div>
  </section>

  <section class="block">
    <h2><span class="n">5</span>オープンデータ活用のかたち</h2>
    <div class="flow">
      <div class="flow-step">
        <div class="flow-lbl">使うデータ</div>
        <div class="flow-chips">{flow_ds}</div>
      </div>
      <div class="flow-arrow">→</div>
      <div class="flow-step">
        <div class="flow-lbl">つくるもの</div>
        <div class="flow-form">{esc(it['solution']['form'])}</div>
      </div>
      <div class="flow-arrow">→</div>
      <div class="flow-step">
        <div class="flow-lbl">届く人</div>
        <div class="flow-who">{esc(it['solution']['who'])}</div>
      </div>
    </div>
    <ul class="features">{what}</ul>
  </section>

  <section class="block two">
    <div>
      <h2><span class="n">6</span>どう測るか</h2>
      <ul class="kpi">{kpi}</ul>
    </div>
    <div>
      <h2><span class="n">7</span>実現度と、足りないデータ</h2>
      <div class="feas">
        <div class="feas-row"><span>データ充足度</span>{meter(f['data'], label='データ充足度')}<em>{f['data']}/5</em></div>
        <div class="feas-row"><span>実装難易度</span>{meter(f['difficulty'], label='実装難易度')}<em>{f['difficulty']}/5</em></div>
      </div>
      <h3 class="subhead">足りないデータ（公開要望のたたき台）</h3>
      <ul class="missing">{missing}</ul>
    </div>
  </section>

  <section class="block report">
    <h2>気づいたことがあれば</h2>
    <p class="sub">事実の誤り、足りない視点、書きぶりの改善など。このカード用のひな型が開きます。GitHub アカウントが必要です。</p>
    {report_button(it)}
  </section>

  <nav class="prevnext" aria-label="前後のカード">{''.join(nav)}</nav>
  <p class="backlink"><a href="../index.html">課題一覧にもどる</a></p>
</article>
"""
    return page(f"{it['id']} {it['title']} — {SITE_TITLE}", body, 1, it["catch"], nav="index", path=f"issues/{it['slug']}")


def render_template_page(d):
    sample = d["issues"][0]
    fields = [
        ("1", "だれの、どの場面か",
         "困りごとを「いつ・どこで・何に・今はどうしているか」の4点に分け、想像で埋めず、根拠のある範囲だけを書きました。"),
        ("2", "困っている場面",
         "いま → ぶつかる壁 → こうしたい、の3コマにそろえました。カードごとに絵を描き起こすのではなく、共通のアイコンと一文で、同じ骨格の上に置いています。"),
        ("3", "ユーザーストーリー",
         "〈だれとして / 何がしたい / なぜなら〉で書きました。当事者だけでなく、行政側の担当者を主語にした視点も入れています。"),
        ("4", "根拠",
         "オープンデータ、議会、市民の声の3系統に分けました。性質の違うものを同じ重さに見せないためです。オープンデータは中身を読み、議会は会議録の論点、市民の声は自由記述を原文のまま載せています。"),
        ("5", "オープンデータ活用のかたち",
         "「使うデータ → つくるもの → 届く人」の3段で、データが現場に届く形まで書きました。"),
        ("6", "どう測るか",
         "オープンデータで測れる指標を優先し、測れないものはそのことを書きました。"),
        ("7", "実現度と足りないデータ",
         "データ充足度と実装難易度を5段階で置き、足りないデータを列挙しました。公開されているものと、されていないものの差が、ここから見えます。"),
    ]
    rows = "".join(
        f'<tr><td class="tn">{n}</td><td class="tname">{esc(name)}</td><td>{esc(desc)}</td></tr>'
        for n, name, desc in fields
    )
    body = f"""
<section class="hero narrow">
  <p class="kicker">{UDC_LABEL}</p>
  <h1>社会課題を、一定のスキームで描き出す</h1>
  <p class="lede">
    わたしたちは、オープンデータと市議会の議論、市民の声を突き合わせたうえで、
    想定される社会課題を同じ7つのブロックで書き出しました。
    並べることで、<strong>根拠の厚み</strong>（オープンデータ／議会／市民の声が揃っているか）と
    <strong>実現度</strong>（データ充足度・実装難易度）を横並びに見られるようにしています。
  </p>
</section>

<section class="block">
  <h2>7つのブロック</h2>
  <table class="tpl">
    <thead><tr><th><span class="vh">番号</span></th><th>ブロック</th><th>わたしたちが書いたこと</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</section>

<section class="block">
  <h2>3コマ図について</h2>
  <p class="sub">困っている場面は、すべて同じ3幕でそろえています。1コマ目で当事者のいまを出し、2コマ目で壁を一つに絞り、3コマ目でデータが効く形を示しました。絵は都度描き起こさず、共通のシンボルから選んでいます。</p>
  <div class="scene-wrap">{scene_both(sample['scene']['panels'])}</div>
  <p class="sub">上は「{esc(sample['title'])}」のカードです。10枚すべてが、この骨格で書かれています。下は、3コマに使った共通のシンボルです。</p>
  <div class="iconset">
    {''.join(f'<span class="ic"><span>{use_icon(k, 28)}</span><span class="lbl">{esc(ICON_LABEL[k])}</span></span>' for k in ICONS)}
  </div>
</section>
"""
    return page(f"テンプレート — {SITE_TITLE}", body, 0, "社会課題を一定のスキームで描き出した考え方", nav="template", path="template")


def render_sources(d):
    cats = [
        ("c_01", "まちづくり・都市計画・公園緑地", 6, 19),
        ("c_02", "公共下水・配水・出水・河川", 6, 6),
        ("c_03", "道路・交通", 2, 2),
        ("c_04", "環境・リサイクル", 9, 12),
        ("c_05", "防災・防犯・安心安全", 13, 13),
        ("c_07", "教育・生涯学習", 5, 7),
        ("c_08", "芸術・文化", 2, 3),
        ("c_09", "保育・子育て", 3, 5),
        ("c_10", "高齢者・介護", 19, 23),
        ("c_11", "健康増進、医療・検診", 6, 14),
        ("c_13", "観光・商工・企業誘致・シティセールス等", 9, 49),
        ("c_15", "広報・広聴、議会", 1, 2),
        ("c_16", "財政", 68, 68),
        ("c_17", "統計データ", 17, 68),
        ("c_18", "その他の情報", 105, 232),
    ]
    used = {}
    for it in d["issues"]:
        for e in it["evidence"]["opendata"]:
            used.setdefault(e["name"], []).append(it)
    rows = "".join(
        f'<tr><td><code>{c}</code></td><td>{esc(n)}</td><td class="num">{a}</td><td class="num">{b}</td></tr>'
        for c, n, a, b in cats
    )
    ulist = "".join(
        f'<li><span class="ds">{esc(name)}</span>'
        + "".join(f'<a class="pill" href="issues/{esc(i["slug"])}.html" title="{esc(i["title"])}">{esc(i["id"])}</a>' for i in items)
        + "</li>"
        for name, items in sorted(used.items())
    )
    body = f"""
<section class="hero narrow">
  <p class="kicker">{UDC_LABEL}</p>
  <h1>何を読んで、何を読んでいないか</h1>
  <p class="lede">
    このサイトの根拠は3系統です。それぞれ性質が違うので、混ぜずに分けて記載しています。
  </p>
</section>

<section class="block">
  <h2>1. 流山市オープンデータ</h2>
  <p class="sub">
    <a href="https://www.city.nagareyama.chiba.jp/opendata/1042063/1042065.html">流山市オープンデータカタログサイト</a>から取得した259データセット・523ファイル・544.9MB。
    ライセンスは CC BY（op_cc_1）または CC BY-NC-ND（op_cc_6）で、データセットごとに異なります。
    カードに書いた件数・列名は、Excel/CSV の中身を実際に読んで確認したものです。
  </p>
  <table class="tpl">
    <thead><tr><th>コード</th><th>カテゴリ</th><th class="num">データセット</th><th class="num">ファイル</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <p class="sub">配布元のカテゴリ一覧には18分類が掲示されていますが、コミュニティ・消費生活（c_06）／福祉サービス（c_12）／農業（c_14）は登録データが0件です。</p>
</section>

<section class="block">
  <h2>2. 流山市議会 会議録（2018〜2026年）</h2>
  <p class="sub">
    定例会・委員会の会議録テキストを全件取得し、テーマ別に整理したものを参照しています。
    カードの「議会」欄は<strong>会議録から読み取れる論点の要約</strong>であり、市や議会の公式見解ではありません。
    要約の生成には機械処理が含まれます。引用・意思決定に使う場合は必ず原典の会議録を確認してください。
    議案（提出日・議決日・結果）の一覧も併せて参照しています。
  </p>
</section>

<section class="block">
  <h2>3. ながれやままちづくり達成度アンケート 自由記述</h2>
  <p class="sub">
    令和2〜7年度の自由記述 13,561件。カードの引用は原文のまま、年度と地区・最寄駅を添えています。
    抽出は「その課題に言及しているか」で選んでおり、statistically representative な標本ではありません。
    件数（例: 道路への言及747件）は全13,561件に対するキーワード一致数です。
  </p>
</section>

<section class="block">
  <h2>データセットと課題カードの対応</h2>
  <ul class="usedlist">{ulist}</ul>
</section>

<section class="block">
  <h2>お断り</h2>
  <ul class="sub notes">
    <li>本サイトの課題設定・活用アイデア・実現度の評価は有志によるもので、流山市の見解ではありません。</li>
    <li>個人が特定されうるデータは扱っていません。要支援者名簿など非公開が適切なデータについては、公開を求めるのではなく集計単位での代理指標を設計する方針をとっています（N-05）。</li>
    <li>数値は取得時点（2026年8月）のものです。</li>
  </ul>
</section>
"""
    return page(f"データ出典 — {SITE_TITLE}", body, 0, "根拠に使ったデータと、その扱い方", nav="sources", path="sources")


CSS = """
:root{
  /* 流山市ビジュアルアイデンティティガイドラインのカラーパレット（緑・深緑）。
     「流山の議会とオープンデータを、AIで調べる・作る」と同じ値を使う。
     白文字をのせる面は --green-deep にする。--green に白を置くと 3.4:1 にしかならない。 */
  --green:#309d62; --green-deep:#166043; --green-soft:#eef6f1;
  --ink:#1c2420; --ink-soft:#4b5650; --dim:#68726c;
  --paper:#f6f8f7; --panel:#ffffff; --line:#dfe5e1;
  --font-sans:"Noto Sans JP","Hiragino Sans","Hiragino Kaku Gothic ProN","Yu Gothic UI","Meiryo",sans-serif;
  --bg:var(--paper); --ink2:var(--ink-soft); --ink3:var(--dim);
  --line2:#eaefec; --accent:var(--green-deep); --code:var(--green-soft);
  /* 色のついた面にのせる文字、ボタンの地、大見出しの色。暗い配色では値を入れ替える */
  --on-fg:#fff; --btn-bg:var(--green-deep); --btn-bg-hover:#0f4a33; --title:var(--green-deep);

  --shadow:0 1px 2px rgba(28,36,32,.05), 0 8px 24px -16px rgba(28,36,32,.20);
  --maxw:1120px;
  color-scheme:light;
}

/* 端末が暗い配色を求めているときは、同じ組み方のまま地の色を暗くする。 */
@media(prefers-color-scheme:dark){
  :root{
    color-scheme:dark;
    --ink:#e9ede9; --ink-soft:#b6c0b9; --dim:#8d9a93;
    --paper:#121614; --panel:#1a201d; --line:#333c38; --line2:#262e2a;
    --green:#7fc49a; --green-soft:#1e2a23; --code:#1e2a23;
    --accent:var(--green); --on-fg:#10150f; --btn-bg:#2f7d55; --btn-bg-hover:#3a9467;
    --title:#cfe6d8;
    --shadow:0 1px 2px rgba(0,0,0,.40), 0 8px 24px -16px rgba(0,0,0,.65);
  }
}

*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}

/* キーボードのフォーカス表示 */
a:focus-visible,button:focus-visible,[tabindex]:focus-visible{
  outline:2px solid var(--accent); outline-offset:2px}
.site-header a:focus-visible,.site-footer a:focus-visible{outline-color:#fff; outline-offset:2px}
.card:focus-visible{outline-offset:3px}
main:focus{outline:none}
.skip{position:absolute; top:0; left:-9999px; z-index:60; padding:10px 16px;
  background:var(--panel); color:var(--accent); border:1px solid var(--accent);
  border-radius:0 0 8px 0; font-size:13px; text-decoration:none}
.skip:focus{left:0}
@media(prefers-reduced-motion:reduce){
  *{transition-duration:.01ms!important; animation-duration:.01ms!important;
    animation-iteration-count:1!important; scroll-behavior:auto!important}
  .card:hover{transform:none}
}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:var(--font-sans);
  font-size:16px; line-height:1.85; -webkit-font-smoothing:antialiased;
  overflow-wrap:break-word; word-break:normal; line-break:auto;
}
a{color:var(--accent); text-underline-offset:3px}
main{max-width:var(--maxw); margin:0 auto; padding:24px 20px 56px}
h1,h2,h3{line-height:1.4; font-weight:700; word-break:auto-phrase; text-wrap:balance}
h4{line-height:1.45; letter-spacing:.005em}

/* header — 「流山の議会とオープンデータを、AIで調べる・作る」と同じ帯 */
.site-header{position:sticky; top:0; z-index:10; background:var(--green-deep)}
.header-inner{
  max-width:var(--maxw); margin:0 auto; padding:0 24px;
  padding-top:env(safe-area-inset-top);
  min-height:56px; display:flex; align-items:center; justify-content:space-between;
  gap:8px 16px; flex-wrap:wrap;
}
.brand{
  color:#fff; font-weight:700; font-size:15px; letter-spacing:.04em;
  text-decoration:none; min-width:0;
}
.brand:hover{color:#fff}
.nav{display:flex; gap:4px; flex-wrap:wrap}
.nav-link{
  color:rgba(255,255,255,.9); font-size:14px; text-decoration:none;
  padding:8px 10px; border-radius:6px; white-space:nowrap;
}
.nav-link:hover{color:#fff; background:rgba(255,255,255,.14)}
.nav-link.active{color:#fff; background:rgba(255,255,255,.18)}

/* hero */
.hero{padding:56px 0 32px; max-width:900px}
.hero.narrow{max-width:760px}
.kicker{margin:0 0 16px; font-size:13px; letter-spacing:.06em; color:var(--accent); font-weight:700}
.hero h1{margin:0 0 20px; font-size:clamp(26px,4vw,38px); letter-spacing:.02em; color:var(--title)}
.lede{margin:0; color:var(--ink2); font-size:17px; max-width:42em}
.lede.note{margin-top:14px; font-size:15px}
.lede a{color:var(--accent)}

.stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr)); gap:1px; margin-top:36px;
  background:var(--line); border:1px solid var(--line); border-radius:12px; overflow:hidden}
.stat{background:var(--panel); padding:16px 18px}
.stat-v{font-size:19px; font-weight:700; letter-spacing:-.01em}
.stat-l{font-size:13px; color:var(--ink2); margin-top:2px}
.stat-n{font-size:11.5px; color:var(--ink3); line-height:1.6; margin-top:6px}

/* filters */
.filters{display:flex; flex-wrap:wrap; align-items:center; gap:12px 24px; padding:18px 0 22px;
  border-top:1px solid var(--line); border-bottom:1px solid var(--line); margin-top:8px}
.filters[hidden]{display:none}
.filter-row{display:flex; align-items:center; gap:10px; flex-wrap:wrap}
.filter-lbl{font-size:12px; color:var(--ink3); letter-spacing:.08em}
.filter-lbl small{font-size:11px; letter-spacing:0}
.chips{display:flex; flex-wrap:wrap; gap:6px}
.chip{font:inherit; font-size:12.5px; line-height:1.4; min-height:32px; padding:6px 12px;
  border-radius:999px; cursor:pointer; display:inline-flex; align-items:center;
  -webkit-tap-highlight-color:transparent;
  border:1px solid var(--line); background:var(--panel); color:var(--ink2)}
.chip:hover{border-color:var(--ink3)}
.chip.on{background:var(--accent); border-color:var(--accent); color:var(--on-fg)}
.chip-all{font-weight:700; margin-right:4px}
.chip-all.on{background:var(--ink); border-color:var(--ink)}
.filter-count{margin:0 0 0 auto; font-size:12.5px; color:var(--ink3); font-variant-numeric:tabular-nums}
.empty{display:flex; flex-wrap:wrap; align-items:center; gap:12px; margin:28px 0 0; padding:18px;
  font-size:14px; color:var(--ink2); background:var(--panel);
  border:1px dashed var(--line); border-radius:12px}
.empty[hidden]{display:none}

.vh{position:absolute; width:1px; height:1px; margin:-1px; padding:0; overflow:hidden;
  clip:rect(0 0 0 0); clip-path:inset(50%); white-space:nowrap; border:0}

/* grid */
.grid{display:grid; grid-template-columns:repeat(auto-fill,minmax(min(330px,100%),1fr)); gap:14px; padding:28px 0}
.card{display:flex; flex-direction:column; background:var(--panel); border:1px solid var(--line);
  border-radius:14px; text-decoration:none; overflow:hidden; box-shadow:var(--shadow);
  transition:transform .14s ease, border-color .14s ease}
.card:hover{transform:translateY(-2px); border-color:var(--accent)}
.card[hidden]{display:none}
.card-head{display:flex; align-items:center; gap:10px; padding:12px 16px 0}
.card-id{font-size:11.5px; font-weight:700; letter-spacing:.1em; color:var(--ink3)}
.card-theme{font-size:11.5px; padding:2px 9px; border-radius:999px; color:var(--ink2);
  background:transparent; border:1px solid var(--line)}
.card-theme.big{font-size:12.5px; padding:3px 12px; display:inline-block}
.card-body{display:flex; gap:14px; padding:12px 16px 14px; flex:1}
.card-ico{color:var(--green); flex:0 0 auto}
.card h3{margin:0 0 8px; font-size:16.5px; font-weight:700; line-height:1.55}
.card-catch{margin:0; font-size:13px; color:var(--ink2); line-height:1.75}
.card-foot{display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;
  padding:10px 16px; border-top:1px solid var(--line2); background:color-mix(in srgb,var(--accent) 4%, transparent)}
.badges{display:flex; gap:5px}
.badge{font-size:10.5px; color:var(--ink3); border:1px solid var(--line); border-radius:4px; padding:1px 6px}
.meters{display:flex; align-items:center; gap:6px}
.meter-lbl{font-size:10.5px; color:var(--ink3)}
.meter{display:inline-flex; gap:2.5px; align-items:center; margin-right:4px}
.meter .dot{width:6px; height:6px; border-radius:50%; background:var(--line); display:block}
.meter .dot.on{background:var(--accent)}

/* backlog */
.backlog{padding-top:20px; border-top:1px solid var(--line)}
.backlog h2{font-size:18px; margin:24px 0 4px}
.sub{color:var(--ink2); font-size:13.5px; margin:0 0 16px; max-width:76ch}
.sub a{color:var(--accent)}
.backlog-list{list-style:none; padding:0; margin:0; display:grid; grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr)); gap:1px;
  background:var(--line); border:1px solid var(--line); border-radius:12px; overflow:hidden}
.backlog-list li{background:var(--panel); padding:14px 16px; display:flex; flex-direction:column; gap:5px}
.backlog-list strong{font-size:14px}
.backlog-list span{font-size:12.5px; color:var(--ink2); line-height:1.7}

/* issue page */
.crumbs{font-size:12.5px; color:var(--ink3); padding:20px 0 0}
.crumbs a{display:inline-block; padding:4px 2px; color:var(--ink2); text-decoration:underline;
  text-underline-offset:3px}
.crumbs a:hover{color:var(--accent)}
.crumbs span{margin:0 6px}
.issue{max-width:900px; margin:0 auto}
.issue-head{padding:18px 0 30px; border-bottom:1px solid var(--line)}
.issue-head h1{margin:14px 0 14px; font-size:clamp(22px,3.6vw,32px); font-weight:700; letter-spacing:.02em;
  color:var(--title)}
.issue-catch{margin:0; font-size:15.5px; color:var(--ink2); max-width:40em;
  border-left:3px solid var(--accent); padding-left:14px}
.issue-actions{margin:18px 0 0}
.gh-issue{
  display:inline-flex; align-items:center; justify-content:center;
  background:var(--btn-bg); color:#f2f5ee; text-decoration:none;
  font-size:14px; font-weight:700; padding:10px 16px; border-radius:8px;
  line-height:1.4;
}
.gh-issue:hover{background:var(--btn-bg-hover); color:#fff}
.block.report .sub{margin-bottom:14px}
.block{padding:38px 0; border-bottom:1px solid var(--line2)}
.block:last-of-type{border-bottom:none}
.block h2{display:flex; align-items:center; gap:10px; margin:0 0 18px; font-size:18px; font-weight:700}
.block h2 .n{display:inline-flex; align-items:center; justify-content:center; width:24px; height:24px;
  border-radius:6px; background:var(--accent); color:var(--on-fg); font-size:12px; font-weight:700; flex:0 0 auto}
.block h3.subhead{margin:22px 0 8px; font-size:13.5px; font-weight:700; color:var(--ink2)}
.block.two{display:grid; grid-template-columns:1fr 1fr; gap:40px}
@media(max-width:760px){.block.two{grid-template-columns:1fr; gap:8px}}

.persona{display:flex; gap:16px; align-items:flex-start; background:var(--panel);
  border:1px solid var(--line); border-radius:12px; padding:18px 20px}
.persona-ico{color:var(--accent); flex:0 0 auto}
.persona-label{font-weight:700; font-size:14.5px; margin-bottom:4px}
.persona p{margin:0; font-size:14px; color:var(--ink2)}
.pain{display:grid; grid-template-columns:1fr 1fr; gap:1px; margin:14px 0 0;
  background:var(--line); border:1px solid var(--line); border-radius:12px; overflow:hidden}
.pain>div{background:var(--panel); padding:14px 16px; min-width:0}
.pain dt{font-size:11.5px; letter-spacing:.08em; color:var(--ink3); font-weight:700; margin-bottom:4px}
.pain dd{margin:0; font-size:13.5px; color:var(--ink2); line-height:1.8}
@media(max-width:700px){.pain{grid-template-columns:1fr}}

/* scene svg */
.scene-wrap{background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px; overflow-x:auto; -webkit-overflow-scrolling:touch}
.scene{width:100%; height:auto; display:block}
.scene-h{min-width:640px}
.scene-v{display:none; max-width:300px; margin-inline:auto}
/* 横並びには本体640pxと余白が要る。入らない幅では縦積みに切り替え、
   図の中で横スクロールさせない。スマホでは文字が実効10pxまで縮んでいた。 */
@media(max-width:719px){
  .scene-h{display:none}
  .scene-v{display:block}
  .scene-wrap{overflow-x:visible}
}
.scene{--sc:var(--accent)}
.scene .pnl-bg{fill:color-mix(in srgb, var(--sc) 5%, var(--panel)); stroke:var(--line)}
.scene .pnl-wall .pnl-bg{fill:color-mix(in srgb, var(--sc) 10%, var(--panel)); stroke:color-mix(in srgb,var(--sc) 35%,transparent); stroke-dasharray:5 4}
.scene .pnl-tab{fill:var(--sc); opacity:.92}
.scene .pnl-tablabel{fill:var(--on-fg); font-size:12.5px; font-weight:700;
  font-family:"Hiragino Kaku Gothic ProN","Noto Sans JP",system-ui,sans-serif}
.scene .pnl-icon{color:var(--sc)}
.scene .pnl-icon use{stroke:currentColor; fill:none}
.scene .pnl-text{fill:var(--ink2); font-size:13.5px;
  font-family:"Hiragino Kaku Gothic ProN","Noto Sans JP",system-ui,sans-serif}
.scene .arrow path{stroke:var(--ink3); stroke-width:2; fill:none; stroke-linecap:round; stroke-linejoin:round}

/* stories */
.stories{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:10px}
.story{display:grid; grid-template-columns:1fr 1fr 1fr; gap:1px; background:var(--line);
  border:1px solid var(--line); border-radius:12px; overflow:hidden}
@media(max-width:760px){.story{grid-template-columns:1fr}}
.story-part{background:var(--panel); padding:13px 16px; font-size:13.5px; color:var(--ink); line-height:1.75}
.story-k{display:block; font-size:11px; letter-spacing:.09em; color:var(--ink3); font-weight:700; margin-bottom:3px}

/* evidence */
.evidence{display:grid; grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr)); gap:18px}
.ev-col h3{display:flex; align-items:center; gap:8px; margin:0 0 10px; font-size:13.5px; font-weight:700; color:var(--ink2)}
.ev-tag{font-size:10.5px; padding:2px 8px; border-radius:999px; letter-spacing:.04em;
  color:var(--ink2); border:1px solid var(--line)}
.ev-list{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:8px}
.ev-list li{background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:11px 13px}
.ev-name{font-size:13px; font-weight:700; line-height:1.6}
.ev-yr{font-weight:400; font-size:11.5px; color:var(--ink3); margin-left:4px}
.ev-cat{font-size:11px; color:var(--ink3); margin-top:2px}
.ev-fact{font-size:12.5px; color:var(--ink2); margin-top:6px; line-height:1.75}
.voices{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:8px}
.voices li{background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:11px 13px}
.voices blockquote{margin:0; font-size:12.5px; line-height:1.8; color:var(--ink); position:relative; padding-left:12px;
  border-left:2px solid color-mix(in srgb,var(--accent) 45%, transparent)}
.voices cite{display:block; margin-top:6px; font-size:11px; color:var(--ink3); font-style:normal}

/* flow */
.flow{display:flex; align-items:stretch; gap:10px; flex-wrap:wrap}
.flow-step{flex:1 1 220px; background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:13px 15px}
.flow-lbl{font-size:11px; letter-spacing:.09em; color:var(--ink3); font-weight:700; margin-bottom:8px}
.flow-chips{display:flex; flex-wrap:wrap; gap:5px}
.flow-chip{font-size:11.5px; border:1px solid var(--line); border-radius:5px; padding:2px 7px; color:var(--ink2); line-height:1.6}
.flow-form{font-size:14px; font-weight:700}
.flow-who{font-size:12.5px; color:var(--ink2); line-height:1.75}
.flow-arrow{display:flex; align-items:center; color:var(--ink3); font-size:18px}
@media(max-width:760px){.flow-arrow{transform:rotate(90deg); justify-content:center; width:100%}}
.features{margin:18px 0 0; padding-left:20px; font-size:13.5px; color:var(--ink2)}
.features li{margin:6px 0; line-height:1.8}

.kpi,.missing{margin:0; padding-left:20px; font-size:13.5px; color:var(--ink2)}
.kpi li,.missing li{margin:7px 0; line-height:1.8}
.feas{display:flex; flex-direction:column; gap:8px; background:var(--panel); border:1px solid var(--line);
  border-radius:10px; padding:13px 15px}
.feas-row{display:flex; align-items:center; gap:10px; font-size:13px}
.feas-row>span:first-child{width:88px; color:var(--ink2); font-size:12.5px}
.feas-row em{font-style:normal; color:var(--ink3); font-size:12px}
.feas-row .meter .dot{width:9px; height:9px}

.backlink{margin:18px 0 0; text-align:center; font-size:13px}
.backlink a{display:inline-block; padding:8px 16px; color:var(--accent); text-decoration:none;
  border:1px solid var(--line); border-radius:999px; background:var(--panel)}
.backlink a:hover{border-color:var(--accent)}
.prevnext{display:grid; grid-template-columns:1fr 1fr; gap:12px; padding:32px 0 0; border-top:1px solid var(--line)}
.pn{display:block; text-decoration:none; background:var(--panel); border:1px solid var(--line);
  border-radius:12px; padding:13px 16px; font-size:13.5px; line-height:1.6}
.pn:hover{border-color:var(--accent)}
.pn span{display:block; font-size:11px; color:var(--ink3); letter-spacing:.08em; margin-bottom:3px}
.pn.next{text-align:right}
@media(max-width:600px){.prevnext{grid-template-columns:1fr}.pn.next{text-align:left}}

/* tables & misc */
.tpl{width:100%; border-collapse:collapse; font-size:13.5px; background:var(--panel);
  border:1px solid var(--line); border-radius:12px; overflow:hidden; display:table}
.tpl th,.tpl td{text-align:left; padding:11px 14px; border-bottom:1px solid var(--line2); vertical-align:top}
.tpl thead th{font-size:11.5px; letter-spacing:.07em; color:var(--ink3); background:color-mix(in srgb,var(--accent) 5%,transparent)}
.tpl tbody tr:last-child td{border-bottom:none}
.tpl td.num,.tpl th.num{text-align:right; font-variant-numeric:tabular-nums}
.tn{color:var(--accent); font-weight:700; width:28px}
.tname{font-weight:700; white-space:nowrap}
.tkey code{font-size:11.5px}
code{background:var(--code); border-radius:4px; padding:1px 5px; font-size:12.5px;
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.code{background:var(--code); border:1px solid var(--line); border-radius:10px; padding:14px 16px;
  overflow-x:auto; font-size:12px; line-height:1.7; color:var(--ink2);
  font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.iconset{display:flex; flex-wrap:wrap; gap:6px; margin-top:18px}
.ic{display:inline-flex; align-items:center; gap:6px; border:1px solid var(--line); border-radius:8px;
  padding:5px 9px; background:var(--panel); color:var(--accent)}
.ic .lbl{color:var(--ink3); font-size:11.5px; padding:0; white-space:nowrap}
.usedlist{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:1px;
  background:var(--line); border:1px solid var(--line); border-radius:12px; overflow:hidden}
.usedlist li{background:var(--panel); padding:10px 14px; display:flex; align-items:center; gap:8px; flex-wrap:wrap; font-size:13px}
.ds{flex:1 1 auto}
.pill{display:inline-flex; align-items:center; min-height:24px; font-size:11px; text-decoration:none;
  border:1px solid var(--line); border-radius:999px; padding:2px 10px; color:var(--ink2)}
.pill:hover{border-color:var(--accent); color:var(--accent)}
.notes{list-style:disc; padding-left:20px}
.notes li{margin:6px 0}

.site-footer{
  padding:40px 0 calc(40px + env(safe-area-inset-bottom));
  background:var(--green-deep); color:rgba(255,255,255,.85); font-size:14px;
}
.wrap{max-width:var(--maxw); margin:0 auto; padding:0 24px}
.footer-inner{display:grid; grid-template-columns:1fr; gap:24px}
@media(min-width:800px){.footer-inner{grid-template-columns:1fr 1.6fr}}
.site-footer p{margin:0 0 8px}
.footer-title{font-weight:700; color:#fff}
.footer-small{font-size:13px; color:rgba(255,255,255,.72); line-height:1.8}
.site-footer a{color:#fff; text-underline-offset:3px}
.footer-links{list-style:none; margin:8px 0 0; padding:0; display:flex; flex-wrap:wrap; gap:0 18px}
.footer-links a{display:inline-block; padding:5px 0; font-size:13px; min-height:24px}
.site-footer .footer-services-title{margin-top:24px}
.footer-services{margin:4px 0 0; padding-left:1.2em; font-size:13px}
.footer-services li{margin:0 0 6px}
@media print{
  /* 端末がダークでも、紙は白い */
  :root{--paper:#fff; --panel:#fff; --ink:#000; --ink-soft:#333; --dim:#555;
    --line:#bbb; --line2:#ddd; --on-fg:#fff; --code:#f2f2f2; --shadow:none; color-scheme:light}
  .site-header,.skip,.filters,.gh-issue,.prevnext,.backlog,.empty,.backlink{display:none}
  body{background:#fff; color:#000}
  main{padding:0; max-width:none}
  a{color:#000}
  .card,.block,.feas,.panel,.stat{break-inside:avoid; box-shadow:none}
  .block h2{break-after:avoid}
  .issue-head h1{font-size:20pt}
  .crumbs a[href]::after{content:""}
}

@media(max-width:700px){
  .header-inner{padding:6px 14px; padding-top:max(6px, env(safe-area-inset-top))}
  .brand{flex-basis:100%; font-size:14px}
  .nav{width:100%; padding-bottom:6px}
  .wrap{padding:0 14px}
  main{padding:18px 14px 44px}
  .hero{padding:28px 0 20px}
  .hero h1,.issue-head h1{font-size:1.45rem; letter-spacing:.01em}
  .lede,.issue-catch,.sub{max-width:none; font-size:15px}
  .pain{grid-template-columns:1fr}
  .story{grid-template-columns:1fr}
  .block.two{grid-template-columns:1fr; gap:8px}
  .tname{white-space:normal}
  .tpl th,.tpl td{padding:10px}
  .feas-row{flex-wrap:wrap}
  .feas-row>span:first-child{width:auto}
  .scene-wrap{margin-inline:-14px; padding:12px 14px; border-radius:0; border-left:none; border-right:none}
  .card-foot{align-items:flex-start}
  .gh-issue{width:100%; box-sizing:border-box}
  .filter-count{margin-left:0}
  .chip{min-height:40px; padding:9px 14px; font-size:13px}
  .filters{gap:10px 18px}
}
"""

JS = """
(function(){
  var grid = document.getElementById('grid');
  if(!grid) return;

  // 絞り込みは JS でしか動かない。JS が動かない環境では出さない。
  // 押しても何も起きないチップが15個並ぶのを避ける。
  var filters = document.getElementById('filters');
  if(filters) filters.hidden = false;

  var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));
  var count = document.getElementById('count');
  var empty = document.getElementById('empty');
  var emptyReset = document.getElementById('empty-reset');
  var themeBtns = Array.prototype.slice.call(document.querySelectorAll('.chip[data-theme]'));
  var allBtn = document.querySelector('.chip[data-all]');
  var sortBtns = Array.prototype.slice.call(document.querySelectorAll('.chip.sort'));
  var known = themeBtns.map(function(b){ return b.dataset.theme; });

  function idnum(c){
    var el = c.querySelector('.card-id');
    return el ? (parseInt(el.textContent.replace(/[^0-9]/g, ''), 10) || 0) : 0;
  }
  var KEYS = {
    id:   idnum,
    data: function(c){ return -parseInt(c.dataset.data, 10); },
    easy: function(c){ return parseInt(c.dataset.diff, 10); }
  };

  var active = new Set();
  var sort = 'id';
  var laidOut = null;

  function press(btn, on){
    if(!btn) return;
    btn.classList.toggle('on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  // いまの選択をもとに、チップの点灯状態を描き直す。
  // 「すべて」はテーマを選んでいないときに点灯する。押せば解除できることが、そこで分かる。
  function paint(){
    themeBtns.forEach(function(b){ press(b, active.has(b.dataset.theme)); });
    press(allBtn, active.size === 0);
    sortBtns.forEach(function(b){ press(b, b.dataset.sort === sort); });
  }

  function layout(){
    if(laidOut === sort) return;
    laidOut = sort;
    var key = KEYS[sort];
    var frag = document.createDocumentFragment();
    cards.slice().sort(function(a, b){
      var d = key(a) - key(b);
      return d !== 0 ? d : idnum(a) - idnum(b);
    }).forEach(function(c){ frag.appendChild(c); });
    grid.appendChild(frag);
  }

  function apply(){
    var shown = 0;
    cards.forEach(function(c){
      var ok = active.size === 0 || active.has(c.dataset.theme);
      c.hidden = !ok;
      if(ok) shown++;
    });
    if(count) count.textContent = shown;
    if(empty) empty.hidden = shown !== 0;
    layout();
  }

  function sync(){ paint(); apply(); }

  // 絞り込みと並び替えを URL に残す。共有したとき、再読み込みしたとき、
  // 詳細ページから戻ったときに復元できる。replaceState を使うので、
  // 戻るボタンを押してもチップ1つずつは戻らない。
  function toUrl(){
    var parts = [];
    if(active.size) parts.push('theme=' + encodeURIComponent(Array.from(active).join('|')));
    if(sort !== 'id') parts.push('sort=' + sort);
    var hash = parts.length ? '#' + parts.join('&') : '';
    if(hash === location.hash || (!hash && !location.hash)) return;
    try{ history.replaceState(null, '', location.pathname + location.search + hash); }
    catch(e){}
  }

  function fromUrl(){
    active.clear();
    sort = 'id';
    location.hash.replace(/^#/, '').split('&').forEach(function(kv){
      var i = kv.indexOf('=');
      if(i < 1) return;
      var k = kv.slice(0, i);
      var v = decodeURIComponent(kv.slice(i + 1));
      if(k === 'theme'){
        v.split('|').forEach(function(t){
          if(known.indexOf(t) !== -1) active.add(t);
        });
      }else if(k === 'sort' && KEYS[v]){
        sort = v;
      }
    });
  }

  themeBtns.forEach(function(b){
    b.addEventListener('click', function(){
      var t = b.dataset.theme;
      if(active.has(t)) active.delete(t); else active.add(t);
      sync();
      toUrl();
    });
  });

  if(allBtn){
    allBtn.addEventListener('click', function(){
      if(!active.size) return;
      active.clear();
      sync();
      toUrl();
    });
  }

  if(emptyReset){
    emptyReset.addEventListener('click', function(){
      active.clear();
      sync();
      toUrl();
      if(allBtn) allBtn.focus();
    });
  }

  sortBtns.forEach(function(b){
    b.addEventListener('click', function(){
      sort = b.dataset.sort;
      sync();
      toUrl();
    });
  });

  // 絞り込みを消さないよう、#main のようなページ内アンカーでは状態を読み直さない
  function isStateHash(){
    var h = location.hash.replace(/^#/, '');
    return h === '' || h.indexOf('=') !== -1;
  }
  function reread(){ if(isStateHash()){ fromUrl(); sync(); } }
  window.addEventListener('hashchange', reread);
  window.addEventListener('popstate', reread);

  fromUrl();
  sync();
})();
"""


def main():
    with open(DATA, encoding="utf-8") as fh:
        d = json.load(fh)

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "assets"))
    os.makedirs(os.path.join(OUT, "issues"))

    with open(os.path.join(OUT, ".nojekyll"), "w", encoding="utf-8") as fh:
        fh.write("")
    with open(os.path.join(OUT, "assets", "site.css"), "w", encoding="utf-8") as fh:
        fh.write(CSS)
    with open(os.path.join(OUT, "assets", "site.js"), "w", encoding="utf-8") as fh:
        fh.write(JS)

    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_index(d))
    with open(os.path.join(OUT, "template.html"), "w", encoding="utf-8") as fh:
        fh.write(render_template_page(d))
    with open(os.path.join(OUT, "sources.html"), "w", encoding="utf-8") as fh:
        fh.write(render_sources(d))

    issues = d["issues"]
    for i, it in enumerate(issues):
        prev_it = issues[i - 1] if i > 0 else None
        next_it = issues[i + 1] if i < len(issues) - 1 else None
        with open(os.path.join(OUT, "issues", it["slug"] + ".html"), "w", encoding="utf-8") as fh:
            fh.write(render_issue(it, prev_it, next_it))

    # 課題データそのものも配信する（他の人が再利用できるように）
    shutil.copy(DATA, os.path.join(OUT, "issues.json"))
    shutil.copy(os.path.join(ROOT, "schema", "issue.schema.json"), os.path.join(OUT, "issue.schema.json"))

    # 共有カードの画像と、検索エンジン向けの sitemap.xml・robots.txt
    shutil.copy(os.path.join(ROOT, "static", "og-issues.png"), os.path.join(OUT, OG_IMAGE))
    paths = ["", "template", "sources"] + [f"issues/{it['slug']}" for it in issues]
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        fh.write("".join(f"  <url><loc>{page_url(p)}</loc></url>\n" for p in paths))
        fh.write("</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_ORIGIN}/sitemap.xml\n")

    templates = write_issue_templates(issues)
    print(
        "built %d issue pages + 3 pages -> docs/; %d GitHub issue templates -> .github/ISSUE_TEMPLATE/"
        % (len(issues), len(templates))
    )


if __name__ == "__main__":
    main()
