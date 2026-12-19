#!/bin/sh
set -e

echo "Ожидание готовности базы данных..."

# Миграции
echo "Выполняем миграции..."
python manage.py migrate --noinput

# Загрузка фикстур и генерация аватаров
if [ "$LOAD_FIXTURES" = "true" ]; then
    echo "Загружаем фикстуры..."
    python manage.py loaddata users/fixtures/test_data.json

    echo "Генерируем аватары..."
    python manage.py fix_avatars
fi

# Запуск Django
echo "Запускаем Django..."
exec python manage.py runserver 0.0.0.0:8000
