# 260. Security-ревью публикации на GitHub Pages

Дата: 2026-12-02 · Роль: оценка публикации (read-only аудит; `site/` не менялся).
Проверено: локальный `site/**` на HEAD `b3b7876` **и** опубликованный сайт
<https://flumos1.github.io/Word-economic-model-/> (2026-12-02).
Статус продукта: `RESEARCH_ONLY`, `admission=false`; это **не** security-сертификация, не пентест,
не юридическое заключение и не разрешение на внешний пилот.

> Снимок аудита: committed HEAD `b3b7876` и live-страницы на 2026-12-02. В рабочем дереве на момент
> подготовки уже были незакоммиченные изменения `site/**` от дизайн-трека (другой агент); они не
> входят в этот аудит. Перед публикацией/после их коммита и redeploy аудит нужно повторить — выводы
> §3 относятся к текущему live и committed-снимку, а не к будущей версии сайта.

## 0. Вердикт одной строкой

**CONDITIONAL PASS для витрины; FAIL по критерию «на сайте нет внутренних отчётов» — до beta
устранить две находки:** (F1) в публичном `site/docs/129_Схема_v1.1_и_WIOD.md` дважды опубликован
абсолютный локальный путь `C:\Users\Рус\...`; (F2) весь каталог `site/docs/` — **38 внутренних
research-документов**, публично связанных со страницы `docs.html`, индексируемых и содержащих старые
внутренние статусы/планы. Секретов, ключей, паролей, `data/raw` и сырых данных **не найдено**;
HTTPS/HSTS работают. Это находки гигиены публикации, не инцидент компрометации.

## 1. Что и как проверялось

