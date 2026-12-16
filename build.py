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
{seo}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500&family=IBM+Plex+Sans:wght@400;600;700&family=Noto+Sans+TC:wght@400;600;700&display=swap">
<link rel="stylesheet" href="css/style.css?v={{VER}}">
</head>
<body class="{body}">
"""


def text_of(fragment):
    """去掉標籤與註解，留下純文字。"""
    fragment = re.sub(r"<!--.*?-->", " ", fragment, flags=re.S)
    fragment = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


import hashlib
VER = hashlib.md5((root / "css" / "style.css").read_bytes() + (root / "js" / "main.js").read_bytes()).hexdigest()[:8]

def newtab(s):
    """站外連結與 PDF 另開新視窗（純文字連結自動加 ↗）；站內連結在同一視窗。"""
    s = s.replace("css/style.css?v={VER}", f"css/style.css?v={VER}").replace('src="js/main.js"', f'src="js/main.js?v={VER}"')
    def f(m):
        tag, inner = m.group(1), m.group(2)
        href = re.search(r'href="([^"]*)"', tag)
        if not href or "target=" in tag: return m.group(0)
        u = href.group(1)
        ext = u.startswith(("http://", "https://")) and "yslu-prog.github.io/svs-lab-redesign" not in u
        if not (ext or u.lower().split("?")[0].endswith(".pdf")): return m.group(0)
        tag = tag[:-1] + ' target="_blank" rel="noopener">'
        if "<" not in inner and "↗" not in inner and inner.strip():
            inner = inner.rstrip() + " ↗"
        return tag + inner + "</a>"
    return re.sub(r"(<a\b[^>]*>)(.*?)</a>", f, s, flags=re.S)


# SEO：canonical 指向正式站網址（沿用舊網址）；og 圖片用試作站的絕對網址
SITE = "https://securevectorlab.com/zh-hant"
ASSET = "https://yslu-prog.github.io/svs-lab-redesign/"
CANON = {"index.html": "", "eu-cra.html": "/eu-cra", "en-18031.html": "/en-18031", "cra-readiness.html": "/cra-readiness", "payment-terminal-eu.html": "/payment-terminal-eu",
         "medical-device.html": "/medical-device-testing", "payment.html": "/payment-fintech", "cybersecurity-lab.html": "/services",
         "product-safety.html": "/product-safety", "insights.html": "/news-listing", "about.html": "/about-us", "privacy.html": "/privacy"}
OGIMG = {"eu-cra.html": "hero-cra.jpg", "en-18031.html": "hero-cra.jpg", "cra-readiness.html": "hero-cra.jpg", "payment-terminal-eu.html": "hero-payment.jpg", "medical-device.html": "hero-medical.jpg",
         "payment.html": "hero-payment.jpg", "product-safety.html": "hero-safety.jpg", "cybersecurity-lab.html": "hero-lab-bench.jpg",
         "medical-device_v3.html": "hero-medical.jpg", "medical-iec-81001-5-1_v3.html": "hero-iec81001.jpg", "medical-iso-13485_v3.html": "hero-iso13485.jpg"}
ORG = {"@type": "Organization", "@id": SITE + "#org", "name": "安合規律檢驗有限公司", "alternateName": ["Secure Vectors Surveillance Inc.", "SVS Lab"],
       "url": SITE, "logo": ASSET + "assets/svs-logo.svg", "email": "service@securevectors.com",
       "parentOrganization": {"@type": "Organization", "name": "安律國際（Secure Vectors）", "url": "https://www.securevectors.com/zh-hant"},
       "description": "台灣 ISO/IEC 17025 認可資安實驗室，Applus+ Laboratories 聯盟夥伴暨認可實驗室。"}

EU = ("EU CRA", "eu-cra.html"); MED = ("醫療器材", "medical-device.html")
CRUMBS = {"cybersecurity-lab.html": [("資安實驗室", "cybersecurity-lab.html")], "eu-cra.html": [EU],
          "en-18031.html": [EU, ("RED（EN 18031）", "en-18031.html")], "cra-readiness.html": [EU, ("CRA 差距分析", "cra-readiness.html")],
          "payment-terminal-eu.html": [EU, ("刷卡機：RED 與 CRA", "payment-terminal-eu.html")], "medical-device.html": [MED],
          "medical-iec-81001-5-1.html": [MED, ("IEC 81001-5-1", "medical-iec-81001-5-1.html")], "medical-iso-13485.html": [MED, ("ISO 13485", "medical-iso-13485.html")],
          "payment.html": [("支付", "payment.html")], "product-safety.html": [("安規", "product-safety.html")], "insights.html": [("新聞與培訓", "insights.html")],
          "about.html": [("關於我們", "about.html")], "privacy.html": [("隱私權宣告", "privacy.html")]}

def seo_block(name, meta, body):
    base = name.replace("_v4", "")
    url = SITE + CANON.get(base, "/" + base.replace(".html", ""))
    img = ASSET + "assets/img/" + OGIMG.get(base, "hero-server.jpg")
    t, d = html.escape(meta["title"]), html.escape(meta.get("desc", ""))
    out = [f'<link rel="canonical" href="{url}">',
           '<meta property="og:type" content="website">', '<meta property="og:site_name" content="SVS Lab 安合規律">', '<meta property="og:locale" content="zh_TW">',
           f'<meta property="og:url" content="{url}">', f'<meta property="og:title" content="{t}">', f'<meta property="og:description" content="{d}">', f'<meta property="og:image" content="{img}">',
           '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{t}">', f'<meta name="twitter:description" content="{d}">', f'<meta name="twitter:image" content="{img}">']
    graph = [ORG] if name == "index.html" else [{"@type": "WebPage", "@id": url, "url": url, "name": meta["title"], "publisher": {"@id": SITE + "#org"}}]
    trail = CRUMBS.get(name.replace("_v4", "").replace("_v3", ""))
    if trail:  # 麵包屑結構化資料（BreadcrumbList）：首頁 > 上層 > 本頁
        items = [("首頁", "index.html")] + trail
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + CANON.get(p, "/" + p.replace(".html", "")) if p != "index.html" else SITE + "/"}
            for i, (n, p) in enumerate(items)]})
    faq = re.search(r'id="faq".*?(?=id="terms"|</section>)', body, flags=re.S)
    if faq:
        qa = re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", faq.group(0), flags=re.S)
        if qa:
            graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": text_of(q), "acceptedAnswer": {"@type": "Answer", "text": text_of(a)}} for q, a in qa]})
    out.append('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    return "\n".join(out)

# 醫療器材 v3 試作頁專用的下拉選單（只套用在檔名含 _v3 的頁面，不影響其他頁）
MED_V3 = ('<div class="c-med"><a href="medical-device_v3.html" data-nav="med">醫療器材</a>\n'
          '    <div class="drop"><a href="medical-device_v3.html#regs">FDA §524B</a><a href="medical-device_v3.html#regs">EU MDR（NB 3121／NB 2764）</a>'
          '<a href="medical-iso-13485_v3.html">ISO 13485 品質系統與資安</a><a href="medical-iec-81001-5-1_v3.html">IEC 81001-5-1 醫療軟體資安</a>'
          '<a href="medical-device_v3.html#surfaces">技術檢測服務</a><a href="medical-device_v3.html#stages">服務流程</a></div></div>')

index = []
sitemap = {}
for page in sorted((root / "src" / "pages").glob("*.html")):
    raw = page.read_text(encoding="utf-8")
    meta_line, body = raw.split("\n", 1)
    meta = json.loads(re.search(r"<!--(.*)-->", meta_line).group(1))
    nav = meta.get("nav", "")
    hdr = re.sub(r'<div class="c-med">.*?</div></div>', lambda m: MED_V3, header, count=1, flags=re.S) if "_v3" in page.name else header
    if "_v4" in page.name:  # v4 試作頁：選單同步 v4 的段落調整（正式替換時再改回 partials）
        hdr = hdr.replace('<a href="cybersecurity-lab.html#stages3">服務三大階段</a>', '')
        hdr = hdr.replace('<a href="about.html#alliance">三方分工</a><a href="about.html#why">業界優勢</a><a href="about.html#creds">認證與資格</a>',
                          '<a href="about.html#why">業界優勢</a><a href="about.html#creds">認證與資格</a><a href="about.html#alliance">服務體系</a>')
    h = hdr.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"') if nav else hdr
    if "{{contact}}" not in body:  # 沒有聯絡表單的頁面（如隱私權），頁首的預約按鈕連回首頁表單
        h = h.replace('href="#contact"', 'href="index.html#contact"')
    ct = contact
    body = body.replace("{{contact}}", ct.replace("{{need}}", meta.get("need", "")))
    out = HEAD.format(title=meta["title"], desc=meta.get("desc", ""), body=meta.get("body", ""), seo=seo_block(page.name, meta, body)) + h + body + footer
    (root / page.name).write_text(newtab(out), encoding="utf-8")
    print("built", page.name)

    if "_v3" in page.name:  # v3 試作頁不進站內搜尋與架構圖，避免影響現行頁面
        continue

    # 搜尋索引：每個有 id 的 section 一筆，標題取該段的 h1/h2
    page_title = meta["title"].split("｜")[0]
    secs = []
    for m in re.finditer(r'<section([^>]*)>(.*?)</section>', body, flags=re.S):
        im = re.search(r'\bid="([^"]+)"', m.group(1))
        sid, sec = (im.group(1) if im else None), m.group(2)
        km = re.search(r'<p class="kicker">(.*?)</p>', sec, flags=re.S)
        hm0 = re.search(r"<h[123][^>]*>(.*?)</h[123]>", sec, flags=re.S)
        if sid:
            label = text_of(km.group(1)) if km else (text_of(hm0.group(1)) if hm0 else sid)
            secs.append((sid, label))
        if sid in ("contact",):
            continue
        hm = re.search(r"<h[12][^>]*>(.*?)</h[12]>", sec, flags=re.S)
        title = text_of(hm.group(1)) if hm else page_title
        txt = text_of(sec)
        if len(txt) < 20:
            continue
        if "_v4" not in page.name: index.append({"page": page_title, "title": title, "url": page.name + (f"#{sid}" if sid else ""), "text": txt[:1500]})

    sitemap[page.name] = {"title": page_title, "cls": meta.get("body", ""), "secs": secs or [("top", "（單頁內容）")]}

# 網站架構圖：試作用頁面，只從頁首黃色橫條進入；不進搜尋索引
ORDER = ["cybersecurity-lab.html", "eu-cra.html", "en-18031.html", "cra-readiness.html", "payment-terminal-eu.html", "medical-device.html", "payment.html", "product-safety.html", "insights.html", "about.html", "privacy.html"]
NAMES = {"index.html": "首頁", "cybersecurity-lab.html": "資安實驗室", "payment.html": "支付", "eu-cra.html": "EU CRA", "en-18031.html": "EU CRA 子頁：RED（EN 18031）", "cra-readiness.html": "EU CRA 子頁：CRA Readiness 自我評鑑", "payment-terminal-eu.html": "EU CRA 子頁：刷卡機（RED、EN 18031-3、CRA）", "medical-device.html": "醫療器材", "product-safety.html": "安規", "insights.html": "新聞與培訓", "about.html": "關於我們", "privacy.html": "隱私權宣告"}
esc = html.escape
li = lambda f, sid, t: f'<li><a href="{f}#{sid}">{esc(t)}</a></li>'
home = sitemap["index.html"]
home_items = "".join(li("index.html", sid, ("輪播：EU CRA → 醫療器材 → 支付 → 安規" if sid == "hero" else t)) for sid, t in home["secs"])
nav = "".join(f'<a class="{sitemap[f]["cls"]}" href="{f}"><i></i>{NAMES[f]}</a>' for f in ORDER[:-1] if "_v2" not in f and f not in ("en-18031.html", "cra-readiness.html", "payment-terminal-eu.html"))
cards = "".join(f'<div class="sm-page {sitemap[f]["cls"]}"><h3><a href="{f}">{NAMES[f]}</a></h3><ol>' + "".join(li(f, sid, t) for sid, t in sitemap[f]["secs"]) + "</ol></div>" for f in ORDER)
sm_body = f"""<section class="band">
 <div class="wrap">
  <p class="kicker">試作用・上線前刪除</p>
  <h1>網站架構圖</h1>
  <p class="sm-note">由 build.py 依各頁內容自動產生；點任何一項可直接跳到該頁該段。</p>
  <p class="kicker" style="margin-top:22px">Header 選單</p>
  <div class="sm-nav">{nav}<a href="index.html#contact">索取報價</a></div>
  <div class="sm-home"><h3><a href="index.html">首頁</a></h3><ol>{home_items}</ol></div>
  <div class="sm-pages">{cards}</div>
  <div class="sm-foot"><b>Footer（每頁都有）</b>　服務：資安實驗室｜支付（PCI／EMVCo）｜EU CRA（具數位元素的產品）｜醫療器材（MDR／FDA）｜安規　·　新聞與培訓：媒體報導｜知識專欄｜培訓與研討會｜下載專區　·　公司：關於我們｜認證與資格｜成功案例　·　底部：版權、<a href="privacy.html">隱私權政策</a></div>
 </div>
</section>
"""
(root / "sitemap.html").write_text(newtab(HEAD.format(title="網站架構圖｜SVS Lab 試作", desc="", body="", seo="") + header + sm_body + footer), encoding="utf-8")
print("built sitemap.html")

# 知識與培訓頁的文章卡片也各自成為一筆
ins = (root / "src" / "pages" / "insights.html").read_text(encoding="utf-8")
for m in re.finditer(r'<a class="post[^"]*"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', ins, flags=re.S):
    hm = re.search(r"<h3>(.*?)</h3>", m.group(2), flags=re.S)
    if hm:
        index.append({"page": "知識專欄", "title": text_of(hm.group(1)), "url": m.group(1), "text": text_of(m.group(2))})

(root / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
print("search-index.json:", len(index), "筆")
