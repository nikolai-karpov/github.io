# Assets Manifest — Портфолио IT (комплект 2026-11-06)

Назначение: реестр всех медиа-ресурсов собранного комплекта — путь, происхождение, стадия/ограничения, лицензия. Документационный слой; машиночитаемый источник истины — `assets/resources.json` (в нём же SHA-256 каждого файла: `images.<key>.sha256`, `font.sha256`). Хэши здесь не дублируются.

## 1. Как получен комплект

- Базовый эталон: `archive/2026-11-06_before-reorganization/portfolio-5k.html` (байт-в-байт; SHA — в `assets/resources.json`, поле `baseline_html_sha256`). Старый комплект целиком — в `archive/2026-11-06_before-reorganization/`.
- Все 18 WebP извлечены **из текущего ранее проверенного HTML** как точные производные: без ресемплинга, без нового кроя, без снятия ранее применённых обезличиваний/масок. Это **не** raw-оригиналы из соседних репозиториев (`my-website`, `pir-s.ru`, softlab-проекты) — в `origin` указан верхний источник ради трассировки; обычная сборка не берёт оттуда свежие версии, они могли измениться. `APPROVED_BASELINE` означает зафиксированный для этой миграции ресурс, а не разрешение на публикацию или доказательство всех показанных результатов.
- 5 текстовых snapshots (`assets/evidence/approved-text/*.json`) извлечены из ранее проверенных `*-proof.html` в архиве, а не повторным чтением закрытых MD-источников.
- Неиспользуемый цикл старого комплекта в новый не переносился.
- Перенос файлов и корневые удаления отражены в `docs/reorganization-inventory.json` (статус очистки root — ведёт сборщик).

## 2. Реестр изображений (19)

SHA-256 каждого файла: `assets/resources.json` (`images.<key>.sha256`). Формат всех: WebP, локальные относительные пути.

| # | Ключ | Локальный путь | Происхождение (origin) | Стадия / ограничения |
|---|---|---|---|---|
| 1 | portrait | assets/images/portrait.webp | Слайды PNG/IT.png — ранее извлечённый фотопортрет владельца | Фото материал. Уже извлечён с обложки; замена/перекроить нельзя |
| 2 | navigator | assets/images/navigator.webp | my-website/assets/images/habr-navigator-tasks.png | Полный UI-скриншот с ранее применённым обезличиванием |
| 3 | roles_proof | assets/evidence/roles_proof.webp | roles-proof.png; проверенные строки roles/systems-analyst.md | Документальный кадр (не интерфейс продукта); парный текстовый snapshot §3 |
| 4 | memory_proof | assets/evidence/memory_proof.webp | memory-proof.png; проверенные строки economical-navigation/SKILL.md | Документальный кадр; парный текстовый snapshot §3 |
| 5 | owner | assets/evidence/owner.webp | my-website/assets/images/habr-owner-guide.png | Иллюстративный материал опубликованной страницы; не доказательство работающего продукта |
| 6 | evidence | assets/evidence/evidence.webp | my-website/assets/images/habr-owner-evidence.png | Схема рабочей редакции; не production-скриншот |
| 7 | wiki_proof | assets/evidence/wiki_proof.webp | wiki-proof.png; my-website/site-pages/vector-store-engineering-memory.html | Документальный кадр публичной страницы-портфолио |
| 8 | webinar | assets/images/webinar.webp | webinar-learning-5k.png; my-website/webinars/webinar-01.html, слайд 7 | Обучающий слайд (документальный материал) |
| 9 | selfcoder_proof | assets/evidence/selfcoder_proof.webp | selfcoder-proof.png; проверенные строки proposal-v1-ai-software-factory.md | Архитектурное проектирование; явно не скриншот работающего конвейера; парный текстовый snapshot §3 |
| 10 | billing | assets/images/billing.webp | my-website/assets/images/cases/team-ai-enablement/billing-anonymized.png | UI-скриншот с обезличиванием; показатели не изменены |
| 11 | audit_proof | assets/evidence/audit_proof.webp | audit-proof.png; проверенные строки token_audit/docs/architecture.md | Документальный кадр; границы «реализовано/не реализовано» сохранены; парный текстовый snapshot §3 |
| 12 | audit_findings | assets/evidence/audit_findings.webp | audit-findings-proof.png; проверенные строки итогов и рекомендаций token_audit | Документальный кадр; гипотезы/план поданы как план, не выполненные изменения; парный текстовый snapshot §3 |
| 13 | contracts | assets/images/contracts.webp | pir-s.ru/output/promos/2026-10-09/pir-s-30s/assets/ui-contracts.png | Полный UI-скриншот; **имеющаяся маска имени профиля сохранена**, снятие/крой запрещены |
| 14 | copilot | assets/images/copilot.webp | my-website/assets/images/ai_copilot_gip.png | **Mock-данные**; подавать только как концепт интерфейса |
| 15 | workflow | assets/images/workflow.webp | my-website/assets/images/n8n-whisper-production.png | Публичная техническая версия авторского конвейера на базе n8n; не доказательство неизменной конфигурации клиентского внедрения |
| 16 | matrix | assets/images/matrix.webp | matrix-wide-5k.png; project-matrix/site, read-only, 61 карточка | Работающий read-only интерфейс, 61 карточка |
| 17 | signals | assets/images/signals.webp | my-website/assets/images/cases/devledger/signals.png | **Синтетические/демо-данные**; подпись обязательна |
| 18 | privacy | assets/images/privacy.webp | my-website/assets/images/pseudonymizer-ui.png | Пустой интерфейс; не доказательство точности псевдонимизации |
| 19 | demo_user_cabinet | assets/images/demo-user-cabinet.png | my-website/site-pages/transcriptguard.html (software-factory-desktop.png) | UI-скриншот кабинета пользователя на демо-стенде; три контура работы; кабинеты админа/поддержки не сняты |

