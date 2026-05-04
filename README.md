# Тестовое: самый высокий супергерой по полу и работе

Функция `find_tallest_hero` в модуле [`hero_finder.py`](hero_finder.py) загружает каталог с [Superhero API](https://akabab.github.io/superhero-api/), фильтрует записи по полу и наличию работы и возвращает героя с максимальным ростом (числовое значение берётся из второго элемента `appearance.height`, строка вида `203 cm`).

**Работа (`has_job`):** считается, что работа есть, если поле `work.occupation` непустое и не равно `-` (как в исходных данных API).

## Запуск тестов

```bash
python -m pip install -r requirements.txt
pytest
```

Интеграционный тест с реальным API (по умолчанию отключён):

```bash
pytest -m integration
```
