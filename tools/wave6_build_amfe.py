#!/usr/bin/env python3
"""Wave6 builder for AMFE site: buyers.html + products.html (RU/EN) + nav links."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "site"
RU = ROOT / "index.html"
EN = ROOT / "en" / "index.html"


def parts(path: Path):
    t = path.read_text(encoding="utf-8")
    head = t[: t.index("<body")]
    h0 = t.index("<header")
    h1 = t.index("</header>") + len("</header>")
    header = t[h0:h1]
    foot = t[t.index("<footer"):]
    return head, header, foot


def inject(header: str, lang: str) -> str:
    """Add buyers/products links after competitors.html in nav."""
    if lang == "ru":
        anchor = '<a href="competitors.html">\u041a\u043e\u043d\u043a\u0443\u0440\u0435\u043d\u0442\u044b</a>'
        add = (anchor
               + '\n      <a href="buyers.html">\u0414\u043b\u044f \u043a\u043e\u0433\u043e</a>'
               + '\n      <a href="products.html">\u041f\u0440\u043e\u0434\u0443\u043a\u0442\u044b</a>')
    else:
        anchor = '<a href="competitors.html">Competitors</a>'
        add = (anchor
               + '\n      <a href="buyers.html">For whom</a>'
               + '\n      <a href="products.html">Products</a>')
    if anchor in header and 'buyers.html' not in header:
        header = header.replace(anchor, add, 1)
    return header


def build(lang: str, page: str, content: str):
    head, header, foot = parts(RU if lang == "ru" else EN)
    header = inject(header, lang)
    skip = ('\u041a \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u043c\u043e\u043c\u0443'
            if lang == "ru" else "Skip to content")
    body = (f'<body>\n<a class="skip-link" href="#main">{skip}</a>\n\n'
            + header + '\n\n<main class="wrap" id="main">\n' + content
            + '\n</main>\n\n' + foot)
    out = ROOT / page if lang == "ru" else ROOT / "en" / page
    out.write_text(head + body, encoding="utf-8")
    return out


def card(title, body, cls=""):
    c = f'card {cls}'.strip()
    return f'<section class="{c}"><h2>{title}</h2>\n{body}\n</section>\n'


def patch_nav(path: Path, lang: str):
    t = path.read_text(encoding="utf-8")
    if "buyers.html" in t:
        return
    if lang == "ru":
        a = '<a href="competitors.html">\u041a\u043e\u043d\u043a\u0443\u0440\u0435\u043d\u0442\u044b</a>'
        add = (a
               + '\n      <a href="buyers.html">\u0414\u043b\u044f \u043a\u043e\u0433\u043e</a>'
               + '\n      <a href="products.html">\u041f\u0440\u043e\u0434\u0443\u043a\u0442\u044b</a>')
    else:
        a = '<a href="competitors.html">Competitors</a>'
        add = (a
               + '\n      <a href="buyers.html">For whom</a>'
               + '\n      <a href="products.html">Products</a>')
    if a in t:
        path.write_text(t.replace(a, add, 1), encoding="utf-8")


# ---------------------------------------------------------------------------
# BUYERS RU
# ---------------------------------------------------------------------------
BUYERS_RU = """
<div class="page-hero">
  <p class="kicker">AMFE \u00b7 \u041c\u0430\u0440\u043a\u0435\u0442\u0438\u043d\u0433</p>
  <h1>\u0414\u043b\u044f \u043a\u043e\u0433\u043e</h1>
  <p class="lead">
    5 \u0430\u0443\u0434\u0438\u0442\u043e\u0440\u0438\u0439, \u043a\u043e\u0442\u043e\u0440\u044b\u043c \u043d\u0443\u0436\u043d\u0430 \u043c\u0430\u043a\u0440\u043e-\u0430\u043d\u0430\u043b\u0438\u0442\u0438\u043a\u0430 \u0446\u0435\u043f\u043e\u0447\u0435\u043a \u043f\u043e\u0441\u0442\u0430\u0432\u043e\u043a \u0438 \u0441\u0442\u0440\u0430\u043d\u043e\u0432\u044b\u0445 \u0440\u0438\u0441\u043a\u043e\u0432.
    \u0426\u0435\u043d\u044b &mdash; <strong>\u0433\u0438\u043f\u043e\u0442\u0435\u0437\u044b \u043f\u043e\u0437\u0438\u0446\u0438\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f</strong>, B2B, \u0434\u043e \u043d\u0430\u043b\u043e\u0433\u043e\u0432; \u043a\u043b\u0438\u0435\u043d\u0442\u043e\u0432: 0, \u043f\u043b\u0430\u0442\u0435\u0436\u0435\u0439: 0.
  </p>
  <div class="badges">
    <span class="badge badge-warn">RESEARCH_ONLY \u00b7 admission=false</span>
    <span class="badge badge-warn">\u041a\u043b\u0438\u0435\u043d\u0442\u043e\u0432: 0 \u00b7 \u041f\u043b\u0430\u0442\u0435\u0436\u0435\u0439: 0</span>
  </div>
</div>

<!-- \u0411\u0410\u041d\u041a -->
<section class="card lime" id="bank">
  <h2>1. \u0411\u0430\u043d\u043a</h2>
  <p class="lead">\u041c\u0430\u043a\u0440\u043e-\u0441\u0442\u0440\u0435\u0441\u0441 \u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044f &middot; \u041f\u0440\u043e\u0433\u043d\u043e\u0437 CPI \u0434\u043b\u044f \u0441\u0442\u0430\u0432\u043e\u043a &middot; \u0421\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0440\u0438\u0441\u043a</p>
  <div class="track">
    <div>
      <strong>\u0427\u0442\u043e \u043f\u043e\u043a\u0443\u043f\u0430\u044e\u0442</strong>
      <ul>
        <li>\u0421\u0442\u0440\u0435\u0441\u0441-\u0442\u0435\u0441\u0442 4&ndash;6 \u043d\u0435\u0434\u0435\u043b\u044c: \u043c\u0430\u0442\u0440\u0438\u0446\u0430 FIGARO/WIOD, 3&ndash;5 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0435\u0432 \u0448\u043e\u043a\u0430</li>
        <li>\u0418\u043d\u0442\u0435\u0440\u0432\u0430\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0433\u043d\u043e\u0437 CPI T1: 19 \u043a\u0432\u0430\u043d\u0442\u0438\u043b\u0435\u0439, \u0441\u0442\u0430\u0442\u0443\u0441 CANDIDATE</li>
        <li>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0442\u043e\u0440\u0433\u043e\u0432\u043e\u0439 \u043f\u043e\u043b\u0438\u0442\u0438\u043a\u0438 \u0438 \u0441\u0430\u043d\u043a\u0446\u0438\u0439: \u044d\u0444\u0444\u0435\u043a\u0442\u044b \u043f\u043e 50 \u0441\u0442\u0440\u0430\u043d\u0430\u043c</li>
        <li>API-\u0434\u043e\u0441\u0442\u0443\u043f: \u0441\u0446\u0435\u043d\u0430\u0440\u043d\u044b\u0435 \u043c\u0435\u0442\u0440\u0438\u043a\u0438, scorecard 313 \u0442\u043e\u0447\u0435\u043a</li>
      </ul>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u043d\u043e\u0441\u0442\u044c</strong>
      <p>\u0417\u0430\u0449\u0438\u0449\u0430\u0435\u043c\u043e\u0435 \u043e\u0431\u043e\u0441\u043d\u043e\u0432\u0430\u043d\u0438\u0435 \u0440\u0435\u0448\u0435\u043d\u0438\u044f: \u0447\u0438\u0441\u043b\u043e + \u0438\u043d\u0442\u0435\u0440\u0432\u0430\u043b + \u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a + \u0441\u0446\u0435\u043d\u0430\u0440\u043d\u044b\u0439 \u0434\u0438\u0430\u043f\u0430\u0437\u043e\u043d + \u0441\u043f\u0438\u0441\u043e\u043a \u0434\u043e\u043f\u0443\u0449\u0435\u043d\u0438\u0439. \u041c\u0435\u0436\u0441\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0441\u043b\u043e\u0439 \u0446\u0435\u043f\u043e\u0447\u0435\u043a \u043f\u043e\u0441\u0442\u0430\u0432\u043e\u043a.</p>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410)</strong>
      <ul>
        <li>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430: 7&ndash;15 \u0442\u044b\u0441. $</li>
        <li>\u0421\u0442\u0440\u0435\u0441\u0441-\u0442\u0435\u0441\u0442: 20&ndash;50 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>API: 40&ndash;150 \u0442\u044b\u0441. $/\u0433\u043e\u0434</li>
        <li>Research ($5&ndash;30\u043a): \u043f\u0440\u043e\u0433\u043d\u043e\u0437 CPI, 5&ndash;10 \u0442\u044b\u0441. $ \u043f\u0438\u043b\u043e\u0442</li>
      </ul>
    </div>
    <div>
      <strong>\u041f\u0435\u0440\u0432\u044b\u0439 \u0448\u0430\u0433</strong>
      <p>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430 2 \u0441\u0442\u0440\u0430\u043d, 4 \u043d\u0435\u0434\u0435\u043b\u0438, 7&ndash;15 \u0442\u044b\u0441. $. \u0418\u043b\u0438: \u043f\u0438\u043b\u043e\u0442 CPI CANDIDATE, 5&ndash;10 \u0442\u044b\u0441. $, \u0434\u043e \u0438\u0441\u0445\u043e\u0434\u0430.</p>
    </div>
  </div>
