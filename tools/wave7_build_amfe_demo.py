#!/usr/bin/env python3
"""Wave7 AMFE: demo.html (Ormuz economic layer) RU/EN + nav link."""
import importlib.util
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("w5a", BASE / "tools" / "wave5_build_amfe.py")
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)

RU = w.card(
    "Сценарий: блокировка Ормуза — экономический слой AMFE",
    '<p class="lead">Сквозной кейс: военный слой ИВМ → экономика AMFE → рынок DREAM. '
    'Здесь — экономический слой. Все числа — сценарные допущения, не прогноз.</p>', "lime")
RU += w.card("Нефть и фрахт", '<ul>'
             '<li>Brent: базовая <b>$78</b> → стресс <b>$86,2</b> (+10,5%).</li>'
             '<li>Диапазон: <b>$69–112</b> за баррель.</li>'
             '<li>Фрахтовые ставки: <b>×1,9</b>.</li>'
             '<li>Ограничение потока: 35% на 45 дней (вход от ИВМ).</li></ul>')
RU += w.card("Связка и статус",
             '<p class="note">RESEARCH_ONLY. Связка ИВМ → AMFE → DREAM однонаправленная. '
             'admission=false. Полный демо-кейс: '
             '<a href="https://flumos1.github.io/MLO-site/offer/demo.html">ИВМ</a> · '
             'рынок: <a href="https://flumos1.github.io/DREAM-site/demo.html">DREAM</a>.</p>')

EN = w.card("Scenario: Hormuz blockade — AMFE economic layer",
            '<p class="lead">End-to-end case: military IVM → economy AMFE → market DREAM. '
            'This is the economic layer. All numbers are scenario assumptions.</p>', "lime")
EN += w.card("Oil and freight", '<ul>'
             '<li>Brent: base <b>$78</b> → stressed <b>$86.2</b> (+10.5%).</li>'
             '<li>Range: <b>$69–112</b>/bbl.</li><li>Freight: <b>×1.9</b>.</li>'
             '<li>Flow restriction: 35% for 45 days (input from IVM).</li></ul>')
EN += w.card("Link and status",
             '<p class="note">RESEARCH_ONLY. One-way IVM → AMFE → DREAM. admission=false. '
             'Full demo: <a href="https://flumos1.github.io/MLO-site/offer/demo.html">IVM</a> · '
             'market: <a href="https://flumos1.github.io/DREAM-site/demo.html">DREAM</a>.</p>')

w.build("ru", "demo.html", RU)
w.build("en", "demo.html", EN)

# patch nav: add demo after products
ROOT = BASE / "site"
for p in ROOT.rglob("*.html"):
    t = p.read_text(encoding="utf-8")
    if "demo.html" in t:
        continue
    rel = str(p.relative_to(ROOT)).replace("\\", "/")
    anchor = '<a href="../products.html">Products</a>' if rel.startswith("en/") else '<a href="products.html">Продукты</a>'
    label = "Demo case" if rel.startswith("en/") else "Демо-кейс"
    if anchor in t:
        p.write_text(t.replace(anchor, anchor + '\n      <a href="demo.html">' + label + "</a>", 1), encoding="utf-8")
print("AMFE demo built")
