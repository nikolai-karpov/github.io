# Портфолио Николая Карпова — единый источник истины

Единый источник истины по тексту портфолио: этот каталог (`resume/portfolio/`).

## Состав

- `src/` — редактируемые исходники (portfolio.md, шаблон, слайды, CSS)
- `assets/` — изображения, шрифты, свидетельства
- `scripts/` — сборка, экспорт, проверка
- `docs/` — манифест ресурсов и документация
- `dist/` — сборка, не редактируется вручную:
  - `portfolio.html`
  - `Николай_Карпов_AI_портфолио.pdf`

## Команды

```sh
python3 -B scripts/build_evidence.py
python3 -B scripts/build_portfolio_5k.py
python3 -B scripts/export_portfolio_pdf.py --previews
python3 -B scripts/verify_portfolio_pdf.py
```

Экспорт PDF требует Python-модуль `playwright` (в проекте установлен 1.66.1; на macOS 13 используется системный Google Chrome через `channel="chrome"` — скрипт экспорта уже содержит этот фолбэк).

## Правила раскрытия

См. `docs/career-profile.md` (в корне репозитория) и `docs/assets-manifest.md`.
Запрещено раскрывать: Sintec Group, R-Style SoftLab, GenBank, имена специалистов, место проживания и др.