</section>

<!-- \u0424\u041e\u041d\u0414 -->
<section class="card" id="fund">
  <h2>2. \u0418\u043d\u0432\u0435\u0441\u0442\u0438\u0446\u0438\u043e\u043d\u043d\u044b\u0439 \u0444\u043e\u043d\u0434</h2>
  <p class="lead">\u041c\u0430\u043a\u0440\u043e-\u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0434\u043b\u044f \u0430\u043b\u043b\u043e\u043a\u0430\u0446\u0438\u0438 &middot; \u0421\u044b\u0440\u044c\u0435\u0432\u044b\u0435 \u0448\u043e\u043a\u0438 &middot; \u041c\u0430\u043a\u0440\u043e-\u0444\u043b\u0435\u0448</p>
  <div class="track">
    <div>
      <strong>\u0427\u0442\u043e \u043f\u043e\u043a\u0443\u043f\u0430\u044e\u0442</strong>
      <ul>
        <li>\u0421\u0446\u0435\u043d\u0430\u0440\u043d\u044b\u0439 \u043f\u0430\u043a\u0435\u0442: 3&ndash;5 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0435\u0432 energy/import/FX, \u0442\u0430\u0431\u043b\u0438\u0446\u0430 \u00ab\u043a\u0442\u043e \u0432\u044b\u0438\u0433\u0440\u044b\u0432\u0430\u0435\u0442 / \u043f\u0440\u043e\u0438\u0433\u0440\u044b\u0432\u0430\u0435\u0442\u00bb</li>
        <li>IO-\u043a\u0430\u0440\u0442\u0430 \u0441\u044b\u0440\u044c\u0435\u0432\u044b\u0445 \u0448\u043e\u043a\u043e\u0432: \u0442\u043e\u043f-5 \u0441\u0442\u0440\u0430\u043d \u0438 \u043e\u0442\u0440\u0430\u0441\u043b\u0435\u0439</li>
        <li>\u041c\u0430\u043a\u0440\u043e-\u0444\u043b\u0435\u0448 1&ndash;3 \u0441\u0442\u0440.: \u0441\u043e\u0431\u044b\u0442\u0438\u0435, \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0439 IO, \u0434\u0438\u0430\u043f\u0430\u0437\u043e\u043d, 3 \u0442\u0440\u0438\u0433\u0433\u0435\u0440\u0430</li>
        <li>DD-\u043c\u043e\u0434\u0443\u043b\u044c \u0434\u043b\u044f \u0441\u0434\u0435\u043b\u043a\u0438: \u0441\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0440\u0438\u0441\u043a + \u044d\u043d\u0435\u0440\u0433\u0435\u0442\u0438\u043a\u0430</li>
      </ul>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u043d\u043e\u0441\u0442\u044c</strong>
      <p>\u0421\u043a\u043e\u0440\u043e\u0441\u0442\u044c \u043e\u0431\u043e\u0441\u043d\u043e\u0432\u0430\u043d\u0438\u044f \u0430\u043b\u043b\u043e\u043a\u0430\u0446\u0438\u0438 \u043f\u0435\u0440\u0435\u0434 \u0438\u043d\u0432\u0435\u0441\u0442\u0438\u0446\u0438\u043e\u043d\u043d\u044b\u043c \u043a\u043e\u043c\u0438\u0442\u0435\u0442\u043e\u043c. \u0412\u0442\u043e\u0440\u0438\u0447\u043d\u044b\u0435 \u044d\u0444\u0444\u0435\u043a\u0442\u044b \u0448\u043e\u043a\u0430 \u0447\u0435\u0440\u0435\u0437 IO \u00e2\u0080\u0094 \u043d\u0435 \u0442\u043e\u043b\u044c\u043a\u043e \u043f\u0440\u044f\u043c\u044b\u0435.</p>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410, \u043f\u0438\u043b\u043e\u0442 $5&ndash;15\u043a)</strong>
      <ul>
        <li>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0430\u043b\u043b\u043e\u043a\u0430\u0446\u0438\u0438: 25&ndash;75 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>\u0421\u044b\u0440\u044c\u0435\u0432\u043e\u0439 \u0448\u043e\u043a: 15&ndash;40 \u0442\u044b\u0441. $/\u0440\u0430\u0441\u0447\u0451\u0442</li>
        <li>\u041c\u0430\u043a\u0440\u043e-\u0444\u043b\u0435\u0448: 5&ndash;15 \u0442\u044b\u0441. $ \u043f\u0438\u043b\u043e\u0442; 2&ndash;5 \u0442\u044b\u0441. $/\u043c\u0435\u0441 \u0441\u0443\u0431\u0441\u043a\u0440\u0438\u043f\u0446\u0438\u044f</li>
      </ul>
    </div>
    <div>
      <strong>\u041f\u0435\u0440\u0432\u044b\u0439 \u0448\u0430\u0433</strong>
      <p>\u041c\u0430\u043a\u0440\u043e-\u0444\u043b\u0435\u0448: 3 \u0444\u043b\u0435\u0448\u0430 \u0437\u0430 8 \u043d\u0435\u0434\u0435\u043b\u044c, \u0444\u0438\u043a\u0441\u0430\u0446\u0438\u044f \u0434\u043e \u0438\u0441\u0445\u043e\u0434\u0430, 5&ndash;15 \u0442\u044b\u0441. $.</p>
    </div>
  </div>
</section>

