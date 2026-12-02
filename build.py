"""把 src/pages 的內容套上共用的 header / footer，輸出到根目錄，並產生站內搜尋用的 search-index.json。
用法：python3 build.py"""
import html, json, re, pathlib
root = pathlib.Path(__file__).parent
P = root / "src" / "partials"
header, footer, contact = [(P / f).read_text(encoding="utf-8") for f in ("header.html", "footer.html", "contact.html")]
HEAD = """<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="assets/svs-logo.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500&family=IBM+Plex+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&display=swap">
<link rel="stylesheet" href="css/style.css">
</head>
<body class="{body}">
"""


def text_of(fragment):
    """去掉標籤與註解，留下純文字。"""
    fragment = re.sub(r"<!--.*?-->", " ", fragment, flags=re.S)
    fragment = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


index = []
for page in sorted((root / "src" / "pages").glob("*.html")):
    raw = page.read_text(encoding="utf-8")
    meta_line, body = raw.split("\n", 1)
    meta = json.loads(re.search(r"<!--(.*)-->", meta_line).group(1))
    nav = meta.get("nav", "")
    h = header.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"') if nav else header
    body = body.replace("{{contact}}", contact.replace("{{need}}", meta.get("need", "")))
    out = HEAD.format(title=meta["title"], desc=meta.get("desc", ""), body=meta.get("body", "")) + h + body + footer
    (root / page.name).write_text(out, encoding="utf-8")
    print("built", page.name)

    # 搜尋索引：每個有 id 的 section 一筆，標題取該段的 h1/h2
    page_title = meta["title"].split("｜")[0]
    for m in re.finditer(r'<section[^>]*?(?:id="([^"]+)")?[^>]*>(.*?)</section>', body, flags=re.S):
        sid, sec = m.group(1), m.group(2)
        if sid in ("contact",):
            continue
        hm = re.search(r"<h[12][^>]*>(.*?)</h[12]>", sec, flags=re.S)
        title = text_of(hm.group(1)) if hm else page_title
        txt = text_of(sec)
        if len(txt) < 20:
            continue
        index.append({"page": page_title, "title": title, "url": page.name + (f"#{sid}" if sid else ""), "text": txt[:1500]})

# 知識與培訓頁的文章卡片也各自成為一筆
ins = (root / "src" / "pages" / "insights.html").read_text(encoding="utf-8")
for m in re.finditer(r'<a class="post[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', ins, flags=re.S):
    hm = re.search(r"<h3>(.*?)</h3>", m.group(2), flags=re.S)
    if hm:
        index.append({"page": "知識專欄", "title": text_of(hm.group(1)), "url": m.group(1), "text": text_of(m.group(2))})

(root / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
print("search-index.json:", len(index), "筆")
