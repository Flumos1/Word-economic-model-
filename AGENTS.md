# AMFE — вход для агентов

Этот файл читают Codex и OpenCode, `CLAUDE.md` в корне ведёт сюда же для Claude Code. Отвечайте и пишите документы по-русски.

## Где работать

- Рабочая копия — только `H:\Мировая экономика модель` (ветка `main`, remote `Flumos1/Word-economic-model-`). Папки с тем же именем на `F:` и `G:` — устаревшие копии (последние коммиты 14.11 и 10.12.2026). Не правьте их и не сверяйтесь с ними.
- Начните с [START_HERE.md](START_HERE.md): запуск, проверки и очередь задач. Общая карта проектов — [ECOSYSTEM.md](../Методика%20Ланчестера%20военной%20мощи/ECOSYSTEM.md).
- Роли и постоянная память агентов — [agents/README.md](agents/README.md).
- Статус проекта: `RESEARCH_ONLY`, `admission=false`. Ни один результат не выдавайте за допущенный прогноз.

## Параллельная работа

С этими папками одновременно работают Claude Code, Codex и OpenCode.

1. Перед началом выполните `git status`. Незакоммиченные файлы, которые вы не меняли, принадлежат другому агенту: не правьте, не откатывайте и не форматируйте их.
2. Коммитьте только свои файлы, явно перечисляя пути (`git commit -- <пути>`). Не используйте `git add -A`, `git stash`, `git reset`, `git checkout -- .`.
3. Если нужный файл уже изменён другим агентом, остановитесь и сообщите владельцу.

## Источники данных и лицензии

- Каталог источников — [protocols/source_registry.json](protocols/source_registry.json). Журнал условий для оценки прогнозов — [protocols/licence_register.json](protocols/licence_register.json), политика — [docs/253](docs/253_License_free_data_policy.md).
- Общий реестр Kaggle для AMFE, ИВМ и DREAM ведётся здесь: [protocols/kaggle_registry.json](protocols/kaggle_registry.json), проверка `python -X utf8 -I tools/validate_kaggle_registry.py`. Метка CC0 на Kaggle, присвоенная загрузчиком, не делает данные свободными: решает условие первоисточника.
- Тесты `tests/test_source_registry.py` и `tests/test_source_verification.py` фиксируют состав реестра. При добавлении источника обновите числа в них в том же коммите.