<!-- \u0413\u041e\u0421\u0421\u0422\u0420\u0423\u041a\u0422\u0423\u0420\u0410 -->
<section class="card" id="gov">
  <h2>3. \u0413\u043e\u0441\u0441\u0442\u0440\u0443\u043a\u0442\u0443\u0440\u0430 (\u041c\u0438\u043d\u044d\u043a\u043e\u043d\u043e\u043c, \u0426\u0411)</h2>
  <p class="lead">\u041f\u0440\u043e\u0433\u043d\u043e\u0437 CPI &middot; \u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0441\u0430\u043d\u043a\u0446\u0438\u0439 &middot; \u0422\u043e\u0440\u0433\u043e\u0432\u0430\u044f \u043f\u043e\u043b\u0438\u0442\u0438\u043a\u0430 &middot; Enterprise</p>
  <div class="track">
    <div>
      <strong>\u0427\u0442\u043e \u043f\u043e\u043a\u0443\u043f\u0430\u044e\u0442</strong>
      <ul>
        <li>\u0415\u0436\u0435\u043c\u0435\u0441\u044f\u0447\u043d\u044b\u0439 \u043f\u0440\u043e\u0433\u043d\u043e\u0437\u043d\u044b\u0439 \u043f\u0430\u043a\u0435\u0442 CPI: 19 \u043a\u0432\u0430\u043d\u0442\u0438\u043b\u0435\u0439, \u043a\u043e\u043d\u043a\u0443\u0440\u0438\u0440\u0443\u044e\u0449\u0438\u0435 \u043c\u043e\u0434\u0435\u043b\u0438</li>
        <li>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0442\u043e\u0440\u0433\u043e\u0432\u044b\u0445 \u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0438\u0439 \u0438 \u0441\u0430\u043d\u043a\u0446\u0438\u0439 \u043d\u0430 IO-\u043c\u0430\u0442\u0440\u0438\u0446\u0435</li>
        <li>\u0411\u044e\u0434\u0436\u0435\u0442\u043d\u044b\u0439 \u0441\u0442\u0440\u0435\u0441\u0441 \u043f\u0440\u0438 \u0441\u044b\u0440\u044c\u0435\u0432\u043e\u043c \u0448\u043e\u043a\u0435: 2&ndash;3 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u044f</li>
        <li>\u041c\u0430\u043a\u0440\u043e\u043f\u0440\u0443\u0434\u0435\u043d\u0446\u0438\u0430\u043b\u044c\u043d\u044b\u0435 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0434\u043b\u044f \u0426\u0411: 3&ndash;5 \u0432\u043d\u0435\u0448\u043d\u0438\u0445 \u0448\u043e\u043a\u043e\u0432</li>
      </ul>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u043d\u043e\u0441\u0442\u044c</strong>
      <p>\u041d\u0435\u0437\u0430\u0432\u0438\u0441\u0438\u043c\u044b\u0439 \u0432\u043e\u0441\u043f\u0440\u043e\u0438\u0437\u0432\u043e\u0434\u0438\u043c\u044b\u0439 \u0440\u0430\u0441\u0447\u0451\u0442, \u043a\u043e\u0442\u043e\u0440\u044b\u0439 \u043c\u043e\u0436\u043d\u043e \u0437\u0430\u0449\u0438\u0442\u0438\u0442\u044c \u043f\u0435\u0440\u0435\u0434 \u043c\u0438\u043d\u0438\u0441\u0442\u0440\u043e\u043c. \u0426\u0438\u043a\u043b \u0437\u0430\u043a\u0443\u043f\u043a\u0438 6&ndash;18 \u043c\u0435\u0441;&mdash;\u043d\u0435 \u043f\u0435\u0440\u0432\u044b\u0439 \u0440\u044b\u043d\u043e\u043a.</p>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410, Enterprise)</strong>
      <ul>
        <li>\u041f\u0440\u043e\u0433\u043d\u043e\u0437 CPI: 50&ndash;200 \u0442\u044b\u0441. $/\u0433\u043e\u0434</li>
        <li>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0441\u0430\u043d\u043a\u0446\u0438\u0439: 100&ndash;400 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>\u0411\u044e\u0434\u0436\u0435\u0442\u043d\u044b\u0439 \u0441\u0442\u0440\u0435\u0441\u0441: 50&ndash;150 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>\u041c\u0430\u043a\u0440\u043e\u043f\u0440\u0443\u0434\u0435\u043d\u0446\u0438\u0430\u043b\u044c\u043d\u044b\u0435: 100&ndash;500 \u0442\u044b\u0441. $/\u0433\u043e\u0434</li>
      </ul>
    </div>
    <div>
      <strong>\u041f\u0435\u0440\u0432\u044b\u0439 \u0448\u0430\u0433</strong>
      <p>\u041d\u0435\u043a\u043b\u0430\u0441\u0441\u0438\u0444\u0438\u0446\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0439 \u043f\u0438\u043b\u043e\u0442 20&ndash;50 \u0442\u044b\u0441. $. \u0426\u0438\u043a\u043b 12+ \u043c\u0435\u0441; \u043d\u0443\u0436\u0435\u043d \u043f\u0430\u0440\u0442\u043d\u0451\u0440-\u0438\u043d\u0442\u0435\u0433\u0440\u0430\u0442\u043e\u0440 \u0438 \u0442\u0440\u0435\u043a-\u0440\u0435\u043a\u043e\u0440\u0434.</p>
    </div>
  </div>
</section>

<!-- \u041a\u041e\u0420\u041f\u041e\u0420\u0410\u0426\u0418\u042f -->
<section class="card amber" id="corp">
  <h2>4. \u041a\u043e\u0440\u043f\u043e\u0440\u0430\u0446\u0438\u044f</h2>
  <p class="lead">\u0426\u0435\u043f\u043e\u0447\u043a\u0438 \u043f\u043e\u0441\u0442\u0430\u0432\u043e\u043a &middot; \u0421\u044b\u0440\u044c\u0435\u0432\u044b\u0435 \u0438\u0437\u0434\u0435\u0440\u0436\u043a\u0438 &middot; \u0421\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0440\u0438\u0441\u043a \u043f\u0440\u0438\u0441\u0443\u0442\u0441\u0442\u0432\u0438\u044f &middot; Commercial $40&ndash;300\u043a</p>
  <div class="track">
    <div>
      <strong>\u0427\u0442\u043e \u043f\u043e\u043a\u0443\u043f\u0430\u044e\u0442</strong>
      <ul>
        <li>\u0418O-\u0440\u0430\u0441\u0447\u0451\u0442 \u044d\u043a\u0441\u043f\u043e\u0437\u0438\u0446\u0438\u0438 \u043a \u044d\u043d\u0435\u0440\u0433\u043e\u0448\u043e\u043a\u0443: Tier-2/Tier-3 \u043f\u043e\u0441\u0442\u0430\u0432\u0449\u0438\u043a\u0438</li>
        <li>\u041a\u0430\u0440\u0442\u0430 \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0435\u0439 \u0446\u0435\u043f\u043e\u0447\u043a\u0438: single-point-of-failure</li>
        <li>\u0421\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0441\u0442\u0440\u0435\u0441\u0441: 3&ndash;5 \u0441\u0442\u0440\u0430\u043d \u043f\u0440\u0438\u0441\u0443\u0442\u0441\u0442\u0432\u0438\u044f</li>
        <li>TCO \u0437\u0430\u043a\u0443\u043f\u043e\u043a: \u044d\u043d\u0435\u0440\u0433\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u0441\u043e\u0441\u0442\u0430\u0432\u043b\u044f\u044e\u0449\u0430\u044f \u0432 \u0446\u0435\u043d\u0435 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438</li>
      </ul>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u043d\u043e\u0441\u0442\u044c</strong>
      <p>\u041a\u0430\u0440\u0442\u0430 \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0435\u0439 \u0441 \u043f\u0440\u0438\u0432\u044f\u0437\u043a\u043e\u0439 \u043a \u0441\u0442\u0440\u0430\u043d\u0430\u043c \u0438 \u043e\u0442\u0440\u0430\u0441\u043b\u044f\u043c. SCM-\u0441\u0438\u0441\u0442\u0435\u043c\u0430 \u043d\u0435 \u0432\u0438\u0434\u0438\u0442 Tier-2/Tier-3; IO-\u043c\u0430\u0442\u0440\u0438\u0446\u0430 \u0432\u0438\u0434\u0438\u0442.</p>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410, Commercial)</strong>
      <ul>
        <li>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430: 7&ndash;15 \u0442\u044b\u0441. $</li>
        <li>\u042d\u043d\u0435\u0440\u0433\u043e\u0431\u044e\u0434\u0436\u0435\u0442 / IO: 20&ndash;60 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>\u0426\u0435\u043f\u043e\u0447\u043a\u0438: 25&ndash;70 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>\u0421\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0440\u0438\u0441\u043a: 15&ndash;50 \u0442\u044b\u0441. $/\u043f\u0430\u043a\u0435\u0442</li>
        <li>TCO: 10&ndash;30 \u0442\u044b\u0441. $/\u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044e</li>
      </ul>
    </div>
    <div>
      <strong>\u041f\u0435\u0440\u0432\u044b\u0439 \u0448\u0430\u0433</strong>
      <p>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430 1 \u043e\u0442\u0440\u0430\u0441\u043b\u0438, 3 \u043d\u0435\u0434\u0435\u043b\u0438, 7&ndash;15 \u0442\u044b\u0441. $. \u0418\u043b\u0438: TCO \u043e\u0434\u043d\u043e\u0439 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438, 2&ndash;3 \u043d\u0435\u0434\u0435\u043b\u0438.</p>
    </div>
  </div>
