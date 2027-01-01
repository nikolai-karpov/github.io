# План: регистрация ролей `.agents/skills` в Kilo Code (VS Code)

## Факты (проверено)

- Все 9 навыков в `/Users/nik/projects/my-website/.agents/skills/` валидны: `SKILL.md` лежит прямо в каталоге навыка, frontmatter содержит `name` и `description`, `name` совпадает с именем каталога. В Kilo CLI они уже зарегистрированы (видны в available_skills текущей сессии).
- Согласно докам (https://kilo.ai/docs/customize/skills), VS Code расширение Kilo Code загружает `.agents/skills/` (проект) и `~/.agents/skills/` (дом) **по умолчанию**, без `skills.paths` и плагинов — это каталог совместимости со стандартом Agent Skills.
- Discovery происходит при старте сессии / подключении расширения к CLI-серверу. Повторный скан без новой сессии — команда `/reload` в чате Kilo Code.
- Навыки из проектных каталогов (`.kilo/skills/`, `.agents/skills/`) считаются project-level: встроенные shell-команды `` !`cmd` `` в них не исполняются (это нормально и безопасно).

## Причина «не регистрируются» — по убыванию вероятности

1. Сессия в VS Code начата до создания файлов (copywriter/humanizer/article-reviewer созданы сегодня) → нужен `/reload` или новая сессия.
2. Устаревшая версия расширения: поддержка `.agents/skills` по умолчанию — сравнительно новая возможность.
3. Workspace открыт не по корню `my-website` (проектные `.agents/skills` ищутся от корня workspace).
4. Старая платформа расширения (`.kilocode/`-эра), где сканируются только `.kilo/skills` и `.kilocode/skills`.

## Шаги

1. В VS Code: открыть workspace с корнем `/Users/nik/projects/my-website`, в чате Kilo Code выполнить `/reload` (или начать новую сессию).
2. Проверка: набрать `/` — в группе **Skills** должны появиться `copywriter`, `humanizer`, `article-reviewer`, `yandex-*`; либо спросить агента «Is the skill copywriter loaded?».
3. Если не появились — обновить расширение (`code --install-extension kilocode.kilo-code` или Update в Marketplace), перезапустить VS Code, повторить шаг 1–2.
4. Фолбэк A (если обновление не помогло, явная регистрация конфигом): создать в корне проекта `kilo.json`:
   ```json
   {
     "$schema": "https://app.kilo.ai/config.json",
     "skills": { "paths": ["./.agents/skills"] }
   }
   ```
   Путь относителен корня проекта → остаётся доверенным project-scope. Перезапустить сессию.
5. Фолбэк B (крайний случай, только если расширение не читает ни `.agents/skills`, ни `skills.paths`): симлинк `.kilo/skills -> ../.agents/skills`. Минусы: дублирование в git и в `/`-меню не будет (один источник), но симлинк может не пережить клонирование на Windows — использовать только локально и не коммитить (проверить `.kilo/.gitignore`).

## Валидация

- В новой сессии VS Code: `/`-меню содержит все 9 навыков в группе Skills.
- Агент отвечает «yes, loaded» на «Is the skill humanizer loaded?».
- Вызов «напиши статью» приводит к tool-вызову `skill` с именем `copywriter` (видно в логе разговора).

## Вне объёма

- Превращение навыков в субагентов/роли Task (`​.kilo/agent/*.md`, `mode: subagent`) — отдельная задача; в VS Code для этого есть Custom Modes/Subagents (https://kilo.ai/docs/customize/custom-subagents).
- Глобальные `~/.agents/skills` (role-* и др.): пустые каталоги (`role-devops`) и файлы не по имени `SKILL.md` (`claude-telegram/SKILL.md.bak.*`) не регистрируются ни в CLI, ни в VS Code — при желании чинится созданием валидного `SKILL.md`, в этот план не входит.
