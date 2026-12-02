# 258. Beta 2.0: пакет для внешнего аудита M2

Дата: 2026-12-02 · HEAD на момент подготовки: `b3b7876` · Роль: подготовка аудит-пакета (не сам аудит).
Статус продукта: **RESEARCH_ONLY · admission=false · C6 = 0/12 прогнозов (1/4 периода)**.
Этот документ помогает внешнему проверяющему воспроизвести факты и отделить доказательства от
обещаний; **аудиторское заключение пишет независимый человек/организация, а не этот файл**.

Контекст решений владельца (2026-12-02): хостинг GitHub Pages разрешён и работает
(<https://flumos1.github.io/Word-economic-model-/>); юридика разрешена (NDA/DPA-драфты можно
применять, подписание — человек); два пилотных предложения отправлены 2026-12-02 на
`braimstill@gmail.com` и `sveetulia1@gmail.com` ([SENT](../outreach/pilot_2026-12-02/SENT_2026-12-02.md)).
Это **не** сделка, не выручка и не клиентский пилот; ответы и переговоры ведёт человек.
Связанные документы: [docs/256](256_M1_финальный_статус.md) (M1-готовность),
[docs/199](199_Где_мы_и_что_дальше.md) §16 (решения 2026-12-02),
[docs/245](245_Ревизия_M1_GO_NO_GO.md) (CONDITIONAL GO к **подготовке** beta).

## 1. Что именно должен проверить аудитор

M2 — это **beta-подготовка**, а не выпуск beta и не допуск модели. Аудит должен ответить на пять
вопросов:

1. **Продукт воспроизводим и честен?** Client Pack v2, PDF, методология, SHA-256, отсутствие
   `admission=true`/сырых внешних данных.
2. **Данные и scorecard не выдают желаемое за действительное?** 10/17 VERIFIED, 7/17 UNVERIFIED,
   3/26 scorable, 313 PIT-точек; PIT-гейты и ограничения соблюдены.
3. **Simulator и API показывают только то, что обещают?** 6 сценариев, `RESEARCH_ONLY`, нет
   production-деплоя, SLA не договорной.
4. **Юридика/лицензии/безопасность не создают блокеров?** лицензии, NDA/DPA, публичный хостинг,
   перечень того, что нельзя заявлять.
5. **Что осталось до beta и кто владелец?** Открытые блокеры, риски, критерии выхода.

Границы аудита:

- проверяются **committed** документы/артефакты и сборка, которую можно воспроизвести локально;
  `build/` в git не входит — аудитор получает артефакт от Lead вместе с хешами;
- сырые третьи данные (`data/raw/`) в репозиторий не входят и аудитору не передаются;
- `site/docs/` — публичные исследовательские материалы; их наличие/содержание проверяется отдельно
  в [docs/260](260_Pages_security_review.md);
- аудит **не** является допуском модели, не присваивает `ACTIVE`/`LIMITED_DEPLOYMENT` и не заменяет
  человеческую подпись или юридическое заключение.

## 2. Где взять артефакты