</section>

<!-- \u0412\u0415\u041d\u0427\u0423\u0420 -->
<section class="card" id="vc">
  <h2>5. \u0412\u0435\u043d\u0447\u0443\u0440 / \u0418\u043d\u0432\u0435\u0441\u0442\u0444\u043e\u043d\u0434</h2>
  <p class="lead">Due diligence \u043c\u0430\u043a\u0440\u043e-\u0441\u0440\u0435\u0434\u044b &middot; \u0420\u044b\u043d\u043e\u043a cleantech &middot; Research</p>
  <div class="track">
    <div>
      <strong>\u0427\u0442\u043e \u043f\u043e\u043a\u0443\u043f\u0430\u044e\u0442</strong>
      <ul>
        <li>DD-\u043c\u043e\u0434\u0443\u043b\u044c 2 \u043d\u0435\u0434\u0435\u043b\u0438: \u0441\u0442\u0440\u0430\u043d\u0430/\u0440\u0435\u0433\u0438\u043e\u043d \u0447\u0435\u0440\u0435\u0437 IO, 3 \u043c\u0430\u043a\u0440\u043e-\u0441\u0446\u0435\u043d\u0430\u0440\u0438\u044f</li>
        <li>IO-\u043a\u0430\u0440\u0442\u0430 \u0441\u043f\u0440\u043e\u0441\u0430 cleantech \u0432 5&ndash;10 \u0441\u0442\u0440\u0430\u043d\u0430\u0445</li>
        <li>\u041c\u0430\u043a\u0440\u043e-\u0440\u0438\u0441\u043a \u0446\u0435\u043f\u043e\u0447\u043a\u0438 \u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044c\u043d\u043e\u0439 \u043a\u043e\u043c\u043f\u0430\u043d\u0438\u0438</li>
        <li>White-label \u0430\u043d\u0430\u043b\u0438\u0442\u0438\u043a\u0438 \u0434\u043b\u044f \u043f\u043b\u0430\u0442\u0444\u043e\u0440\u043c\u044b (12+ \u043c\u0435\u0441)</li>
      </ul>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u043d\u043e\u0441\u0442\u044c</strong>
      <p>\u0421\u043a\u043e\u0440\u043e\u0441\u0442\u044c \u043e\u0442\u0441\u0435\u0432\u0430 \u0438 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0440\u044b\u043d\u043e\u0447\u043d\u043e\u0439 \u0433\u0438\u043f\u043e\u0442\u0435\u0437\u044b. \u0415\u0441\u0442\u044c \u043b\u0438 \u0443 \u0441\u0442\u0430\u0440\u0442\u0430\u043f\u0430 \u043c\u0430\u043a\u0440\u043e-\u0440\u044b\u043d\u043e\u043a \u2014 \u0438\u043b\u0438 \u043a\u0440\u0430\u0441\u0438\u0432\u044b\u0439 \u0441\u043b\u0430\u0439\u0434.</p>
    </div>
    <div>
      <strong>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410, Research)</strong>
      <ul>
        <li>DD \u043c\u0430\u043a\u0440\u043e-\u0441\u0440\u0435\u0434\u044b: 10&ndash;30 \u0442\u044b\u0441. $/\u0441\u0434\u0435\u043b\u043a\u0443</li>
        <li>\u0420\u044b\u043d\u043e\u043a cleantech: 20&ndash;50 \u0442\u044b\u0441. $/\u0440\u044b\u043d\u043e\u043a</li>
        <li>\u041c\u0430\u043a\u0440\u043e-\u0440\u0438\u0441\u043a \u0446\u0435\u043f\u043e\u0447\u043a\u0438: 15&ndash;40 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</li>
        <li>White-label: 100&ndash;500 \u0442\u044b\u0441. $/\u0433\u043e\u0434</li>
      </ul>
    </div>
    <div>
      <strong>\u041f\u0435\u0440\u0432\u044b\u0439 \u0448\u0430\u0433</strong>
      <p>\u041e\u0434\u0438\u043d \u0441\u0442\u0430\u0440\u0442\u0430\u043f/\u0440\u044b\u043d\u043e\u043a, 2 \u043d\u0435\u0434\u0435\u043b\u0438, 10&ndash;20 \u0442\u044b\u0441. $.</p>
    </div>
  </div>
</section>

<!-- \u041f\u041e\u0427\u0415\u041c\u0423 \u0417\u0410\u0429\u0418\u0422\u0418\u041c\u041e -->
<section class="card" id="defensible">
  <h2>\u041f\u043e\u0447\u0435\u043c\u0443 \u044d\u0442\u043e \u0437\u0430\u0449\u0438\u0442\u0438\u043c\u043e</h2>
  <ul>
    <li><strong>PIT-\u043a\u043e\u0440\u0440\u0435\u043a\u0442\u043d\u043e\u0441\u0442\u044c</strong>: \u043a\u0430\u0436\u0434\u043e\u0435 \u0447\u0438\u0441\u043b\u043e \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 \u0432\u0438\u043d\u0442\u0430\u0436 \u0438 \u0434\u0430\u0442\u0443 \u044d\u043c\u0438\u0441\u0441\u0438\u0438; 313 \u043f\u0440\u043e\u0432\u0435\u0440\u0435\u043d\u043d\u044b\u0445 \u0442\u043e\u0447\u0435\u043a.</li>
    <li><strong>\u041f\u0440\u043e\u0442\u043e\u043a\u043e\u043b\u044b v4/v5</strong>: \u043f\u0440\u043e\u0442\u043e\u043a\u043e\u043b \u0434\u043e \u0440\u0430\u0441\u0447\u0451\u0442\u0430, \u043f\u0440\u0435\u0434\u0440\u0435\u0433\u0438\u0441\u0442\u0440\u0430\u0446\u0438\u044f, SHA-256.</li>
    <li><strong>\u041e\u0442\u0440\u0438\u0446\u0430\u0442\u0435\u043b\u044c\u043d\u044b\u0435 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u044b</strong>: \u0432\u0441\u0435 \u043f\u0440\u043e\u043c\u0430\u0445\u0438 \u0438 \u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0438\u044f \u043f\u0443\u0431\u043b\u0438\u043a\u0443\u044e\u0442\u0441\u044f; \u043d\u0435\u0442 \u0441\u043a\u0440\u044b\u0442\u044b\u0445 \u043d\u0435\u0443\u0434\u0430\u0447.</li>
    <li><strong>CANDIDATE \u00e2\u0089\u00a0 ADMITTED</strong>: \u0441\u0442\u0430\u0442\u0443\u0441 \u043e\u043f\u0443\u0431\u043b\u0438\u043a\u043e\u0432\u0430\u043d, \u043d\u0435 \u0441\u043a\u0440\u044b\u0442; \u043f\u043e\u043a\u0443\u043f\u0430\u0442\u0435\u043b\u044c \u0432\u0438\u0434\u0438\u0442 \u0440\u0438\u0441\u043a \u0434\u043e \u0434\u043e\u0433\u043e\u0432\u043e\u0440\u0430.</li>
  </ul>
  <p>\u0421\u0441\u044b\u043b\u043a\u0438: <a href="commercial.html">\u0426\u0435\u043d\u044b \u0438 ROI</a> &middot; <a href="science.html">\u041d\u0430\u0443\u043a\u0430</a> &middot; <a href="process.html">\u041a\u0430\u043a \u0440\u0430\u0431\u043e\u0442\u0430\u0435\u043c</a></p>
