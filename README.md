# ReminderBot

Telegram-бот для напоминаний с REST API для управления из терминала ноутбука.

## Возможности

- `/add` — добавить напоминание (название + дата/время), диалоговый режим
- `/list` — список активных напоминаний с пагинацией (5 на страницу)
- `/delete` — удалить напоминание через inline-меню
- Бот присылает сообщение в Telegram когда наступает время напоминания
- REST API на FastAPI — управление напоминаниями из терминала/скриптов
- Fish shell функции + niri bind `Mod+N` для быстрого просмотра

## Структура проекта

```
ReminderBot/
├── main.py                    # точка входа — запускает бота и API
├── database.py                # SQLite через aiosqlite
├── pyproject.toml             # зависимости (uv)
├── bot/
│   ├── app.py                 # сборка Telegram Application + scheduler
│   └── handlers/
│       ├── add.py             # /add (ConversationHandler)
│       ├── list_reminders.py  # /list с пагинацией
│       └── delete.py          # /delete с inline-меню
├── api/
│   └── app.py                 # FastAPI endpoints
├── cli/
│   ├── remind.py              # CLI клиент
│   └── fish_functions.fish    # Fish shell функции
├── reminderbot.service        # systemd --user unit
├── .env.example
└── .gitignore
```

---

## Получение ключей

### BOT_TOKEN

1. Открой Telegram, найди **@BotFather**
2. Отправь `/newbot`
3. Задай имя бота (например: `My Reminder Bot`) и username (например: `myreminder_bot`)
4. BotFather пришлёт токен вида `7123456789:AAHxxxxxxxxxxxxxxxx` — это и есть `BOT_TOKEN`

### MY_CHAT_ID

Два способа:

**Способ 1 — через бот:**
1. Запусти бота (`python main.py` или через systemd)
2. Напиши боту в Telegram `/start`
3. Бот ответит твоим chat ID

**Способ 2 — через @userinfobot:**
1. Найди в Telegram бот **@userinfobot**
2. Отправь `/start` — он сразу покажет твой ID

### API_KEY

Придумай любую строку, которую будет сложно угадать. Например, сгенерируй:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
# или
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

---

## Установка

```bash
git clone <repo>
cd ReminderBot

# Установить зависимости (uv создаёт .venv автоматически)
uv sync

# Настроить переменные окружения
cp .env.example .env
# Отредактируй .env — заполни BOT_TOKEN, API_KEY, MY_CHAT_ID
```

---

## Запуск

```bash
uv run python main.py
```

Бот запустится в режиме polling, API поднимается на http://127.0.0.1:8000.
Swagger UI: http://127.0.0.1:8000/docs

### Запуск как systemd сервис (работает без открытого терминала)

```bash
mkdir -p ~/.config/systemd/user
cp reminderbot.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now reminderbot

# Статус:
systemctl --user status reminderbot

# Логи в реальном времени:
journalctl --user -u reminderbot -f
```

---

## Команды бота

| Команда   | Описание                              |
|-----------|---------------------------------------|
| `/start`  | Приветствие и показ chat ID           |
| `/add`    | Добавить напоминание                  |
| `/list`   | Список напоминаний (с навигацией)     |
| `/delete` | Удалить напоминание                   |
| `/cancel` | Отменить текущее действие             |

---

## Управление с ноутбука

### Niri hotkey

`Mod+N` открывает плавающее окно kitty со списком напоминаний.
Bind добавлен в `~/.config/niri/config.d/90-user-extra.kdl`.

### Fish shell функции

Добавь в `~/.config/fish/config.fish`:

```fish
source /home/ivanc/GitHub/my-config/ReminderBot/cli/fish_functions.fish
```

После этого доступны:

```fish
remind add "Купить молоко" "04.05.2026 15:00"
remind list
remind list 1      # вторая страница
remind del 5
```

### CLI напрямую

```bash
uv run python cli/remind.py add "Купить молоко" "04.05.2026 15:00"
uv run python cli/remind.py list
uv run python cli/remind.py delete 5
```

### API через curl

```bash
KEY="your_api_key"

# Добавить
curl -X POST http://127.0.0.1:8000/reminders \
  -H "X-API-Key: $KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "Купить молоко", "remind_at": "04.05.2026 15:00"}'

# Список
curl http://127.0.0.1:8000/reminders -H "X-API-Key: $KEY"

# Удалить
curl -X DELETE http://127.0.0.1:8000/reminders/5 -H "X-API-Key: $KEY"
```

---

## Форматы даты

Принимаются оба формата:
- `ДД.ММ.ГГГГ ЧЧ:ММ` → `04.05.2026 15:00`
- `ГГГГ-ММ-ДД ЧЧ:ММ` → `2026-05-04 15:00`

---

## Заметки

- **Время локальное** — бот сравнивает время по часам ноутбука.
- **Проверка каждые 60 секунд** — если бот был выключен и пропустил напоминание, оно придёт при следующей проверке после запуска.
- **Бот только для тебя** — `MY_CHAT_ID` в `.env` указывает, кому слать напоминания через API. Через Telegram-команды каждый пользователь видит только свои напоминания.
- **API слушает только localhost** — не доступен извне, только с текущего ноутбука.