| Артефакт | Путь | Что ожидать |
|---|---|---|
| Client Pack v2 (пример M1) | `build/m1_release/client_pack/` | 11 файлов: 7 детерминированных + 3 PDF + README; см. §3 |
| Манифест и хеши | `build/m1_release/client_pack/07_Reproducibility.json` | `document_digest = 82ef78b2a02de95e…`; 7 SHA-256; 3 PDF с SHA/страницами |
| README пакета | `build/m1_release/client_pack/README.md` | состав, статусы, ограничения, команда сборки |
| M1 финальный статус | [docs/256](256_M1_финальный_статус.md) | 165/165, `failed=[]`, scorecard 3/313, 10/17 |
| Единая приёмка | [docs/237](237_Единая_приёмка_M1.md) | `python tools/m1_demo_bundle.py --run` → `failed=[]` |
| Client Pack v2 | [docs/171](171_Client_Pack_v2.md), [docs/230](230_M1_ClientPack_Simulator_readiness.md) | 9 модулей, bridge `PARTIAL_INPUTS`, blocks 15/17 |
| Методология/источники | `05_Methodology_and_Sources.docx`/`.pdf` в пакете; [docs/205](205_Верификация_источников.md) | 10/17 VERIFIED, 7 UNVERIFIED не цитируются |
| Scorecard | [protocols/external_forecast_scorecard.json](../protocols/external_forecast_scorecard.json), [docs/174](174_Внешние_прогнозы_scorecard.md) | `status=OK`, 3 источника, 313 PIT-точек, 838 eligible |
| Scorecard: третий источник | [docs/254](254_PIT_кандидат_NYFed_SMP.md) (Livingston) | 32 точки, strict post-2004; ограничения §9 |
| Simulator | [docs/231](231_Simulator_демо_сценарий.md), [docs/235](235_Simulator_live_smoke.md) | 6 сценариев, 30 минут, CSP/no-store, без деплоя |
| API/SLA | [docs/226](226_API_SLA_метрики.md), [docs/233](233_Prometheus_метрики_и_алерты.md) | health/metrics/SLA; `contractual=false`; Prometheus in-process |
| Security/deploy | [docs/242](242_Security_и_деплой_runbook.md) | 3 блокера; 15/15 чек-лист не подтверждён |
| Pages security | [docs/260](260_Pages_security_review.md) | условный вердикт; 2 находки до beta |
| Клиентская инструкция | [docs/259](259_Клиентский_гайд_beta.md) | как читать отчёт и что нельзя заявлять |
| Актуальный статус | [docs/199](199_Где_мы_и_что_дальше.md) §16 | решения владельца 2026-12-02 |

## 3. Чек-лист аудитора (20 пунктов)

Формат: **проверка → как проверить → ожидаемый ответ → артефакт**. Пункты 1–8 — продукт и
воспроизводимость, 9–13 — данные/scorecard, 14–16 — Simulator/API/демо, 17–20 — юридика,
безопасность, claims и приёмка.