</section>
"""

# ---------------------------------------------------------------------------
# PRODUCTS RU
# ---------------------------------------------------------------------------
PRODUCTS_RU = """
<div class="page-hero">
  <p class="kicker">AMFE \u00b7 \u041f\u0440\u043e\u0434\u0443\u043a\u0442\u044b</p>
  <h1>\u041a\u0430\u0440\u0442\u0430 \u043f\u0440\u043e\u0434\u0443\u043a\u0442\u043e\u0432</h1>
  <p class="lead">
    \u041f\u0440\u043e\u0434\u0443\u043a\u0442\u044b, \u0437\u0430\u0434\u0430\u0447\u0438 \u0438 \u0446\u0435\u043d\u043e\u0432\u044b\u0435 \u043f\u043e\u043b\u043e\u0441\u044b. \u0412\u0441\u0451 \u2014 <code>DRAFT</code>,
    <code>RESEARCH_ONLY</code>, <code>admission=false</code>. \u0426\u0435\u043d\u044b \u2014 \u0433\u0438\u043f\u043e\u0442\u0435\u0437\u044b B2B \u043f\u043e\u0437\u0438\u0446\u0438\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f; \u043a\u043b\u0438\u0435\u043d\u0442\u043e\u0432: 0.
  </p>
  <div class="badges">
    <span class="badge badge-warn">DRAFT \u00b7 RESEARCH_ONLY</span>
    <span class="badge badge-warn">admission=false \u00b7 \u041a\u043b\u0438\u0435\u043d\u0442\u043e\u0432: 0</span>
    <span class="badge badge-ok">25 \u043e\u0444\u0444\u0435\u0440\u043e\u0432 \u00b7 5 \u043f\u0440\u043e\u0434\u0443\u043a\u0442\u043e\u0432</span>
  </div>
</div>

