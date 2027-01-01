# План: улучшение адаптивного отображения на смартфоне

## Контекст и результаты аудита

Полный прогон **214 публичных страниц** в реальном Chrome (Puppeteer) на мобильных viewport показал, что на 375×812 (iPhone) **9 страниц** имеют горизонтальное переполнение контента. За ними стоят **4 системных паттерна**. Корневые причины подтверждены программно (удаление/замена свойств, проверка clipping scroll-контейнеров).

Артефакты аудита (read-only сканер + диагностики) лежат во временной папке и могут быть перенесены в `scripts/` при реализации.

### Переполняющиеся страницы (375px) и источник

| Страница | px | Паттерн | Источник |
|---|---|---|---|
| `cases/warehouse_logistic/yard_booking.html` | 515 | D | `.topbar` (дашборд), нет mobile-layout |
| `site-pages/prototypes/yard-booking.html` | 515 | D | то же |
| `site-pages/publications/production/presentation.html` | 374 | D | A4-дек `--slide-w:297mm` |
| `site-pages/publications/claude-workflows.html` | 329 | A | `.comparison-table` ×2 без scroll-обёртки |
| `site-pages/publications/llm-review-mimo-asr.html` | 84 | A | `.mimo-models-table` без обёртки |
| `curs/index.html` | 41 | C | CTA-ряд `flex` без переноса |
| `site-pages/publications/finance-ai.html` | 30 | B | длинный токен в узком `<h1>` |
| `site-pages/publications/finance/index.html` | 30 | B | то же |
| `site-pages/publications/llm-research.html` | 13 | C | `.tab-switch` (3 таба) без переноса |

Ложное срабатывание (правки НЕ требует): `site-pages/news/2026-06-14-introducing-llama-agents…` — 4px, нет элементов-виновников (субпиксельное округление).

### Паттерны
- **A — Таблицы без scroll-обёртки.** (Контр-пример: таблица в `curs` обёрнута в `.table-container{overflow-x:auto}` правильно.)
- **B — Длинные неразрывные токены в узких заголовках.** Подтверждено: удаление `.scroll-top` не убирает переполнение (404→404) — кнопка «наверх» это *симптом*, реальный источник — строка в `<h1 class="article-hero__title">`.
- **C — Flex-ряды без переноса.**
- **D — Десктоп/печать-артефакты** (дашборд, A4-дек) — нецелесообразно заставлять рефлоуиться.

### CSS-архитектура (важно для точек правок)
- **`assets/css/style.css`** (~68 КБ, hand-maintained, в git) — единая таблица стилей для всех контентных страниц (finance, llm-*, claude-workflows и т.д.). SCSS-конвейер в `package.json` устарел (`assets/scss` отсутствует, `lint:css` гоняет только `legacy/`, `main.css` не генерируется). **Все фиксы/защиты основной системы — прямо в `style.css`.**
- **`curs/`** — отдельная Tailwind-система (`curs/css/style.css`, `curs/index.html`, `curs/js/*.js`). Фиксы — в разметке/JS-шаблонах.
- **Артефакты** (`yard-booking` ×2, `presentation.html`) — inline-`<style>` в каждом файле.

## Принятые решения
1. **Охват:** хирургические фиксы 9 страниц + глобальные CSS-защиты + регрессионный тест (Playwright, pre-commit, CI).
2. **Десктоп/печать-артефакты:** мобильный fallback — containment (`overflow-x:auto` обёртка) + плашка «оптимизировано для десктопа/печати». Сами артефакты НЕ переделываются.
3. **Регр. тест:** Playwright как devDep; формализованный сканер `scripts/check-overflow.mjs`; viewport 375 / 360 / 320; запуск в `.husky/pre-commit` и новом CI-джобе.

## Вне охвата
- Полный адаптивный редизайн (тип-шкала, тач-таргеты ≥44px, планшетные брейкпоинты 768+).
- Глубокий аудит ~70 новостных страниц: они на общем шаблоне + накрываются глобальным `overflow-wrap` для заголовков; отдельный аудит не нужен, если тест не находит проблем.

---

## Задачи реализации

### Этап 1 — Глобальные защиты в `assets/css/style.css`
1. Заголовки (Pattern B): добавить в базовые стили `h1, h2, h3, h4 { overflow-wrap: anywhere; }` (минимум — `.article-hero__title`). Лечит `finance/index.html`, `finance-ai.html` и защищает все контентные страницы от длинных токенов/URL.
2. Утилита для таблиц (Pattern A): добавить `.scrollable { overflow-x: auto; -webkit-overflow-scrolling: touch; }`.
3. **НЕ добавлять** глобальный `html,body { overflow-x:hidden }` — он маскирует будущие баги. Контainment применять точечно к артефактам (Этап 4).

### Этап 2 — Pattern A: таблицы (обернуть в `.scrollable`)
4. `site-pages/publications/claude-workflows.html`: обернуть обе `<table class="comparison-table">` (~строки 197 и 307) в `<div class="scrollable">…</div>`.
5. `site-pages/publications/llm-review-mimo-asr.html`: обернуть `<table class="mimo-models-table">` (~строка 252) в `<div class="scrollable">`.

