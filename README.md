# Backend-приложение с кастомной системой аутентификации и авторизации

## Стек

- Python 3.10+
- Flask
- SQLAlchemy (SQLite)
- PyJWT (JWT-токены)
- bcrypt (хеширование паролей)

## Быстрый старт

```bash
pip install -r requirements.txt
python run.py
```

Сервер запустится на `http://127.0.0.1:5000`. При первом запуске база данных автоматически создаётся и заполняется тестовыми данными.

---

## Схема системы разграничения прав доступа

### Принцип работы

Используется **RBAC (Role-Based Access Control)** — управление доступом на основе ролей. Права выдаются не напрямую пользователю, а через роли.

### Таблицы БД

```
┌──────────┐       ┌─────────────┐       ┌─────────┐
│  users   │──M:N──│ user_roles  │──M:N──│  roles  │
└──────────┘       └─────────────┘       └────┬────┘
                                              │
                                              │ 1:N
                                              │
                                       ┌──────┴──────┐
                                       │ permissions │
                                       └──────┬──────┘
                                              │
                                              │ N:1
                                              │
                                       ┌──────┴──────┐
                                       │  resources  │
                                       └─────────────┘

┌──────────────────┐
│ token_blocklist  │  (отозванные JWT-токены при logout)
└──────────────────┘
```

### Описание таблиц

| Таблица | Описание |
|---------|----------|
| **users** | Пользователи: ФИО, email, хеш пароля, `is_active` (мягкое удаление) |
| **roles** | Роли: `admin`, `moderator`, `user` |
| **user_roles** | Связь M:N между пользователями и ролями |
| **resources** | Защищённые ресурсы: `articles`, `reports`, `users` |
| **permissions** | Связывает роль, ресурс и действие (`read` / `create` / `update` / `delete`) |
| **token_blocklist** | Хранит `jti` отозванных JWT-токенов (реализация logout) |

### Матрица доступа (тестовые данные)

| Ресурс | Действие | admin | moderator | user |
|--------|----------|:-----:|:---------:|:----:|
| articles | read | ✓ | ✓ | ✓ |
| articles | create | ✓ | ✓ | ✗ |
| articles | update | ✓ | ✓ | ✗ |
| articles | delete | ✓ | ✓ | ✗ |
| reports | read | ✓ | ✓ | ✗ |
| users | read | ✓ | ✗ | ✗ |

### Логика проверки доступа

1. Клиент отправляет запрос с заголовком `Authorization: Bearer <token>`.
2. Декоратор `@login_required` проверяет JWT: валидность, срок действия, отсутствие в blocklist, наличие активного пользователя.
3. Если токен невалиден или пользователь не найден → **401 Unauthorized**.
4. Декоратор `@permission_required(resource, action)` проверяет, есть ли у ролей пользователя соответствующее разрешение в таблице `permissions`.
5. Если разрешения нет → **403 Forbidden**.
6. Если разрешение есть → запрос выполняется.

---

## API Endpoints

### Аутентификация (`/api/auth`)

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register` | Регистрация нового пользователя |
| POST | `/api/auth/login` | Вход (возвращает JWT-токен) |
| POST | `/api/auth/logout` | Выход (отзыв токена) |

### Пользователь (`/api/users`)

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | `/api/users/me` | Получить свой профиль | Любой авторизованный |
| PATCH | `/api/users/me` | Обновить свой профиль | Любой авторизованный |
| DELETE | `/api/users/me` | Мягкое удаление аккаунта | Любой авторизованный |
| GET | `/api/users/` | Список всех пользователей | admin |

### Ресурсы (`/api/resources`)

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| GET | `/api/resources/articles` | Список статей | admin, moderator, user |
| POST | `/api/resources/articles` | Создать статью | admin, moderator |
| PUT | `/api/resources/articles/<id>` | Редактировать статью | admin, moderator |
| DELETE | `/api/resources/articles/<id>` | Удалить статью | admin, moderator |
| GET | `/api/resources/reports` | Отчёты | admin, moderator |

---

## Тестовые пользователи

| Email | Пароль | Роль |
|-------|--------|------|
| admin@example.com | admin123 | admin |
| moderator@example.com | moder123 | moderator |
| user@example.com | user1234 | user |

---

## Примеры запросов (curl)

```bash
# Регистрация
curl -X POST http://127.0.0.1:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"first_name":"Пётр","last_name":"Петров","patronymic":"Петрович","email":"petr@example.com","password":"pass1234","password_confirm":"pass1234"}'

# Вход
curl -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'

# Получить профиль (подставить полученный токен)
curl http://127.0.0.1:5000/api/users/me \
  -H "Authorization: Bearer <token>"

# Получить статьи
curl http://127.0.0.1:5000/api/resources/articles \
  -H "Authorization: Bearer <token>"

# Выход
curl -X POST http://127.0.0.1:5000/api/auth/logout \
  -H "Authorization: Bearer <token>"
```