<section class="card lime" id="client-pack">
  <h2>Client Pack v2</h2>
  <p><strong>\u0410\u0440\u0442\u0435\u0444\u0430\u043a\u0442:</strong> \u043e\u0442\u0447\u0451\u0442 + \u0434\u0430\u043d\u043d\u044b\u0435 \u043f\u0440\u043e\u0433\u043d\u043e\u0437\u0430 CPI + scorecard + \u0434\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u0430\u0446\u0438\u044f \u043f\u0440\u043e\u0442\u043e\u043a\u043e\u043b\u0430</p>
  <table>
    <thead><tr><th>\u0417\u0430\u0434\u0430\u0447\u0430</th><th>\u041e\u0444\u0444\u0435\u0440</th><th>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410)</th></tr></thead>
    <tbody>
      <tr><td>\u041f\u0440\u043e\u0433\u043d\u043e\u0437 CPI T1 + 19 \u043a\u0432\u0430\u043d\u0442\u0438\u043b\u0435\u0439</td><td>CP-01 Forecast Pack</td><td>5&ndash;10 \u0442\u044b\u0441. $ \u043f\u0438\u043b\u043e\u0442</td></tr>
      <tr><td>\u041c\u0430\u043a\u0440\u043e-\u0444\u043b\u0435\u0448 (\u0434\u043e 3 \u0441\u0442\u0440.)</td><td>CP-02 Flash</td><td>5&ndash;15 \u0442\u044b\u0441. $/\u0432\u044b\u043f\u0443\u0441\u043a</td></tr>
      <tr><td>Scorecard 313 PIT-\u0442\u043e\u0447\u0435\u043a</td><td>CP-03 Scorecard</td><td>\u0432 \u0441\u043e\u0441\u0442\u0430\u0432\u0435 \u043f\u0430\u043a\u0435\u0442\u0430</td></tr>
      <tr><td>\u041f\u0440\u043e\u0442\u043e\u043a\u043e\u043b v5 + \u0436\u0443\u0440\u043d\u0430\u043b \u043f\u0440\u043e\u0433\u043d\u043e\u0437\u043e\u0432</td><td>CP-04 Protocol</td><td>\u0432 \u0441\u043e\u0441\u0442\u0430\u0432\u0435 \u043f\u0430\u043a\u0435\u0442\u0430</td></tr>
      <tr><td>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430 2 \u0441\u0442\u0440\u0430\u043d, 4 \u043d\u0435\u0434\u0435\u043b\u0438</td><td>CP-05 Country Scan</td><td>7&ndash;15 \u0442\u044b\u0441. $</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="forecast-api">
  <h2>Forecast API v2</h2>
  <p><strong>\u0410\u0440\u0442\u0435\u0444\u0430\u043a\u0442:</strong> \u0441\u0442\u0430\u0442\u0438\u0447\u0435\u0441\u043a\u0438\u0439 JSON API; CPI-\u043f\u0440\u043e\u0433\u043d\u043e\u0437 + \u0441\u0446\u0435\u043d\u0430\u0440\u043d\u044b\u0435 \u043c\u0435\u0442\u0440\u0438\u043a\u0438; \u043d\u0435\u0442 SLA \u0438 \u0430\u0432\u0442\u043e\u0440\u0438\u0437\u0430\u0446\u0438\u0438</p>
  <table>
    <thead><tr><th>\u0417\u0430\u0434\u0430\u0447\u0430</th><th>\u041e\u0444\u0444\u0435\u0440</th><th>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410)</th></tr></thead>
    <tbody>
      <tr><td>Build vs buy: \u043c\u0430\u043a\u0440\u043e-\u0434\u0430\u043d\u043d\u044b\u0435 \u0432 \u043f\u043b\u0430\u0442\u0444\u043e\u0440\u043c\u0443</td><td>FA-01 Static API</td><td>7&ndash;15 \u0442\u044b\u0441. $ \u043f\u0438\u043b\u043e\u0442</td></tr>
      <tr><td>\u0418\u043d\u0442\u0435\u0433\u0440\u0430\u0446\u0438\u044f API + \u0434\u043e\u043a\u0443\u043c\u0435\u043d\u0442\u0430\u0446\u0438\u044f</td><td>FA-02 Integration Pack</td><td>15&ndash;25 \u0442\u044b\u0441. $</td></tr>
      <tr><td>API + SLA + \u0430\u0432\u0442\u043e\u0440\u0438\u0437\u0430\u0446\u0438\u044f (6&ndash;12 \u043c\u0435\u0441)</td><td>FA-03 Commercial API</td><td>40&ndash;150 \u0442\u044b\u0441. $/\u0433\u043e\u0434</td></tr>
      <tr><td>White-label \u043f\u043e\u0434 \u0431\u0440\u0435\u043d\u0434\u043e\u043c \u043a\u043b\u0438\u0435\u043d\u0442\u0430</td><td>FA-04 White-label</td><td>100&ndash;500 \u0442\u044b\u0441. $/\u0433\u043e\u0434</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="flaks">
  <h2>FLAKS (\u0437\u0430\u043a\u0443\u043f\u043a\u0438)</h2>
  <p><strong>\u0410\u0440\u0442\u0435\u0444\u0430\u043a\u0442:</strong> IO-\u0440\u0430\u0441\u0447\u0451\u0442 \u044d\u043d\u0435\u0440\u0433\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u043e\u0439 \u0441\u043e\u0441\u0442\u0430\u0432\u043b\u044f\u044e\u0449\u0435\u0439 \u0432 \u0446\u0435\u043d\u0435 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438 \u0437\u0430\u043a\u0443\u043f\u043e\u043a</p>
  <table>
    <thead><tr><th>\u0417\u0430\u0434\u0430\u0447\u0430</th><th>\u041e\u0444\u0444\u0435\u0440</th><th>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410)</th></tr></thead>
    <tbody>
      <tr><td>TCO: \u044d\u043d\u0435\u0440\u0433\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u0441\u043e\u0441\u0442\u0430\u0432\u043b\u044f\u044e\u0449\u0430\u044f 1 \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438</td><td>FL-01 TCO Scan</td><td>10&ndash;20 \u0442\u044b\u0441. $</td></tr>
      <tr><td>3 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u044f \u0446\u0435\u043d + \u0438\u043d\u0434\u0435\u043a\u0441\u0430\u0446\u0438\u044f \u043a\u043e\u043d\u0442\u0440\u0430\u043a\u0442\u0430</td><td>FL-02 TCO Stress</td><td>15&ndash;30 \u0442\u044b\u0441. $/\u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u044e</td></tr>
      <tr><td>\u041f\u043e\u0440\u0442\u0444\u0435\u043b\u044c \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0439 (3&ndash;5)</td><td>FL-03 Portfolio</td><td>20&ndash;50 \u0442\u044b\u0441. $/\u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044c</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="scenarios">
  <h2>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0438 \u0441\u0442\u0440\u0435\u0441\u0441-\u0442\u0435\u0441\u0442\u044b</h2>
  <p><strong>\u0410\u0440\u0442\u0435\u0444\u0430\u043a\u0442:</strong> 8 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0435\u0432 energy/import/FX \u043d\u0430 \u0440\u0435\u0430\u043b\u044c\u043d\u043e\u0439 FIGARO 2019 (50\xd764); \u044d\u0444\u0444\u0435\u043a\u0442 \u044d\u043d\u0435\u0440\u0433\u043e\u0448\u043e\u043a\u0430 &minus;0,149% \u0412\u0412\u041f \u2014 \u0424\u0410\u041a\u0422</p>
  <table>
    <thead><tr><th>\u0417\u0430\u0434\u0430\u0447\u0430</th><th>\u041e\u0444\u0444\u0435\u0440</th><th>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0422\u0415\u0417\u0410)</th></tr></thead>
    <tbody>
      <tr><td>\u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430 \u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044f 2 \u0441\u0442\u0440., 4 \u043d\u0435\u0434.</td><td>SC-01 Discovery</td><td>7&ndash;15 \u0442\u044b\u0441. $</td></tr>
      <tr><td>\u041c\u0430\u043a\u0440\u043e-\u0441\u0442\u0440\u0435\u0441\u0441 \u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044f 3&ndash;5 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0435\u0432</td><td>SC-02 Stress</td><td>20&ndash;50 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</td></tr>
      <tr><td>\u0421\u044b\u0440\u044c\u0435\u0432\u043e\u0439 \u0448\u043e\u043a \u0434\u043b\u044f \u0444\u043e\u043d\u0434\u0430</td><td>SC-03 Commodity Shock</td><td>15&ndash;40 \u0442\u044b\u0441. $/\u0440\u0430\u0441\u0447\u0451\u0442</td></tr>
      <tr><td>\u0421\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0442\u043e\u0440\u0433\u043e\u0432\u043e\u0439 \u043f\u043e\u043b\u0438\u0442\u0438\u043a\u0438 / \u0441\u0430\u043d\u043a\u0446\u0438\u0439</td><td>SC-04 Trade Policy</td><td>25&ndash;80 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</td></tr>
      <tr><td>\u0421\u0442\u0440\u0430\u043d\u043e\u0432\u043e\u0439 \u0440\u0438\u0441\u043a \u043f\u0440\u0438\u0441\u0443\u0442\u0441\u0442\u0432\u0438\u044f / \u0441\u0434\u0435\u043b\u043a\u0438</td><td>SC-05 Country Risk</td><td>15&ndash;80 \u0442\u044b\u0441. $</td></tr>
      <tr><td>\u0411\u044e\u0434\u0436\u0435\u0442\u043d\u044b\u0439 \u0441\u0442\u0440\u0435\u0441\u0441 \u043f\u0440\u0438 \u0441\u044b\u0440\u044c\u0435\u0432\u043e\u043c \u0448\u043e\u043a\u0435</td><td>SC-06 Budget Stress</td><td>50&ndash;150 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</td></tr>
      <tr><td>\u041c\u0430\u043a\u0440\u043e\u043f\u0440\u0443\u0434\u0435\u043d\u0446\u0438\u0430\u043b\u044c\u043d\u044b\u0435 \u0441\u0446\u0435\u043d\u0430\u0440\u0438\u0438 \u0434\u043b\u044f \u0426\u0411</td><td>SC-07 Macroprudential</td><td>100&ndash;500 \u0442\u044b\u0441. $/\u0433\u043e\u0434</td></tr>
      <tr><td>\u041f\u0440\u043e\u0433\u043d\u043e\u0437 CPI: 50&ndash;200 \u0442\u044b\u0441. $/\u0433\u043e\u0434 (Enterprise)</td><td>SC-08 CPI Gov</td><td>50&ndash;200 \u0442\u044b\u0441. $/\u0433\u043e\u0434</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="macro-stress">
  <h2>\u041c\u0430\u043a\u0440\u043e-\u0441\u0442\u0440\u0435\u0441\u0441 (\u0446\u0435\u043f\u043e\u0447\u043a\u0438 \u043f\u043e\u0441\u0442\u0430\u0432\u043e\u043a)</h2>
  <p><strong>\u0410\u0440\u0442\u0435\u0444\u0430\u043a\u0442:</strong> IO-\u043c\u0430\u0442\u0440\u0438\u0446\u0430 50\xd764; import-shock \u043f\u043e 50 \u0441\u0442\u0440\u0430\u043d\u0430\u043c \u2014 \u0424\u0410\u041a\u0422</p>
  <table>
    <thead><tr><th>\u0417\u0430\u0434\u0430\u0447\u0430</th><th>\u041e\u0444\u0444\u0435\u0440</th><th>\u0426\u0435\u043d\u0430 (\u0413\u0418\u041f\u041e\u0442\u0415\u0417\u0410)</th></tr></thead>
    <tbody>
      <tr><td>DD \u043c\u0430\u043a\u0440\u043e-\u0441\u0440\u0435\u0434\u044b \u0441\u0442\u0430\u0440\u0442\u0430\u043f\u0430</td><td>MS-01 VC DD</td><td>10&ndash;30 \u0442\u044b\u0441. $/\u0441\u0434\u0435\u043b\u043a\u0443</td></tr>
      <tr><td>\u0420\u044b\u043d\u043e\u043a cleantech/energy tech</td><td>MS-02 Cleantech Market</td><td>20&ndash;50 \u0442\u044b\u0441. $/\u0440\u044b\u043d\u043e\u043a</td></tr>
      <tr><td>\u041c\u0430\u043a\u0440\u043e-\u0440\u0438\u0441\u043a \u0446\u0435\u043f\u043e\u0447\u043a\u0438 \u043f\u043e\u0440\u0442\u0444\u0435\u043b\u044c\u043d\u043e\u0439 \u043a\u043e\u043c\u043f\u0430\u043d\u0438\u0438</td><td>MS-03 Portfolio SC</td><td>15&ndash;40 \u0442\u044b\u0441. $/\u043f\u0440\u043e\u0435\u043a\u0442</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="links">
  <h2>\u0421\u043c. \u0442\u0430\u043a\u0436\u0435</h2>
  <ul>
    <li><a href="science.html">\u041d\u0430\u0443\u0447\u043d\u0430\u044f \u0431\u0430\u0437\u0430</a> &mdash; \u043c\u0435\u0442\u043e\u0434\u043e\u043b\u043e\u0433\u0438\u044f 17 \u0431\u043b\u043e\u043a\u043e\u0432</li>
    <li><a href="references.html">\u0418\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u0438</a> &mdash; FIGARO, WIOD, \u043f\u0440\u043e\u0442\u043e\u043a\u043e\u043b\u044b</li>
    <li><a href="commercial.html">\u041a\u043e\u043c\u043c\u0435\u0440\u0447\u0435\u0441\u043a\u0438\u0435 \u0443\u0441\u043b\u043e\u0432\u0438\u044f</a> &mdash; 25 \u043e\u0444\u0444\u0435\u0440\u043e\u0432, \u0446\u0435\u043d\u043e\u0432\u044b\u0435 \u043f\u043e\u043b\u043e\u0441\u044b</li>
    <li><a href="roadmap.html">\u0420\u043e\u0434\u043c\u0430\u043f</a> &mdash; G4, C6, \u043f\u0443\u0442\u044c \u043a LIMITED_DEPLOYMENT</li>
    <li><a href="competitors.html">\u041a\u043e\u043d\u043a\u0443\u0440\u0435\u043d\u0442\u044b</a> &mdash; \u043f\u043e\u0437\u0438\u0446\u0438\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435</li>
    <li><a href="buyers.html">\u0414\u043b\u044f \u043a\u043e\u0433\u043e</a> &mdash; \u043f\u043e\u043a\u0443\u043f\u0430\u0442\u0435\u043b\u0438, \u043a\u0435\u0439\u0441\u044b, \u043f\u0435\u0440\u0432\u044b\u0435 \u0448\u0430\u0433\u0438</li>
  </ul>
