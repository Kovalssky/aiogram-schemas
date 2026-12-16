# aiogram-schemas

[English version](README.md)

Декларативные схемы клавиатур для aiogram 3.x на основе моделей Pydantic.

## Требования

- Python `>=3.12`
- `aiogram>=3.0.0`
- `pydantic>=2.14.4`
- `typing-extensions>=4.16.0`

## Установка

```bash
uv add aiogram-schemas
# или
pip install aiogram-schemas
```

Из локального чек-аута:

```bash
uv sync
```

## Публичный API

Верхний уровень пакета экспортирует пять объектов:

```python
from aiogram_schemas import (
    BaseInlineKeyboard,
    BaseReplyKeyboard,
    InlineButton,
    ReplyButton,
    Row,
)
```

| Символ | Сигнатура | Описание |
| --- | --- | --- |
| `InlineButton` | `InlineButton(text: str, callback_data: str \| None = None, **kwargs)` | Декларативная inline-кнопка на базе `aiogram.types.InlineKeyboardButton`. |
| `ReplyButton` | `ReplyButton(text: str, **kwargs)` | Декларативная reply-кнопка на базе `aiogram.types.KeyboardButton`. |
| `Row` | `Row(*buttons, **named_buttons)` | Группирует кнопки в одну строку клавиатуры. |
| `BaseInlineKeyboard` | `BaseInlineKeyboard(**kwargs)` | Декларативная `InlineKeyboardMarkup` с поддержкой `+`. |
| `BaseReplyKeyboard` | `BaseReplyKeyboard(**kwargs)` | Декларативная `ReplyKeyboardMarkup` с поддержкой `+`; по умолчанию `resize_keyboard=True`. |

### Точки расширения

Дополнительные классы доступны из подмодулей:

```python
from aiogram_schemas.schemas import BaseButton, BaseKeyboard, ButtonType
from aiogram_schemas.errors import ButtonValidationError
from aiogram_schemas.inline.schemas import BaseInlineKeyboard, InlineButton
from aiogram_schemas.reply.schemas import BaseReplyKeyboard, ReplyButton
```

- `BaseButton` — базовая модель кнопки; предоставляет `identifier` и `get_placeholders()`.
- `BaseKeyboard` — обобщённая база клавиатур; собирает строки, подставляет плейсхолдеры и предоставляет `export()`.
- `ButtonType` — псевдоним типа `BaseButton | InlineKeyboardButton | KeyboardButton`.
- `ButtonValidationError` — пользовательский `ValueError`, объявленный в `aiogram_schemas.errors`.

## Декларативные клавиатуры

Кнопки объявляются как атрибуты класса:

- один атрибут `InlineButton` или `ReplyButton` создаёт строку с одной кнопкой;
-  `Row(...)` создаёт строку с несколькими кнопками;
- кортеж кнопок `tuple` также создаёт одну строку.

Собственные поля markup-объекта можно передать в конструктор: `force_reply`, `one_time_keyboard`, `selective`, `input_field_placeholder`, `is_persistent` и другие.

Имена плейсхолдеров записываются как идентификаторы Python: `{name}`. Каждый найденный плейсхолдер должен быть передан именованным аргументом; неизвестные аргументы отклоняются.

```python
from aiogram_schemas import BaseInlineKeyboard, InlineButton

class ArticleMenu(BaseInlineKeyboard):
    open_article = InlineButton(
        text="Открыть {title}",
        callback_data="article:{article_id}",
    )

markup = ArticleMenu(title="Документы", article_id=42)
# markup.inline_keyboard[0][0].text == "Открыть Документы"
# markup.inline_keyboard[0][0].callback_data == "article:42"
```

### Inline-клавиатура

```python
from aiogram_schemas import BaseInlineKeyboard, InlineButton, Row

class BackMenu(BaseInlineKeyboard):
    back = InlineButton(text="{label}", callback_data="back")

class MainMenu(BaseInlineKeyboard):
    settings = InlineButton(text="Настройки", callback_data="settings")
    profile = Row(
        profile_btn=InlineButton(text="Профиль", callback_data="profile"),
        wallet_btn=InlineButton(text="Кошелёк", callback_data="wallet"),
    )

main = MainMenu()
back = BackMenu(label="Назад")

await message.answer("Главное меню", reply_markup=main + back)
```

### Reply-клавиатура

```python
from aiogram_schemas import BaseReplyKeyboard, ReplyButton, Row

class ReplyMenu(BaseReplyKeyboard):
    info = ReplyButton(text="Информация")
    contacts = Row(
        phone=ReplyButton(text="Телефон", request_contact=True),
        location=ReplyButton(text="Геолокация", request_location=True),
    )

await message.answer("Меню", reply_markup=ReplyMenu(one_time_keyboard=True))
```

## Сложение

`BaseInlineKeyboard` и `BaseReplyKeyboard` реализуют `__add__` и `__radd__`. Левый операнд идёт первым; `__radd__` поддерживает выражения вида `builder + SchemaKeyboard()`.

`BaseKeyboard.export()` принимает:

- `InlineKeyboardBuilder` / `ReplyKeyboardBuilder`;
- `InlineKeyboardMarkup` / `ReplyKeyboardMarkup`;
- `Row` или кортеж кнопок `tuple`;
- одну `InlineButton`, `ReplyButton`, `InlineKeyboardButton` или `KeyboardButton`.

Результат сложения — обычный aiogram `InlineKeyboardMarkup` или `ReplyKeyboardMarkup`.

```python
from aiogram.utils.keyboard import InlineKeyboardBuilder

builder = InlineKeyboardBuilder()
builder.button(text="Динамическая", callback_data="dynamic")

markup = MainMenu() + builder
markup = builder + MainMenu()  # динамическая строка первой
```

## Поля кнопок

`InlineButton` передаёт все поля `InlineKeyboardButton`: `url`, `callback_data`, `web_app`, `login_url`, `switch_inline_query`, `switch_inline_query_current_chat`, `switch_inline_query_chosen_chat`, `copy_text`, `callback_game`, `pay`, `disabled` и другие.

`ReplyButton` передаёт все поля `KeyboardButton`: `request_contact`, `request_location`, `request_poll`, `request_users`, `request_chat`, `request_managed_bot`, `web_app`, `request_user` и другие.

Плейсхолдеры подставляются во всех строковых полях кнопки, а не только в `text`.

## Вспомогательные методы

```python
button.identifier          # владелец и имя атрибута или текст кнопки
button.get_placeholders()  # множество имён плейсхолдеров в строковых полях

BaseKeyboard.export(value) # строки для сложения или None для неподдерживаемых значений
```
