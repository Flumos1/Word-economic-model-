#!/usr/bin/env python3
"""Wave9 AMFE: commercial pilot pack — printable HTML."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "site" / "pilot" / "index.html"
F = BASE / "build" / "product" / "forecast_latest.json"
d = json.loads(F.read_text(encoding="utf-8")) if F.exists() else {}
q = d.get("quantiles_5_to_95_step_5") or []
c4 = d.get("c4_status", {}) or {}
c6 = d.get("c6_status", {}) or {}
point = round(d.get("point", 0), 2) if d.get("point") else "—"
q5 = round(q[0], 2) if q else "—"
q95 = round(q[-1], 2) if q else "—"
c4ok = "PASS" if c4.get("pass") else "FAIL (честно опубликован)"
c6n = c6.get("n_resolved", 0)
c6min = c6.get("min_forecasts", 12)


def ru(x):
    return str(x).replace(".", ",")


HTML = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AMFE — коммерческий пакет для пилота</title>
<style>
 :root{{--ink:#111;--muted:#555;--line:#ccc;--accent:#0b7f6b;--bg:#fff;--panel:#f2f7f5}}
 *{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font-family:Georgia,serif;line-height:1.55}}
 .page{{max-width:820px;margin:0 auto;padding:40px 44px}}
 h1{{font-size:25px;margin:0 0 4px}} h2{{font-size:16px;margin:24px 0 8px;padding-bottom:4px;border-bottom:1px solid var(--line);color:var(--accent);text-transform:uppercase;letter-spacing:.06em}}
 .kicker{{font:600 11px/1 ui-monospace,monospace;letter-spacing:.2em;color:var(--accent);text-transform:uppercase}}
 .lead{{font-size:15px;color:var(--muted)}}
 table{{width:100%;border-collapse:collapse;margin:8px 0 14px;font-family:ui-monospace,monospace;font-size:13px}}
 td,th{{border:1px solid var(--line);padding:6px 8px;text-align:left}} th{{background:var(--panel)}}
 .grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
 .box{{border:1px solid var(--line);padding:12px;border-radius:4px;background:var(--panel)}}
 .note{{font-size:12px;color:var(--muted)}} .stamp{{border:1px solid #b3382a;color:#b3382a;padding:6px 10px;font:600 10px/1.3 ui-monospace,monospace;display:inline-block;letter-spacing:.12em}}
 footer{{margin-top:28px;padding-top:12px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}}
 .btn{{display:inline-block;background:var(--accent);color:#fff;padding:8px 14px;border-radius:4px;text-decoration:none;font-family:ui-monospace,monospace;font-size:13px}}
 @media print{{.page{{max-width:none;padding:0}} .no-print{{display:none}}}}
</style></head><body><div class="page">
<div class="kicker">AMFE · исследовательская модель мировой экономики · RESEARCH_ONLY</div>
<h1>Макроэкономика с интервалами и проверкой — пакет для пилота</h1>
<p class="lead">Что покупаете, как это работает, доказательства и цена. Не инвестиционная рекомендация.</p>
<p><span class="stamp">CANDIDATE / RESEARCH_ONLY · admission=false</span></p>

<h2>1. Что вы покупаете</h2>
<p>Не «прогноз одной цифрой», а <b>диапазон при явных допущениях</b>: точка, 19 квантилей, источники, PIT-винтажи и публикация промахов. Для комитета, регулятора, риск-менеджмента.</p>
<div class="grid">
 <div class="box"><b>Диапазон</b><br><span class="note">квантили вместо точки</span></div>
 <div class="box"><b>PIT</b><br><span class="note">данные на дату, без утечки будущего</span></div>
 <div class="box"><b>Протокол до расчёта</b><br><span class="note">предрегистрация, C1–C6</span></div>
 <div class="box"><b>Воспроизводимость</b><br><span class="note">SHA-256, Client Pack</span></div>
</div>

<h2>2. Демонстрация: прогноз инфляции CPI (T1)</h2>
<table>
 <tr><th>Показатель</th><th>Значение</th></tr>
 <tr><td>Точка</td><td>{ru(point)}% (год к году)</td></tr>
 <tr><td>90% диапазон</td><td>{ru(q5)}–{ru(q95)}%</td></tr>
 <tr><td>Статус</td><td>{d.get('status','—')} (не допущен)</td></tr>
 <tr><td>C4 (рецессии), W1_EXT</td><td>{c4ok}</td></tr>
 <tr><td>C6 (forward-гейт)</td><td>{c6n}/{c6min} прогнозов</td></tr>
</table>
<p class="note">Показываем и провал C4 — это и есть доверие. Ни одна модель не допущена.</p>

<h2>3. Демонстрация: сквозной сценарий «Ормуз» (AMFE слой)</h2>
<table>
 <tr><th>Показатель</th><th>Значение</th></tr>
 <tr><td>Нефть Brent</td><td>$78 → $86,2 (+10,5%), диапазон $69–112</td></tr>
 <tr><td>Фрахт</td><td>×1,9</td></tr>
 <tr><td>MRIO / цепочки</td><td>сценарий по отраслям (research)</td></tr>
</table>
<p class="note">Вход от ИВМ (военный слой), выход в DREAM (рынок).</p>

<h2>4. Цена и лицензии</h2>
<table>
 <tr><th>Уровень</th><th>Кому</th><th>Цена (гипотеза)</th></tr>
 <tr><td>Free</td><td>витрина</td><td>$0</td></tr>
 <tr><td>Research / Client Pack</td><td>фонды, банки</td><td>$7,5–25 тыс.</td></tr>
 <tr><td>Commercial</td><td>банки, корпорации</td><td>$25–80 тыс./год (API)</td></tr>
 <tr><td>Enterprise</td><td>госструктуры, ЦБ</td><td>по договору</td></tr>
</table>

<h2>5. Как мы работаем</h2>
<p>Протокол до расчёта · публикация промахов · PIT-корректность · контролируемое обучение ·
независимая V2 · воспроизводимость.</p>

<h2>6. Следующий шаг</h2>
<p>Пилот: 2–3 страны/показателя, Client Pack с методикой и ограничениями, обратная связь.</p>
<p><a class="btn no-print" href="mailto:braimstill@gmail.com?subject=Пилот AMFE">Написать: braimstill@gmail.com</a></p>

<footer>© 2026 AMFE · Права на оформление и тексты защищены · RESEARCH_ONLY, admission=false.
Онлайн: flumos1.github.io/Word-economic-model-/ · Прогноз — CANDIDATE, не прогноз-гарантия.</footer>
</div></body></html>
"""
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HTML, encoding="utf-8")
print("AMFE pilot pack:", OUT)