</section>
"""

# ---------------------------------------------------------------------------
# BUYERS EN
# ---------------------------------------------------------------------------
BUYERS_EN = """
<div class="page-hero">
  <p class="kicker">AMFE &middot; Audiences</p>
  <h1>For whom</h1>
  <p class="lead">
    5 audiences that need macro supply-chain and country-risk analytics.
    Prices are <strong>positioning hypotheses</strong>, B2B, pre-tax; clients: 0, payments: 0.
  </p>
  <div class="badges">
    <span class="badge badge-warn">RESEARCH_ONLY &middot; admission=false</span>
    <span class="badge badge-warn">Clients: 0 &middot; Payments: 0</span>
  </div>
</div>

<section class="card lime" id="bank">
  <h2>1. Bank</h2>
  <p class="lead">Macro portfolio stress &middot; CPI forecast for rates &middot; Country risk</p>
  <div class="track">
    <div>
      <strong>What they buy</strong>
      <ul>
        <li>Stress test 4&ndash;6 weeks: FIGARO/WIOD matrix, 3&ndash;5 shock scenarios</li>
        <li>Interval CPI T1 forecast: 19 quantiles, CANDIDATE status</li>
        <li>Trade-policy &amp; sanctions scenarios: effects across 50 countries</li>
        <li>API access: scenario metrics, scorecard 313 points</li>
      </ul>
    </div>
    <div>
      <strong>Value</strong>
      <p>Defensible decision rationale: number + interval + source + scenario range + assumption list. Cross-country supply-chain layer not in standard portfolio stress.</p>
    </div>
    <div>
      <strong>Price (HYPOTHESIS)</strong>
      <ul>
        <li>Diagnostic: $7&ndash;15k</li>
        <li>Stress test: $20&ndash;50k/project</li>
        <li>API: $40&ndash;150k/year</li>
        <li>Research ($5&ndash;30k): CPI pilot $5&ndash;10k</li>
      </ul>
    </div>
    <div>
      <strong>First step</strong>
      <p>Diagnostic 2 countries, 4 weeks, $7&ndash;15k. Or: CPI CANDIDATE pilot, $5&ndash;10k, until outcome.</p>
    </div>
  </div>
</section>

<section class="card" id="fund">
  <h2>2. Investment Fund</h2>
  <p class="lead">Macro scenarios for allocation &middot; Commodity shocks &middot; Macro flash</p>
  <div class="track">
    <div>
      <strong>What they buy</strong>
      <ul>
        <li>Scenario pack: 3&ndash;5 energy/import/FX scenarios, &ldquo;winners/losers&rdquo; table</li>
        <li>IO commodity shock map: top-5 countries and sectors</li>
        <li>Macro flash 1&ndash;3 pp.: event, IO scenario, range, 3 triggers</li>
        <li>DD module for a deal: country risk + energy exposure</li>
      </ul>
    </div>
    <div>
      <strong>Value</strong>
      <p>Speed of allocation rationale before an investment committee. Secondary shock effects via IO &mdash; not just direct ones.</p>
    </div>
    <div>
      <strong>Price (HYPOTHESIS, pilot $5&ndash;15k)</strong>
      <ul>
        <li>Allocation scenarios: $25&ndash;75k/project</li>
        <li>Commodity shock: $15&ndash;40k/run</li>
        <li>Macro flash: $5&ndash;15k pilot; $2&ndash;5k/month subscription</li>
      </ul>
    </div>
    <div>
      <strong>First step</strong>
      <p>Macro flash: 3 flashes over 8 weeks, fixed before outcome, $5&ndash;15k.</p>
    </div>
  </div>
</section>

<section class="card" id="gov">
  <h2>3. Government (MoE, Central Bank)</h2>
  <p class="lead">CPI forecast &middot; Sanctions scenarios &middot; Trade policy &middot; Enterprise</p>
  <div class="track">
    <div>
      <strong>What they buy</strong>
      <ul>
        <li>Monthly CPI forecast pack: 19 quantiles, competing models</li>
        <li>Trade restriction and sanctions scenarios on IO matrix</li>
        <li>Budget stress under commodity shock: 2&ndash;3 scenarios</li>
        <li>Macroprudential scenarios for CB: 3&ndash;5 external shocks</li>
      </ul>
    </div>
    <div>
      <strong>Value</strong>
      <p>Independent reproducible calculation defensible before a minister. Procurement cycle 6&ndash;18 months &mdash; not the first market.</p>
    </div>
    <div>
      <strong>Price (HYPOTHESIS, Enterprise)</strong>
      <ul>
        <li>CPI forecast: $50&ndash;200k/year</li>
        <li>Sanctions scenarios: $100&ndash;400k/project</li>
        <li>Budget stress: $50&ndash;150k/project</li>
        <li>Macroprudential: $100&ndash;500k/year</li>
      </ul>
    </div>
    <div>
      <strong>First step</strong>
      <p>Unclassified pilot $20&ndash;50k. Requires 12+ months, track record, and integration partner.</p>
    </div>
  </div>
</section>

<section class="card amber" id="corp">
  <h2>4. Corporation</h2>
  <p class="lead">Supply chains &middot; Commodity costs &middot; Country risk of presence &middot; Commercial $40&ndash;300k</p>
  <div class="track">
    <div>
      <strong>What they buy</strong>
      <ul>
        <li>IO calculation of energy shock exposure: Tier-2/Tier-3 suppliers</li>
        <li>Supply-chain vulnerability map: single-point-of-failure nodes</li>
        <li>Country stress for 3&ndash;5 presence countries</li>
        <li>TCO procurement: energy component in category price</li>
      </ul>
    </div>
    <div>
      <strong>Value</strong>
      <p>Vulnerability map with country and sector linkages. SCM systems see Tier-1; IO matrix sees Tier-2/Tier-3.</p>
    </div>
    <div>
      <strong>Price (HYPOTHESIS, Commercial)</strong>
      <ul>
        <li>Diagnostic: $7&ndash;15k</li>
        <li>Energy budget / IO: $20&ndash;60k/project</li>
        <li>Supply chains: $25&ndash;70k/project</li>
        <li>Country risk: $15&ndash;50k/pack</li>
        <li>TCO: $10&ndash;30k/category</li>
      </ul>
    </div>
    <div>
      <strong>First step</strong>
      <p>Diagnostic 1 sector, 3 weeks, $7&ndash;15k. Or: TCO one category, 2&ndash;3 weeks.</p>
    </div>
  </div>
</section>

<section class="card" id="vc">
  <h2>5. Venture / Investment Fund</h2>
  <p class="lead">Macro environment due diligence &middot; Cleantech market &middot; Research</p>
  <div class="track">
    <div>
      <strong>What they buy</strong>
      <ul>
        <li>DD module 2 weeks: country/region via IO, 3 macro scenarios</li>
        <li>IO demand map for cleantech in 5&ndash;10 countries</li>
        <li>Macro supply-chain risk of portfolio company</li>
        <li>White-label analytics for platform (12+ months)</li>
      </ul>
    </div>
    <div>
      <strong>Value</strong>
      <p>Speed of screening and market hypothesis validation. Does a startup have a macro market &mdash; or a nice slide.</p>
    </div>
    <div>
      <strong>Price (HYPOTHESIS, Research)</strong>
      <ul>
        <li>Macro DD: $10&ndash;30k/deal</li>
        <li>Cleantech market: $20&ndash;50k/market</li>
        <li>Supply chain macro risk: $15&ndash;40k/project</li>
        <li>White-label: $100&ndash;500k/year</li>
      </ul>
    </div>
    <div>
      <strong>First step</strong>
      <p>One startup/market, 2 weeks, $10&ndash;20k.</p>
    </div>
  </div>
</section>

