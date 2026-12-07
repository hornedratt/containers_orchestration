# Кино-рулетка — Docker Compose

Приложение выбирает случайный фильм по жанру и позволяет добавлять фильмы в каталог. Flask-приложение из ЛР 1 работает с PostgreSQL. Compose запускает базу (`db`), инициализацию схемы и начального каталога (`init`) и приложение (`app`). Данные хранятся в Docker-томе.

## Запуск

Требуются Docker и Docker Compose. Выполните в каталоге `lab2`:

```bash
cp .env.example .env
cp db/.env.example db/.env
cp init/.env.example init/.env
docker compose up -d --build
docker compose ps -a
```

Примеры содержат учебные пароли. Откройте http://127.0.0.1:8080/. Контейнеры `app` и `db` должны быть `healthy`, `init` — `Exited (0)`.

## Проверка

```bash
curl -fsS http://127.0.0.1:8080/health
python3 scripts/smoke_test.py
```

Скрипт проверяет выбор и добавление фильма и выводит его название. Для проверки сохранения после перезапуска:

```bash
docker compose down
docker compose up -d --build
python3 scripts/smoke_test.py --existing-title 'НАЗВАНИЕ ИЗ ВЫВОДА'
```

Логи: `docker compose logs db init app`. Команда `docker compose down` сохраняет данные; `docker compose down -v` удаляет том базы и все добавленные фильмы.
