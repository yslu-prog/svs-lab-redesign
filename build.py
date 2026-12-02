"""把 src/pages 的內容套上共用的 header / footer，輸出到根目錄。用法：python3 build.py"""
import json, re, pathlib
root = pathlib.Path(__file__).parent
P = root / "src" / "partials"
header, footer, contact = [(P / f).read_text(encoding="utf-8") for f in ("header.html", "footer.html", "contact.html")]
NEEDS = ["支付", "EU CRA / EN 18031", "醫療器材（FDA / MDR）", "安規", "資安檢測 / 滲透測試", "培訓課程", "其他"]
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
for page in sorted((root / "src" / "pages").glob("*.html")):
    raw = page.read_text(encoding="utf-8")
    meta_line, body = raw.split("\n", 1)
    meta = json.loads(re.search(r"<!--(.*)-->", meta_line).group(1))
    h = header.replace(f'data-nav="{meta.get("nav","")}"', f'data-nav="{meta.get("nav","")}" aria-current="page"')
    if "{{contact}}" in body:
        sel = meta.get("need", "")
        opts = "".join(f'<option{" selected" if n == sel else ""}>{n}</option>' for n in NEEDS)
        body = body.replace("{{contact}}", contact.replace("{{need_options}}", opts).replace("{{contact_title}}", meta.get("contact_title", "告訴我們你的產品，我們整理出該測哪些項目")))
    out = HEAD.format(title=meta["title"], desc=meta.get("desc", ""), body=meta.get("body", "")) + h + body + footer
    (root / page.name).write_text(out, encoding="utf-8")
    print("built", page.name)