### Этап 3 — Pattern C: flex-ряды
6. `curs/js/brief-enhancements.js` (~строка 414): класс контейнера `flex items-center space-x-4` → `flex flex-col sm:flex-row items-stretch sm:items-center gap-3` (CTA «Отправить бриф» + `#schedule-call-btn` складываются на мобильном). Этим же чинится симптомный fixed `#scroll-to-top`.
7. `site-pages/publications/llm-research.html`: в правиле `.tab-switch` (~строка 30) добавить `max-width: 100%; overflow-x: auto;` (таб-бар скроллится по горизонтали вместо выхода за экран).

### Этап 4 — Pattern D: fallback для десктоп/печать-артефактов
Для каждого из `site-pages/prototypes/yard-booking.html`, `cases/warehouse_logistic/yard_booking.html`, `site-pages/publications/production/presentation.html` (в их inline-`<style>`):
8. Обернуть тело артефакта в контейнер `.artifact-frame { overflow-x: auto; }` так, чтобы page-level `scrollWidth` стал равен viewport (исчез горизонтальный скролл страницы; внутренний контент скроллится внутри рамки).
9. Добавить мобильную плашку: `.desktop-notice { display: none; }` + `@media (max-width: 768px) { .desktop-notice { display: block; /* стили баннера */ } }` с текстом «Оптимизировано для просмотра на десктопе / печати. На телефоне возможны неудобства.» и разметку `<div class="desktop-notice">…</div>` вверху артефакта.
10. A4-дек `presentation.html` дополнительно: рассмотреть `transform: scale()` до ширины экрана как опциональное улучшение (не блокирующее).

### Этап 5 — Регрессионный тест (Playwright)
11. `package.json`: добавить `"playwright": "^1.40"` в `devDependencies`; добавить скрипт `"check:responsive": "node scripts/check-overflow.mjs"`.
12. `scripts/check-overflow.mjs` (формализовать сканер):
    - поднимать локальный статик-сервер (встроенный `node:http` + `node:fs`, без внешней зависимости) или переиспользовать `live-server`;
    - собирать список страниц: `index.html` + `site-pages/**/*.html` + `cases/**/*.html` + `curs/index.html` (исключить `legacy/`, `node_modules/`, `alt/`, `marketing/`);
    - для каждого: `setViewport` 375×812, 360×740, 320×568 (`isMobile:true, hasTouch:true`);
    - критерий: `document.documentElement.scrollWidth > clientWidth + TOLERANCE` → fail (TOLERANCE=2px для округления);
    - **игнорировать** элементы внутри scroll-контейнера (`overflow` != visible у предка) — чтобы корректно обёрнутые таблицы/артефакты не считались багом;
    - поддержка allowlist-файла `scripts/check-overflow.allowlist.json` (на случай известных исключений; изначально пуст);
    - вывод: список страниц/viewport с переполнением и top-виновников; exit 1 при наличии реальных багов.
13. `.husky/pre-commit`: добавить строку запуска `npm run check:responsive` после `npm run lint:css`.
14. `.github/workflows/responsive-check.yml`: новый джоб на `ubuntu-latest`, `on: [pull_request, push: branches:[main]]` — checkout, `npm ci`, `npx playwright install --with-deps chromium`, `npm run check:responsive`. Отдельно от `pages.yml` (который только деплоит).

### Этап 6 — Валидация
15. Пересобрать/проверить, что `assets/css/style.css` не затрагивается purgecss (он hand-maintained; `purge.js` работает с `main.css` — убедиться, что в pipeline нет意外的 purge `style.css`).
16. Прогнать `npm run check:responsive` локально на всех 214 страницах: ожидается **0 реальных переполнений** на 375/360/320 (контентные страницы — без скролла; артефакты — containment, page-level scrollWidth == viewport).
17. Визуальная smoke-проверка вручную (Playwright/DevTools) затронутых 9 страниц на 375px.
18. Проверить, что pre-commit и новый CI-джоб проходят (green) на чистом дереве после правок.

---

## Риски и примечания
- **Tailwind в `curs/`**: классы `flex-col sm:flex-row` можно добавить прямо в JS-шаблон (`brief-enhancements.js`); Tailwind-сканер читает JS. Убедиться, что эти классы уже есть в `curs/css/style.css` (там виден полный compiled-набор) — иначе запустить билд Tailwind для `curs/`.
- **`overflow-wrap:anywhere` vs `break-word`**: `anywhere` влияет на min-content (может сильнее ломать заголовки); если эстетика важнее — `word-break: break-word`. Рекомендация: `overflow-wrap:anywhere`.
- **`overflow-x:auto` на артефактах**: внутренний контент станет горизонтально-скроллируемым на мобильном — это допустимо по решению (fallback), но стоит указать в плашке.
- **CI-время**: `playwright install chromium` добавляет ~30–60 с к CI; `npm ci` уже нужен. Приемлемо.
- **scroll-to-top fixed-кнопки** (curs, finance): это *симптом* (fixed позиционируется относительно ширины документа при наличии overflow). Самоустраняется после устранения корневых причин (Этапы 1/3). Отдельной правки не требуют.
- **Деплой**: `pages.yml` заливает `.` целиком — никакой спец. сборки нет; правки в `style.css`/HTML/JS попадают на сайт как есть.

## Открытые вопросы (на усмотрение исполнителя, не блокируют)
- Нужен ли `allowlist` для каких-либо артефактов, если containment окажется недостаточным для конкретного дашборда (тогда — точечный `overflow-x:hidden` на его корне).
- Опциональное scale-to-fit для A4-дека (задача 10) — улучшение, можно вынести в отдельный шаг.