| Проверка | Метод |
|---|---|
| Инвентаризация | рекурсивный список `site/**` (76 файлов, 2 300 568 B): 38 `.md`, 32 `.html`, 2 `.css`, 2 `.pdf`, 1 `.txt`, 1 `.xml`; `.js` нет |
| Секреты/ключи/токены/пароли | regex-скан по 74 текстовым файлам: `api_key`, `secret`, `token`, `password`, `Bearer`, `AKIA`, `ghp_`, `github_pat_`, `sk-…`, `BEGIN … PRIVATE KEY`, `AMFE_API_KEYS`, `.env`, `SMTP`, `App Password` |
| Сырые данные/внутренние пути | `data/raw`, `data/reconstructed`, `C:\`, `/mnt/`, `/home/`, `protocols/`, `build/`, `__pycache__` |
| HTML-поверхность | `<script>`, `<iframe>`, `<form>`, `fetch(`, `XMLHttpRequest`, трекеры (Google/Plausible/Яндекс/Hotjar), внешние `src`/`href` |
| PDF | `pypdf` (текст + метаданные): поиск секретов, путей, email |
| Персональные данные | regex email/телефон; ручная проверка контактов |
| robots/sitemap | содержимое, live HTTP 200, sitemap 34 URL — HEAD-проверка |
| HTTPS/заголовки | `Invoke-WebRequest` main/robots/sitemap/доки; HTTP→HTTPS; HSTS |
| Соответствие live↔repo | SHA-256 `index/status/docs/robots/sitemap` локально и на live; live `docs/129` |
| Публикация | `.github/workflows/pages.yml`: публикуется **весь** `site/**` на push в `main` |

## 2. Результаты по критериям

| # | Критерий | Результат | Доказательство |
|---:|---|---|---|
| 1 | Нет секретов/токенов/паролей/ключей | **PASS** | 0 настоящих совпадений; слово «secrets/tokens» есть только в тексте `site/business/en/security.html:110` («Secrets, tokens, keys, passwords…» — перечень того, что нельзя присылать) |
| 2 | Нет `data/raw` и сырых файлов | **PASS** | ни одного файла `site/**/data/raw*`; live `/data/raw/`, `/.env`, `/build/` → **404**; `data/raw` встречается только в тексте 6 внутренних docs как ссылка на git-ignored каталог |
| 3 | Нет внутренних отчётов | **FAIL** | `site/docs/` — 38 внутренних research-документов (113–157), все 38 связаны из `site/docs.html`; live каждый отдаёт **200 text/markdown** |
| 4 | Нет абсолютных локальных путей | **FAIL** | `site/docs/129_Схема_v1.1_и_WIOD.md:132,210` → `C:\Users\Рус\.dsh\dsh-runtimes\...`; live URL отдаёт **200** и тот же путь (подтверждено 2026-12-02) |
| 5 | Нет PII/телефонов | **PASS с оговоркой** | единственный email — `flumos@gmail.com` (публичный контакт by design, 48 упоминаний в mailto); телефонов, других email, клиентских имён нет |
| 6 | PDF чистые | **PASS** | 2 PDF (`catalog.pdf`, `catalog_en.pdf`, по 5 стр., 639 800/629 462 B): секретов/путей/email не найдено; метаданные: author `python-docx`, producer LibreOffice |
| 7 | Нет JS/форм/трекеров/внешних ресурсов | **PASS** | 0 файлов `.js`; `<script>`/`<iframe>`/`<form>`/`fetch(` в HTML нет; CSS локальный; внешние ссылки — только публичные `github.com`, `flumos1.github.io` и источники данных в docs |
| 8 | robots.txt | **PASS с оговоркой** | `User-agent: * / Allow: / / Sitemap: https://flumos1.github.io/Word-economic-model-/sitemap.xml`; но `Allow: /` + ссылки из `docs.html` означают, что внутренние docs **могут индексироваться** (в sitemap их нет) |
| 9 | sitemap.xml | **PASS** | 34 URL, все live HEAD **200**; `docs/` в sitemap нет; `lastmod` 2026-11-16 — устарел после декабрьских правок, обновить при redeploy |
| 10 | HTTPS/TLS | **PASS** | `http://` → **301** на `https://`; live: `Strict-Transport-Security: max-age=31556952`; `Server: GitHub.com`; cookies не выставляет |
| 11 | Security headers | **PARTIAL** | HSTS есть; `Content-Security-Policy`, `X-Frame-Options`, `Permissions-Policy`, `Referrer-Policy` отсутствуют (GitHub Pages не даёт кастомных заголовков). При статическом сайте без JS/форм риск низкий, но это residual risk |
| 12 | Live соответствует repo | **PASS (снимок 2026-12-02)** | SHA-256 `index.html`, `status.html`, `docs.html`, `robots.txt`, `sitemap.xml` совпадали с локальными (committed HEAD); live `docs/129` совпадал с локальным (значит, утечка реально опубликована). Незакоммиченные правки дизайна в рабочем дереве в снимок не входят — перед redeploy повторить §7 |
| 13 | Публикация только через workflow | **PASS с оговоркой** | `.github/workflows/pages.yml`: push в `main` при изменениях `site/**` → upload **всего** `site/`; проверок на секреты/внутренние docs/пути в workflow нет |

## 3. Находки

### F1 — Абсолютный локальный путь в публичном документе (Medium)

**Где:** `site/docs/129_Схема_v1.1_и_WIOD.md`, строки 132 и 210:
`C:\Users\Рус\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`.
**Live:** `https://flumos1.github.io/Word-economic-model-/docs/129_Схема_v1.1_и_WIOD.md` → HTTP 200,
`text/markdown`, путь виден в теле.
**Влияние:** раскрывает имя пользователя/структуру локального окружения; не секрет и не даёт доступа,
но это лишняя внутренняя информация на публичном сайте. **Владелец:** site design owner + Lead.
**Fix:** удалить строки/заменить на `python` в воспроизводимом примере; пересобрать `site/` из
санитизированного источника; проверить live после redeploy.

### F2 — 38 внутренних research-документов на публичном индексе (High для beta-публикации)

**Где:** `site/docs/*.md` (38 файлов), ссылки — `site/docs.html` (38 ссылок), каждый live-файл
отдаёт 200. Включают внутренние планы/статусы (docs/113–157), упоминания `data/raw`, `.gitignore`,
`build/`, старые оценки P1/P2; сырых рядов и секретов в них нет, но это **внутренние отчёты**, а не
клиентская документация.
**Влияние:** противоречие требованию «на сайте нет внутренних отчётов»; риск путаницы клиента
(старые статусы), раскрытие внутренних деталей/путей; индексируемость усиливает эффект.
**Владелец:** Lead решает, какие docs публичны; site design owner исполняет.
**Fix (любой из):** (a) убрать `site/docs/` и ссылки из `docs.html`; (b) оставить только курируемый
набор публичных docs (методология/кейсы/гайды), а внутренние — вне Pages; (c) если оставлять —
`<meta name="robots" content="noindex">` (для GitHub Pages заголовок `X-Robots-Tag` недоступен), явная
пометка «архив/не актуально» и решение владельца в письменном виде. До beta рекомендую (a/b).

### F3 — Нет кастомных security headers (Low)

HSTS есть; CSP/XFO/Permissions-Policy нет; GitHub Pages не позволяет настраивать заголовки.
**Влияние:** низкое для статического сайта без JS/форм/куки; для API/Simulator это не применимо
(они не на Pages). **Fix:** сохранять статичность; при появлении JS/форм — переезд на хостинг с
заголовками или CSP через meta; перед beta — внешняя проверка.

### F4 — Sitemap/docs устарели (Info)

`lastmod` 2026-11-16; `site/docs` не в sitemap, но linked. **Fix:** обновить sitemap при redeploy,
решить судьбу docs (F2), затем перегенерировать.

### F5 — Публичный repo и контакт (Info)

Репозиторий публичный и связан со страницы `status.html`; email `flumos@gmail.com` публичен by design.
**Fix:** не коммитить секреты/клиентские данные; включить GitHub secret scanning; считать всё
опубликованное постоянным.

## 4. Что НЕ проверялось (границы аудита)

- GitHub-аккаунт/организация: 2FA, права, история секретов в git, branch protection — владелец.
- Сама инфраструктура GitHub Pages/TLS-цепочка/логи CDN, DDoS — провайдер; проверен только факт
  HTTPS/HSTS и 301.
- Пентест, XSS/CSRF (форм/скриптов нет), нагрузка — не проводились.
- Юридическая квалификация DPA/NDA/лицензий; privacy/GDPR — Human Counsel.
- Полнота DPA/NDA, подпись, клиентские данные — отдельный процесс; на сайте их нет by design.
- Фактическая индексация поисковиками (robots не гарантирует отсутствие в индексе; нужен noindex).

## 5. Рекомендации до beta (с владельцами)

| # | Действие | Владелец | Критерий приёмки |
|---:|---|---|---|
| 1 | Убрать `C:\Users\Рус\...` из `site/docs/129` (и проверить остальные docs на абсолютные пути) | site design owner | скан `C:\` по `site/**` = 0; live docs/129 без пути |
| 2 | Решить судьбу `site/docs/**`: убрать/сократить/пометить noindex; убрать ссылки из docs.html | Lead (решение) + site design owner | `site/docs` либо отсутствует, либо только одобренный список; live-проверка 200/404 |
| 3 | Пересобрать site из санитизированных источников, redeploy Pages | site design owner + Lead | live-хеши новых страниц; docs fix; sitemap обновлён |
| 4 | Добавить в Pages workflow/CI шаг «security scan сайта»: секреты, `data/raw`, `C:\`, `.env`, внутренние docs, абсолютные пути | Lead/CI | CI падает на регрессе; лог скана в artifacts |
| 5 | Включить GitHub secret scanning/2FA; не коммитить клиентские данные | Lead + владелец | настройки GitHub подтверждены |
| 6 | Повторить этот аудит после fix и приложить к внешнему аудиту (docs/258) | Lead + внешний аудитор | новый отчёт docs/260 v2: 0 findings F1/F2 |

## 6. Риски публикации (ссылка на реестр)

Полный реестр рисков beta — [docs/258](258_Beta_чеклист_внешнего_аудита.md) §5 (13 рисков:
качество данных, PIT, лицензии/DPA, claims, public hosting, TLS/secrets, SLA, C6, PDF, репо,
key-person). Для этой публикации критичны R6 (утечка внутренних материалов/путей) и R12 (repo
public), mitigation — §5 выше.

## 7. Воспроизводимость аудита

```powershell
# 1) инвентаризация
Get-ChildItem site -Recurse -File | Measure-Object Length -Sum
Get-ChildItem site -Recurse -File | Group-Object Extension | Select-Object Count,Name

# 2) скан секретов/путей (пример; полный список — §1)
$files = Get-ChildItem site -Recurse -File | Where-Object { $_.Extension -match '^\.(html|htm|md|txt|json|xml|js|css|svg|yml|yaml)$' }
$files | Select-String -Pattern 'api[_-]?key|secret|token|password|Bearer|AKIA|ghp_|BEGIN .*PRIVATE KEY|\.env|data/raw|C:\\'
$files | Select-String -Pattern 'https?://[^"'') ]+' -AllMatches   # внешние ссылки

# 3) PDF
python -c "import pypdf; from pathlib import Path; [print(p, len(pypdf.PdfReader(str(p)).pages)) for p in Path('site').rglob('*.pdf')]"

# 4) live/robots/sitemap
Invoke-WebRequest 'https://flumos1.github.io/Word-economic-model-/' -UseBasicParsing
Invoke-WebRequest 'https://flumos1.github.io/Word-economic-model-/robots.txt' -UseBasicParsing
Invoke-WebRequest 'https://flumos1.github.io/Word-economic-model-/sitemap.xml' -UseBasicParsing
Invoke-WebRequest 'https://flumos1.github.io/Word-economic-model-/docs/129_Схема_v1.1_и_WIOD.md' -UseBasicParsing

# 5) live↔repo
Get-FileHash site\index.html,site\status.html,site\docs.html,site\robots.txt,site\sitemap.xml -Algorithm SHA256
```

Проверки §2 воспроизводимы на HEAD `b3b7876`; live-проверки — на 2026-12-02. После redeploy
повторить; старые результаты не переносить автоматически.

## 8. Ссылки

- Пакет внешнего аудита: [docs/258](258_Beta_чеклист_внешнего_аудита.md).
- Клиентский гайд: [docs/259](259_Клиентский_гайд_beta.md).
- M1 статус и блокеры: [docs/256](256_M1_финальный_статус.md).
- Безопасность/деплой API и Simulator: [docs/242](242_Security_и_деплой_runbook.md).
- Решения владельца по хостингу/юридике/пилотам: [docs/199](199_Где_мы_и_что_дальше.md) §16,
  [SENT](../outreach/pilot_2026-12-02/SENT_2026-12-02.md).
- Workflow публикации: [`.github/workflows/pages.yml`](../.github/workflows/pages.yml).

## Устранение находок (2026-12-02)

После аудита находки F1/F2 устранены в генераторе сайта (`tools/site_build.py`), сайт пересобран
и переопубликован (Pages workflow `bf37f36`, success).

| Находка | Действие | Проверка |
|---|---|---|
| **F1** абсолютный путь `C:\Users\...` в опубликованном документе | внутренние доки больше не публикуются; добавлен fail-closed `sanitise_published()` с маркерами `C:\Users`, `C:/Users`, `G:\`, `G:/` | скан всех 19 файлов `site/**` → **0 совпадений**; тест `test_published_site_carries_no_local_paths` |
| **F2** 38 внутренних research-документов в `site/docs/` | копирование `DOC_FILES` удалено; `docs.html` (RU/EN) переписан на публичные страницы; файлы удалены из git; sitemap без них | live `docs/129_Схема_v1.1_и_WIOD.md` → **404**; `docs.html` содержит **0** ссылок на внутренние `.md` |
| **F3** нет CSP/X-Frame-Options | без изменений: GitHub Pages не отдаёт кастомные заголовки; сайт статический, без JS и форм — residual **Low** | — |
| **F4** устаревший `lastmod` в sitemap | sitemap пересобирается генератором при каждом релизе (`lastmod` = дата сборки) | sitemap 34 URL, все 200 |

Публичная поверхность уменьшилась с 57 файлов (807 KB) до **19 файлов (166 KB)**; ссылки
перепроверены: **540 относительных, 0 битых**; тесты сайта 61 OK; регрессия **166/166**.

Вывод: **условный PASS снят по F1/F2**; для beta остаются F3 (Low, ограничение платформы),
подписанные DPA/NDA и live-деплой API.
