#!/usr/bin/env python3
"""Wave5 builder for AMFE site: terms.html + process.html (RU/EN) + nav links."""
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


def inject(header: str, lang: str, current: str) -> str:
    if lang == "ru":
        anchor = '<a href="competitors.html">Конкуренты</a>'
        add = (anchor + '\n      <a href="process.html">Как работаем</a>'
               '\n      <a href="terms.html">Условия</a>')
    else:
        anchor = '<a href="competitors.html">Competitors</a>'
        add = (anchor + '\n      <a href="process.html">How we work</a>'
               '\n      <a href="terms.html">Terms</a>')
    if anchor in header:
        header = header.replace(anchor, add, 1)
    return header


def build(lang: str, page: str, content: str):
    head, header, foot = parts(RU if lang == "ru" else EN)
    header = inject(header, lang, page)
    if lang == "ru":
        body = ('<body>\n<a class="skip-link" href="#main">К содержимому</a>\n\n'
                + header + '\n\n<main class="wrap" id="main">\n' + content
                + '\n</main>\n\n' + foot)
        out = ROOT / page
    else:
        body = ('<body>\n<a class="skip-link" href="#main">Skip to content</a>\n\n'
                + header + '\n\n<main class="wrap" id="main">\n' + content
                + '\n</main>\n\n' + foot)
        out = ROOT / "en" / page
    out.write_text(head + body, encoding="utf-8")
    return out


def card(title, body, cls=""):
    c = f'card {cls}'.strip()
    return f'<section class="{c}"><h2>{title}</h2>\n{body}\n</section>\n'


def patch_nav(path: Path, lang: str):
    t = path.read_text(encoding="utf-8")
    if "process.html" in t:
        return
    if lang == "ru":
        a = '<a href="competitors.html">Конкуренты</a>'
        add = a + '\n      <a href="process.html">Как работаем</a>\n      <a href="terms.html">Условия</a>'
    else:
        a = '<a href="competitors.html">Competitors</a>'
        add = a + '\n      <a href="process.html">How we work</a>\n      <a href="terms.html">Terms</a>'
    if a in t:
        path.write_text(t.replace(a, add, 1), encoding="utf-8")


TERMS_RU = (
    card("Что открыто", "<p>Методология 17 блоков, формулы (Леонтьев, SFC, GVAR), протоколы "
         "оценки v4/v5, публичные отчёты и отрицательные результаты. Открытость — основа доверия.</p>", "lime")
    + card("Что защищено", "<p>Данные провайдеров по лицензиям, накопленная PIT-база и винтажи, "
           "калибровки, фирменный стиль и тексты сайта.</p>")
    + card("Условия использования", "<p>Запрещено перепродавать данные и выдавать материалы за свои; "
           "цитирование с указанием источника разрешено; коммерческое использование — по лицензии.</p>")
    + card("Авторское право", "<p>© 2026 AMFE. Права на оформление и тексты защищены; данные — по лицензиям источников.</p>")
    + card("Почему копирование сайта не даёт продукт", "<p>Вёрстку можно скопировать, но не PIT-архивы, "
           "калибровки и протоколы проверки. Ценность — в проверяемости и истории. Каждая страница несёт невидимый маркер.</p>")
    + card("Уровни лицензий", "<p><b>Free</b> — витрина. <b>Research</b> — Client Pack, отчёты. "
           "<b>Commercial</b> — использование в продуктах клиента. <b>Enterprise</b> — API, закрытый контур, SLA.</p>")
    + card("Контакт", '<p><a href="mailto:braimstill@gmail.com">braimstill@gmail.com</a></p>')
)