| # | Проверка | Как проверить | Ожидаемый ответ | Артефакт |
|---:|---|---|---|---|
| 1 | Репозиторий и коммит зафиксированы | `git rev-parse HEAD`; `git status --porcelain` | HEAD на момент аудита записан; незакоммиченных изменений кода нет (кроме явно перечисленных build/артефактов) | git, docs/256 |
| 2 | Нет сырых третьих данных в git | `git ls-files | Select-String 'data/raw|data/reconstructed'`; `.gitignore` | пусто; `data/raw`, `data/reconstructed`, `build/` — git-ignored | `.gitignore`; docs/233 §5 |
| 3 | Client Pack собран и полон | список файлов `build/m1_release/client_pack/` | 11 файлов; README + 01–07 + 3 PDF; `status=RESEARCH_ONLY` | README пакета |
| 4 | Детерминированные артефакты совпадают с манифестом | SHA-256 каждого файла из `deterministic_artifacts` | 7/7 совпадают; `document_digest = 82ef78b2…` | `07_Reproducibility.json` |
| 5 | PDF учтены честно | `non_deterministic_artifacts` | 3 PDF: Executive 7 стр., Methodology 3 стр., Licence 3 стр.; SHA/размер записаны отдельно, не входят в deterministic | `07_Reproducibility.json`; docs/230 |
| 6 | Нет claims о допуске | поиск по пакету: `admission`, `ACTIVE`, `LIMITED_DEPLOYMENT`, `CANDIDATE` | `admission=false`, `status=RESEARCH_ONLY`, кандидат `CANDIDATE`; C4 FAIL, C6=NO_RESOLVED | README; 04_Machine_Readable.json; docs/256 §5 |
| 7 | Ключевые числа совпадают с источником | T1 CPI: точка 3,6257; 5–95% 2,4579–4,7971; начало 2026-11, h=1 | совпадает с `build/product/forecast_latest.json` (SHA `88a303cb…` в манифесте) | README пакета; `07_Reproducibility.json` |
| 8 | Bridge честно помечен | поиск `PARTIAL_INPUTS`, `BLOCKED_INPUT` | 2 из 3 сценариев (`base`, `inflation_plus_1pp`); рост `BLOCKED_INPUT`, числа не публикуются; синтетика T2/T3 не подставляется | `04_Machine_Readable.json`; docs/234 |
| 9 | Блоки 15/17 не выдаются за калибровку | статус блока/`NOT_CALIBRATED` в пакете | 2 блока (institutions/technology), assumption-based; числа — сценарные модификаторы, не прогноз | README, §«Блоки 15/17»; docs/248 |
| 10 | Источники: 10/17 VERIFIED | `python tools/source_verification.py --check` | `OK: 17 источников, VERIFIED 10, нарушений нет`; VERIFIED: BLS, EIA, EIA_STEO, EUROSTAT, FRED_ALFRED, JODI_OIL, OECD_ICIO, UN_COMTRADE, USDA_PSD, WORLD_BANK | docs/205 §2; `protocols/source_registry.json` |
| 11 | 7 UNVERIFIED не цитируются как наблюдения | список UNVERIFIED в docs/205 | FAO_FAOSTAT, ICE_NYMEX_SETTLEMENTS, IEA, KPLER, OPEC, USDA_FAS_EXPORT_SALES, VORTEXA — только каталог/блокер, не числа | docs/205 §2; docs/238 |
| 12 | Платные лицензии не используются | поиск в docs/238/251–253 | ICE/NYMEX, IEA, Kpler, Vortexa не приобретаются; замены — открытые EIA/JODI/STEO/World Bank, и это **замена среза**, не «полный FAS/IEA» | docs/238; docs/251; docs/252; docs/253 |
| 13 | Scorecard: 3/26 scorable, 313 точек | `python tools/external_forecast_scorecard.py --check` | `status=OK`, 3 источника: SPF 233 + NY Fed 48 + Livingston 32 = 313; W1/W2; нет admission | `protocols/external_forecast_scorecard.json`; docs/174 |
| 14 | Scorecard не завышает выводы | прочитать docs/174 §7/§9 (CRPS/Brier) | CRPS/Brier `NOT_AVAILABLE` (нет плотности/вероятности); origins перекрываются, значимость не считается; status OK — критерий данных, не допуск | docs/174; docs/256 §2 |
| 15 | Simulator: 6 сценариев | `python tools/simulator_demo.py --check`; `--run` | `status=OK`, steps=6, сценарии `hormuz_base`, `hormuz_stress`, `gas_shock`, `geopolitics`, `institutions`, `technology`; каждый `RESEARCH_ONLY` + digest | docs/231; docs/235 |
| 16 | Демо 30 минут и API | README/демо-скрипт; `--runbook` | 6 шагов по 0–30 мин; API health/metrics/SLA — публичные, SLA `contractual=false`; production-деплой **не** заявляется | docs/231; docs/226; docs/233 |
| 17 | Юридика и лицензии | docs/256 §4; docs/242; лицензионный реестр | NDA/DPA — **драфты**, не подписаны; юридика владельцем разрешена, подпись — человек; ни один клиентский документ не подписан | docs/256 §4; docs/242; docs/227 |
| 18 | Security/пилоты: что нельзя заявлять | docs/256 §5; docs/259 | нет TLS/reverse proxy/secret-store/DPA/live-деплоя; 2 письма отправлены, но **0 ответов/сделок/платящих**; пилот не начат | SENT; docs/256 §4–5 |
| 19 | Pages: утечки/robots/sitemap | docs/260; аудит `site/**` | секретов/сырых данных нет; **найдены**: абсолютный путь `C:\Users\Рус\…` в `site/docs/129…` и 38 внутренних docs в публичном каталоге; robots Allow/ sitemap 34 URL — 200; вердикт условный до фикса | docs/260 |
| 20 | Регрессия и CI | `python tools/regression_report.py`; GitHub Actions | 165/165, 1 документированный skip; оба push-workflow success; `m1_demo_bundle --run` → `failed=[]` | docs/256 §2; CI |

## 4. Чего аудитор НЕ должен принимать на веру

