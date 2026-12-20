# Микросервис интеграции с ФНС (эмулятор)

Адаптер между внутренним REST API и SOAP-сервисом ФНС: принимает данные
самозанятого, инициирует привязку НП НПД к Партнёру, отслеживает статус
заявки через асинхронный поллинг, сохраняет историю всех SOAP-запросов и
ответов в БД, соблюдает rate-limiting через очередь.

## Стек

- Python 3.10+
- FastAPI + Uvicorn
- SQLite (aiosqlite)
- httpx
- xmltodict
- loguru
- pydantic v2

## Запуск

```bash
cp .env.example .env
# отредактируйте .env: SOAP_URL, DATABASE_PATH
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Архитектура

```
app/
├── __init__.py          # FastAPI app, lifespan (init_db, start/stop queue)
├── api/
│   └── users/           # REST-роутеры, Pydantic-модели, фоновая задача
├── db/
│   ├── connection.py    # Database (aiosqlite), init/close
│   ├── models.py        # User, AuditEntry, UserStatus, Direction
│   ├── repository.py    # UserRepository, AuditRepository
│   └── schema.sql       # users, audit_log
└── soap/
    ├── request_builder/ # сборка SOAP-конвертов
    ├── request_queue/   # asyncio.Queue + rate-limiting
    └── response_parser/ # разбор SOAP-ответов
```

### Поток обработки

1. `POST /api/users/bind` создаёт пользователя (`status=PENDING`) и ставит
   `bind_task` в `BackgroundTasks`.
2. `bind_task` отправляет `PostBindPartnerWithPhoneRequest` (или `...WithInnRequest`)
   через `RequestQueue`.
3. Получает `MessageId`, поллит `GetMessageRequest` до `COMPLETED`.
4. Извлекает `Id` заявки, поллит `GetBindPartnerStatusRequest` до
   `COMPLETED` / `FAILED`.
5. Обновляет пользователя (`status`, `inn`, `confirmed_permissions`).
6. Каждый запрос/ответ пишется в `audit_log` (raw XML, `direction`,
   `method_name`, `http_status`, `soap_status`, `error_text`).

### Rate-limiting

- `RequestQueue._wait_rate_limit`:
  - глобальный интервал ≥ 5 сек между запросами;
  - не более 5 `GetBindPartnerStatusRequest` в час по одной заявке.
- Запросы не отклоняются — ставятся в `asyncio.Queue` и выполняются
  последовательно.

## REST API

### `POST /api/users/bind`

```json
{
  "fio": "Иванов Иван",
  "phone": "+79990000001",
  "permissions": ["INCOME_LIST"]
}
```

или

```json
{
  "fio": "Иванов Иван",
  "inn": "123456789012",
  "permissions": ["INCOME_LIST"]
}
```

Ответ: `{"msg": "task created"}`.

### `GET /api/users/{inn}`

Возвращает пользователя по ИНН (404, если не найден).

## SQL: история обмена по пользователю

```sql
SELECT
    a.id,
    a.created_at,
    a.direction,
    a.method_name,
    a.http_status,
    a.soap_status,
    a.error_text,
    a.payload
FROM audit_log a
JOIN users u ON u.id = a.related_user_id
WHERE u.inn = '123456789012'
ORDER BY a.created_at, a.id;
```

Или по `related_message_id`:

```sql
SELECT * FROM audit_log
WHERE related_message_id = '1ac3163d-d884-4875-8254-5de214196a15'
ORDER BY created_at, id;
```

## Тесты

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Переменные окружения

| Переменная      | Описание                          |
|-----------------|-----------------------------------|
| `SOAP_URL`      | Базовый URL эмулятора SOAP        |
| `DATABASE_PATH` | Путь к файлу SQLite               |

## Примечания

- При размещении в публичном репозитории не коммитьте `.env` с реальными
  адресами эмулятора и XSD.