PROCESS_RU = (
    card("Что уже сделано", "<ul>"
         "<li>Этапы 0–3: контракты, мосты/API, калибровка, интеграция.</li>"
         "<li>Протоколы v4/v5 заморожены; PIT-архив 1990–1996 реконструирован; 87 пар «ряд, дата» сверены.</li>"
         "<li>Client Pack v2, Forecast API v2, FLAKS, Simulator UI — research-прототипы.</li>"
         "<li>C6-гейт: 2/12 прогнозов; ни одна модель не допущена (admission=false).</li>"
         "<li>25 коммерческих офферов; 150 тестов.</li></ul>", "lime")
    + card("Как мы работаем", "<ol>"
           "<li>Протокол до расчёта; предрегистрация.</li>"
           "<li>Отрицательные результаты публикуются.</li>"
           "<li>PIT-корректность и винтажи у каждого числа.</li>"
           "<li>Контролируемое обучение: кандидат → теневой трек → решение.</li>"
           "<li>Независимая V2-проверка.</li>"
           "<li>Воспроизводимость и SHA-256.</li></ol>")
    + card("Что будет дальше", "<ul>"
           "<li>G4: активация предрегистрации + независимая V2.</li>"
           "<li>C6: 12 прогнозов, ≥4 периода → LIMITED_DEPLOYMENT ~2027.</li>"
           "<li>Пилоты, Client Pack под клиента, API.</li>"
           "<li>Цель: повторяемая B2B-модель.</li></ul>")
    + card("Почему это доверие", "<p>Любой может пересчитать прогноз и сверить с журналом. "
           "Мы показываем ограничения и промахи — это и делает результат защитимым.</p>", "amber")
)

TERMS_EN = (
    card("What is open", "<p>Methodology of 17 blocks, formulas (Leontief, SFC, GVAR), "
         "evaluation protocols v4/v5, public reports and negative results.</p>", "lime")
    + card("What is protected", "<p>Licensed provider data, the accumulated PIT base and vintages, "
           "calibrations, brand and site texts.</p>")
    + card("Site terms", "<p>Reselling data or presenting materials as one's own is prohibited; "
           "quoting with attribution is allowed; commercial reuse requires a licence.</p>")
    + card("Copyright", "<p>© 2026 AMFE. Design and text rights reserved; data under source licences.</p>")
    + card("Why copying the site is not the product", "<p>Markup can be copied, but not PIT archives, "
           "calibrations and validation protocols. Each page carries an invisible marker.</p>")
    + card("Licence tiers", "<p><b>Free</b> — showcase. <b>Research</b> — Client Pack. "
           "<b>Commercial</b>. <b>Enterprise</b> — API, private deployment, SLA.</p>")
    + card("Contact", '<p><a href="mailto:braimstill@gmail.com">braimstill@gmail.com</a></p>')
)

PROCESS_EN = (
    card("What is done", "<ul><li>Stages 0–3: contracts, bridges/API, calibration, integration.</li>"
         "<li>Protocols v4/v5 frozen; PIT archive 1990–1996 reconstructed; 87 pairs verified.</li>"
         "<li>Client Pack v2, Forecast API v2, FLAKS, Simulator UI — research prototypes.</li>"
         "<li>C6 gate: 2/12 forecasts; no model admitted (admission=false).</li>"
         "<li>25 commercial offers; 150 tests.</li></ul>", "lime")
    + card("How we work", "<ol><li>Protocol before calculation.</li><li>Negative results published.</li>"
           "<li>PIT correctness and vintages per number.</li><li>Controlled learning: candidate → shadow → decision.</li>"
           "<li>Independent V2 review.</li><li>Reproducibility and SHA-256.</li></ol>")
    + card("What is next", "<ul><li>G4: activation + independent V2.</li>"
           "<li>C6: 12 forecasts → LIMITED_DEPLOYMENT ~2027.</li><li>Pilots and client packs.</li></ul>")
    + card("Why this is trust", "<p>Anyone can recompute and compare with the journal. "
           "We publish limitations and misses.</p>", "amber")
)


def main():
    build("ru", "terms.html", TERMS_RU)
    build("ru", "process.html", PROCESS_RU)
    build("en", "terms.html", TERMS_EN)
    build("en", "process.html", PROCESS_EN)
    for name in ("index.html", "model.html", "forecast.html", "scenarios.html",
                 "data.html", "methodology.html", "docs.html", "status.html",
                 "science.html", "references.html", "commercial.html",
                 "roadmap.html", "competitors.html"):
        p = ROOT / name
        if p.exists():
            patch_nav(p, "ru")
    en_root = ROOT / "en"
    for name in ("index.html", "competitors.html"):
        p = en_root / name
        if p.exists():
            patch_nav(p, "en")
    print("AMFE: built terms/process RU+EN and patched nav")


if __name__ == "__main__":
    main()