| Утверждение | Почему нельзя принимать | Что проверять |
|---|---|---|
| «Модель точная / прогноз сбылся» | C4 FAIL, C6=0/12, `admission=false`; нет admitted-модели | docs/256 §5; scorecard — диагностика |
| «Интервал 2,46–4,80 — это 95% доверительный интервал» | это квантильная полоса выхода модели при объявленных допущениях, не гарантия и не калиброванный CI | README пакета; docs/259 |
| «Bridge — прогноз мира» | `PARTIAL_INPUTS`, 2 из 3 сценариев, reduction-form сравнительная статика | docs/234; README |
| «SLA 99%» | `/v1/sla` — `contractual=false`, метрики in-process | docs/226; docs/233 |
| «Сервис задеплоен» | production deployment NOT TESTED; Pages — только статический сайт, не API/Simulator | docs/242; docs/260 |
| «Есть клиент/платящий пилот» | письма отправлены 02.12, ответов/договоров нет; 0 платящих | SENT; docs/256 §4 |
| «Все источники VERIFIED» | 10/17; 7 UNVERIFIED не цитируются | docs/205 |
| «FAS/IEA заменены полностью» | заменён только перечисленный срез; Comtrade-месяц не FAS-неделя, JODI/STEO — не IEA OMR/WEO | docs/243/244/251/252 |
| «Внешний аудит пройден» | этот пакет — подготовка; заключение даёт независимый аудитор | §0; docs/245 |

## 5. Реестр рисков beta (13 рисков)

Владельцы: **Lead**, **человек-владелец**, **Human Counsel**, **внешний аудитор**, **infra/security
(человек)**, **site design owner**, **data/PIT**, **evaluation-harness**, **commercial/Lead**.

| # | Риск | Вероятность/влияние | Mitigation | Владелец | Статус |
|---:|---|---|---|---|---|
| R1 | 7/17 источников UNVERIFIED; их числа случайно попадут в отчёт/маркетинг | средняя / высокое | публиковать только VERIFIED; docket-проверка `source_verification.py --check`; разделять «каталог» и «наблюдения» | data/PIT + Lead | контроль есть |
| R2 | Нет PIT-винтажей/истории для части данных; «реконструкция» выдаётся за real-time | средняя / высокое | PIT-гейты, `RECONSTRUCTED_NOT_REAL_TIME`, `LIVINGSTON_BASE_VALUE_CAVEAT`; явные exclusion-счётчики | evaluation-harness | контроль есть |
| R3 | Лицензионное нарушение (платные/restricted источники, перепродажа) | низкая / высокое | правило владельца «только открытые S1–S3»; licence register; замены docs/251–253; audit trail | Human Counsel + Lead | контроль есть |
| R4 | Нет подписанных DPA/NDA; передача клиентских данных | средняя / высокое | не принимать клиентские данные до подписи; DPA/NDA — Human Counsel; обезличивание | Human Counsel + человек | **открыт** |
| R5 | Необеспеченные claims (точность/допуск/ROI/SLA) в продажах/сайте | средняя / высокое | дисклеймеры в пакете/офферах/сайте; чек-лист docs/256 §5; ревью каждого материала человеком | Lead + commercial | контроль есть |
| R6 | Утечка внутренних материалов/абсолютных путей на публичном Pages | **высокая / среднее** | docs/260: удалить/санитизировать `site/docs/129`, решить судьбу `site/docs/**`, добавить CI-сканер секретов/путей | site design owner + Lead | **найдено, не исправлено** |
| R7 | Нет TLS/reverse proxy/secret-store/WAF для API/Simulator | высокая / высокое | не публиковать 8080/8090; TLS-прокси, secret manager, WAF; чек-лист docs/242 15/15 | infra/security (человек) + Lead | **открыт** |
| R8 | Нет live-деплоя/staging, инцидент-плана, backup/RTO | высокая / высокое | staging + smoke; rollback/backup; on-call/Alertmanager | infra (человек) + Lead | **открыт** |
| R9 | Нет SLA/поддержки; клиент ожидает гарантированный ответ | средняя / среднее | явно «beta, без SLA»; support-канал — email; не обещать сроки | Lead + ops | контроль есть (в текстах) |
| R10 | C6 не успевает (0/12, 1/4; календарь) | высокая / высокое для admission | не ускорять; beta продаётся как RESEARCH_ONLY; gate ~2027-05 | evaluation-harness + Lead | принят как ограничение |
| R11 | PDF/Office-сборка недетерминирована; отсутствие LibreOffice ломает приёмку | средняя / среднее | фиксировать PDF SHA/страницы; в CI образ с LibreOffice или SKIP-семантика; `--no-pdf` для быстрой проверки | Lead + CI | частично |
| R12 | Repo public; код/доки/история доступны навсегда | высокая / среднее (IP/репутация) | не коммитить секреты/данные; secret scanning; считать всё публичным | Lead + infra | контроль есть |
| R13 | Один/два человека, много параллельных треков; перегрузка/ошибки | средняя / высокое | приоритеты 2–3 трека; freeze scope; внешний аудитор/консультант | человек-владелец + Lead | контроль есть |