<section class="card" id="defensible">
  <h2>Why it is defensible</h2>
  <ul>
    <li><strong>PIT correctness</strong>: every number carries a vintage and emission date; 313 verified points.</li>
    <li><strong>Protocols v4/v5</strong>: protocol before calculation, pre-registration, SHA-256.</li>
    <li><strong>Negative results published</strong>: all misses and limitations are public; no hidden failures.</li>
    <li><strong>CANDIDATE &ne; ADMITTED</strong>: status is published, not hidden; buyer sees risk before contract.</li>
  </ul>
  <p>See also: <a href="../commercial.html">Prices &amp; ROI</a> &middot; <a href="../science.html">Science</a> &middot; <a href="process.html">How we work</a></p>
</section>
"""

# ---------------------------------------------------------------------------
# PRODUCTS EN
# ---------------------------------------------------------------------------
PRODUCTS_EN = """
<div class="page-hero">
  <p class="kicker">AMFE &middot; Products</p>
  <h1>Product map</h1>
  <p class="lead">
    Products, tasks and price bands. Everything &mdash; <code>DRAFT</code>,
    <code>RESEARCH_ONLY</code>, <code>admission=false</code>. Prices are B2B positioning hypotheses; clients: 0.
  </p>
  <div class="badges">
    <span class="badge badge-warn">DRAFT &middot; RESEARCH_ONLY</span>
    <span class="badge badge-warn">admission=false &middot; Clients: 0</span>
    <span class="badge badge-ok">25 offers &middot; 5 products</span>
  </div>
</div>

<section class="card lime" id="client-pack">
  <h2>Client Pack v2</h2>
  <p><strong>Artifact:</strong> report + CPI forecast data + scorecard + protocol documentation</p>
  <table>
    <thead><tr><th>Task</th><th>Offer</th><th>Price (HYPOTHESIS)</th></tr></thead>
    <tbody>
      <tr><td>CPI T1 forecast + 19 quantiles</td><td>CP-01 Forecast Pack</td><td>$5&ndash;10k pilot</td></tr>
      <tr><td>Macro flash (up to 3 pp.)</td><td>CP-02 Flash</td><td>$5&ndash;15k/issue</td></tr>
      <tr><td>Scorecard 313 PIT points</td><td>CP-03 Scorecard</td><td>included in pack</td></tr>
      <tr><td>Protocol v5 + forecast journal</td><td>CP-04 Protocol</td><td>included in pack</td></tr>
      <tr><td>Diagnostic 2 countries, 4 weeks</td><td>CP-05 Country Scan</td><td>$7&ndash;15k</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="forecast-api">
  <h2>Forecast API v2</h2>
  <p><strong>Artifact:</strong> static JSON API; CPI forecast + scenario metrics; no SLA or auth yet</p>
  <table>
    <thead><tr><th>Task</th><th>Offer</th><th>Price (HYPOTHESIS)</th></tr></thead>
    <tbody>
      <tr><td>Build vs buy: macro data into platform</td><td>FA-01 Static API</td><td>$7&ndash;15k pilot</td></tr>
      <tr><td>API integration + documentation</td><td>FA-02 Integration Pack</td><td>$15&ndash;25k</td></tr>
      <tr><td>API + SLA + auth (6&ndash;12 months)</td><td>FA-03 Commercial API</td><td>$40&ndash;150k/year</td></tr>
      <tr><td>White-label under client brand</td><td>FA-04 White-label</td><td>$100&ndash;500k/year</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="flaks">
  <h2>FLAKS (procurement)</h2>
  <p><strong>Artifact:</strong> IO calculation of energy component in procurement category price</p>
  <table>
    <thead><tr><th>Task</th><th>Offer</th><th>Price (HYPOTHESIS)</th></tr></thead>
    <tbody>
      <tr><td>TCO: energy component of 1 category</td><td>FL-01 TCO Scan</td><td>$10&ndash;20k</td></tr>
      <tr><td>3 price scenarios + contract indexation</td><td>FL-02 TCO Stress</td><td>$15&ndash;30k/category</td></tr>
      <tr><td>Category portfolio (3&ndash;5)</td><td>FL-03 Portfolio</td><td>$20&ndash;50k/portfolio</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="scenarios">
  <h2>Scenarios &amp; Stress Tests</h2>
  <p><strong>Artifact:</strong> 8 energy/import/FX scenarios on real FIGARO 2019 (50&times;64); energy shock &minus;0.149% GDP &mdash; FACT</p>
  <table>
    <thead><tr><th>Task</th><th>Offer</th><th>Price (HYPOTHESIS)</th></tr></thead>
    <tbody>
      <tr><td>Portfolio diagnostic 2 pp., 4 weeks</td><td>SC-01 Discovery</td><td>$7&ndash;15k</td></tr>
      <tr><td>Portfolio macro stress 3&ndash;5 scenarios</td><td>SC-02 Stress</td><td>$20&ndash;50k/project</td></tr>
      <tr><td>Commodity shock for fund</td><td>SC-03 Commodity Shock</td><td>$15&ndash;40k/run</td></tr>
      <tr><td>Trade policy / sanctions scenarios</td><td>SC-04 Trade Policy</td><td>$25&ndash;80k/project</td></tr>
      <tr><td>Country risk of presence / deal</td><td>SC-05 Country Risk</td><td>$15&ndash;80k</td></tr>
      <tr><td>Budget stress under commodity shock</td><td>SC-06 Budget Stress</td><td>$50&ndash;150k/project</td></tr>
      <tr><td>Macroprudential scenarios for CB</td><td>SC-07 Macroprudential</td><td>$100&ndash;500k/year</td></tr>
      <tr><td>CPI forecast for government</td><td>SC-08 CPI Gov</td><td>$50&ndash;200k/year</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="macro-stress">
  <h2>Macro Stress (supply chains)</h2>
  <p><strong>Artifact:</strong> IO matrix 50&times;64; import-shock across 50 countries &mdash; FACT</p>
  <table>
    <thead><tr><th>Task</th><th>Offer</th><th>Price (HYPOTHESIS)</th></tr></thead>
    <tbody>
      <tr><td>DD of startup macro environment</td><td>MS-01 VC DD</td><td>$10&ndash;30k/deal</td></tr>
      <tr><td>Cleantech/energy tech market</td><td>MS-02 Cleantech Market</td><td>$20&ndash;50k/market</td></tr>
      <tr><td>Supply-chain macro risk of portfolio co.</td><td>MS-03 Portfolio SC</td><td>$15&ndash;40k/project</td></tr>
    </tbody>
  </table>
</section>

<section class="card" id="links">
  <h2>See also</h2>
  <ul>
    <li><a href="../science.html">Science</a> &mdash; 17-block methodology</li>
    <li><a href="../references.html">References</a> &mdash; FIGARO, WIOD, protocols</li>
    <li><a href="../commercial.html">Commercial terms</a> &mdash; 25 offers, price bands</li>
    <li><a href="../roadmap.html">Roadmap</a> &mdash; G4, C6, path to LIMITED_DEPLOYMENT</li>
    <li><a href="competitors.html">Competitors</a> &mdash; positioning</li>
    <li><a href="buyers.html">For whom</a> &mdash; buyers, cases, first steps</li>
  </ul>
</section>
"""


def main():
    build("ru", "buyers.html", BUYERS_RU)
    build("ru", "products.html", PRODUCTS_RU)
    build("en", "buyers.html", BUYERS_EN)
    build("en", "products.html", PRODUCTS_EN)

    # Patch nav on all existing RU pages
    for name in ("index.html", "model.html", "forecast.html", "scenarios.html",
                  "data.html", "methodology.html", "docs.html", "status.html",
                  "science.html", "references.html", "commercial.html",
                  "roadmap.html", "competitors.html", "process.html", "terms.html"):
        p = ROOT / name
        if p.exists():
            patch_nav(p, "ru")

    # Patch nav on existing EN pages
    en_root = ROOT / "en"
    for name in ("index.html", "model.html", "forecast.html", "scenarios.html",
                 "data.html", "methodology.html", "docs.html", "status.html",
                 "competitors.html", "process.html", "terms.html"):
        p = en_root / name
        if p.exists():
            patch_nav(p, "en")

    print("AMFE Wave 6: built buyers/products RU+EN and patched nav")


if __name__ == "__main__":
    main()
