---
name: pdf-export
description: Сборка и экспорт PDF резюме и портфолио Николая Карпова, установка и обход Playwright на macOS 13.
---

# PDF export

Собирает PDF из исходников и проверяет результат. Не редактирует PDF вручную.

## Окружение

- Python 3.15, модуль `playwright` установлен (`playwright==1.66.1`, `python3 -m pip install --break-system-packages playwright`).
- На macOS 13 Playwright не умеет ставить свой Chromium. Используется системный Google Chrome: `channel="chrome"`. Скрипт `resume/portfolio/scripts/export_portfolio_pdf.py` уже делает этот фолбэк, если встроенного бинарника нет.
- Для резюме используется Node-скрипт `scripts/build-resume-pdf.mjs` (Playwright из `node_modules`).

## Команды

Резюме:

```sh
npm run resume:pdf
cp resume/Nikolai_Karpov_Resume.pdf ~/Yandex.Disk.localized/Трудоустройство/Резюме/IT/Руководитель_направления_AI-решений.pdf
npm run bundle:sync && npm run bundle:check && npm run bundle:verify
```

Портфолио (в `resume/portfolio/`):

```sh
python3 -B scripts/build_portfolio_5k.py
python3 -B scripts/export_portfolio_pdf.py --previews
python3 -B scripts/verify_portfolio_pdf.py
```

## Проверка

`verify_portfolio_pdf.py` должен вывести `PASS: 13 substantive pages…` и совпадающий SHA-256. `bundle:verify` — без ошибок. После экспорта копировать PDF в зеркало `~/Yandex.Disk.localized/…/Портфолио/dist/` и пересобирать ZIP-комплект.

## Ограничения

- Не менять `dist/portfolio.html` и PDF вручную: это сборка.
- Не выдавать экспорт за публикацию; сайт обновляется только по отдельному поручению.