## 6. Что осталось до beta (критерии выхода)

**Не блокеры аудита, а условия beta-релиза:**

1. **Внешний human-аудит** этого пакета: заключение независимого аудитора, не LLM-ревью; устранить
   findings (в т.ч. docs/260).
2. **Security/legal:** TLS/reverse proxy/WAF, secret-store/ротация, подписанные DPA/NDA,
   staging/live smoke по docs/242 (15/15) — сейчас 0/3 и 0/15.
3. **Платящий пилот/клиент:** 2 отправленных предложения (02.12) — только начало; нужны ответы,
   discovery, NDA/DPA, подписанный scope; 0 платящих.
4. **Beta-договор, 2 кейса, SLA-черновик:** не готовы; есть 1 демо-кейс (docs/247) и
   недоговорной SLA-заготовка.
5. **C6 ≥8/12 и 3/4 периода** — календарь, не ускоряется; сейчас 0/12, 1/4.
6. **Scorecard/источники** — 3/26 и 10/17 уже выполнены как M2-критерии данных; 7 UNVERIFIED
   остаются ограничением, не блокером аудита.
7. **Pages fixes:** убрать абсолютный путь, решить/закрыть `site/docs/**`, повторить аудит
   (docs/260) после redeploy.
8. **Технический:** 165/165 и зелёный CI сохранить; PDF-сборку сделать воспроизводимой в CI
   (LibreOffice или SKIP).

**Вердикт-рамка для аудитора:** допускается «beta-подготовка подтверждена с замечаниями» (если
пункты 1–8 — план с владельцами), но **не** «beta готова к внешнему пилоту» и **не** «модель
допущена». Решение о beta принимает человек.

## 7. Как аудитору оформить результат

1. Зафиксировать HEAD, дату, окружение, список проверенных артефактов и хешей.
2. Пройти §3; для каждого пункта — PASS / PARTIAL / FAIL + доказательство (файл/строка/команда).
3. Проверить §4: нет ли запрещённых claims в пакете, сайте, офферах.
4. Сформулировать findings с severity (blocker/high/medium/low) и владельцем.
5. Дать вердикт: **GO к beta-подготовке / CONDITIONAL GO / NO-GO**; отдельно — «можно ли начинать
   внешний пилот» (сейчас нет: security/legal/live-деплой не закрыты).
6. Не менять frozen-протоколы, реестр лицензий и прошлые отчёты; не публиковать сырые данные.

## 8. Ссылки

- M1 финал: [docs/256](256_M1_финальный_статус.md); текущий статус/решения: [docs/199](199_Где_мы_и_что_дальше.md) §16.
- M1-приёмка: [docs/237](237_Единая_приёмка_M1.md); Client Pack: [docs/171](171_Client_Pack_v2.md), [docs/230](230_M1_ClientPack_Simulator_readiness.md).
- Bridge: [docs/234](234_Мост_PARTIAL_INPUTS_решение.md); блоки: [docs/248](248_WGI_калибровка_блока15.md).
- Источники: [docs/205](205_Верификация_источников.md), [docs/238](238_Карта_источников_без_лицензий.md), [docs/251](251_Замена_ценовых_лицензионных_источников.md)–[docs/253](253_Замена_лицензионных_источников.md).
- Scorecard: [docs/174](174_Внешние_прогнозы_scorecard.md), [docs/254](254_PIT_кандидат_NYFed_SMP.md), `protocols/external_forecast_scorecard.json`.
- Simulator/API: [docs/231](231_Simulator_демо_сценарий.md), [docs/235](235_Simulator_live_smoke.md), [docs/226](226_API_SLA_метрики.md), [docs/233](233_Prometheus_метрики_и_алерты.md).
- Безопасность/Pages: [docs/242](242_Security_и_деплой_runbook.md), [docs/260](260_Pages_security_review.md).
- Клиенту: [docs/259](259_Клиентский_гайд_beta.md); решения и отправка: [SENT](../outreach/pilot_2026-12-02/SENT_2026-12-02.md).