Лицензия всех 18: **материалы владельца; отдельная открытая лицензия не установлена; распространяется только готовый комплект по разрешению владельца; для внешней публикации — отдельное согласование.** CC/MIT изображениям не назначаются.

## 3. Approved-текст snapshots (5)

Парные текстовые основы документальных кадров. Каждый файл: `state: APPROVED_BASELINE`, точечные разделы с границами строк (`start`/`end`) и SHA раздела, поле `frozen_from` — проверенный proof.html из архива.

| id | Путь | display_path (цитируемый документ) | Разделов |
|---|---|---|---|
| roles-proof | assets/evidence/approved-text/roles-proof.json | roles/systems-analyst.md | 3 |
| memory-proof | assets/evidence/approved-text/memory-proof.json | .kilo/skills/economical-navigation/SKILL.md | 3 |
| audit-proof | assets/evidence/approved-text/audit-proof.json | token_audit/docs/architecture.md | 2 |
| audit-findings-proof | assets/evidence/approved-text/audit-findings-proof.json | token_audit/итоги-выгрузки-и-рекомендации-2026-10-07.md | 4 |
| selfcoder-proof | assets/evidence/approved-text/selfcoder-proof.json | platform/proposal-v1-ai-software-factory.md | 2 |

Privacy-гейты (поле `forbidden`, едины во всех пяти): `softlab`, `git.dos.`, `генбанк`, `api_key=`, `apikey=`, `bearer `. Абсолютные внешние origins хранятся в самих JSON (`external_origin`) — как трассировка, не как путь сборки.

## 4. Шрифт

| Путь | Происхождение | Лицензия |
|---|---|---|
| assets/fonts/GolosText.ttf | pir-s.ru/output/promos/2026-10-09/pir-s-30s/assets/GolosText.ttf (встроен в одобренный HTML) | SIL Open Font License 1.1 |

Точная строка правообладания из `assets/fonts/GolosText-OFL.txt`:
`Copyright 2019 The Golos Text Project Authors (https://github.com/googlefonts/golos-text)`.
Файл лицензии обязан распространяться вместе со шрифтом (п. 2 OFL). Это единственная явно установленная открытая лицензия ресурсов данного комплекта; прочим изображениям лицензии не приписываются.

## 5. Правила сборки и обновления

- Обычная сборка читает **только локальные активы** этого каталога (WebP + TTF через `assets/resources.json`). Абсолютные пути внешних проектов не должны быть runtime-зависимостью обычной сборки.
- `scripts/build_evidence.py`:
  - default-режим читает **только локальные** `assets/evidence/approved-text/*.json` → генерирует страницы в `build/evidence/`;
  - явный refresh-режим по ключу и указанному внешнему пути сохраняет **только выбранные диапазоны строк**: по умолчанию из локальной спецификации, либо явно заданные через `--ranges`. Он валидирует границы и `forbidden`-маркеры и сохраняет candidate + diff в `build/evidence/candidates/`; **не подменяет** approved-текст и approved-изображения. Весь входной файл читается для выделения строк и вычисления хэша, но целиком в проект не копируется.
- Обновление проверенного snapshot/данных — возможно только после визуальной проверки, проверки конфиденциальности и явного принятия владельцем. Целиком документы и исходные файлы в комплект не копируются.
- Проверенные CLI-команды приведены в корневом `readme.md`.
- Очистка `build/` не должна удалять `assets/` и approved-snapshots.

## 6. Контрольные инварианты

- Портрет ранее извлечён с обложки — переиспользуется как есть.
- UI-скриншоты полные (без кропа): contracts, navigator, billing, matrix, workflow.
- Маска имени профиля на contracts сохраняется.
- Показатели на изображениях не изменены относительно одобренного базового HTML.
- Mock/demo/синтетика (copilot, signals) и пустой интерфейс (privacy) остаются подписанными и не подаются как рабочие результаты.
