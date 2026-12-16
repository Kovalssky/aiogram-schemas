# aiogram-schemas

[Русская версия](README.ru.md)

Declarative keyboard schemas for aiogram 3.x built on Pydantic models.

## Requirements

- Python `>=3.12`
- `aiogram>=3.0.0`
- `pydantic>=2.14.4`
- `typing-extensions>=4.16.0`

## Installation

```bash
uv add aiogram-schemas
# or
pip install aiogram-schemas
```

For a local checkout:

```bash
uv sync
```

## Public API

The top-level package exports five names:

```python
from aiogram_schemas import (
    BaseInlineKeyboard,
    BaseReplyKeyboard,
    InlineButton,
    ReplyButton,
    Row,
)
```

| Symbol | Signature | Description |
| --- | --- | --- |
| `InlineButton` | `InlineButton(text: str, callback_data: str \| None = None, **kwargs)` | Declarative inline button built on `aiogram.types.InlineKeyboardButton`. |
| `ReplyButton` | `ReplyButton(text: str, **kwargs)` | Declarative reply button built on `aiogram.types.KeyboardButton`. |
| `Row` | `Row(*buttons, **named_buttons)` | Groups buttons into one keyboard row. |
| `BaseInlineKeyboard` | `BaseInlineKeyboard(**kwargs)` | Declarative `InlineKeyboardMarkup` with `+` support. |
| `BaseReplyKeyboard` | `BaseReplyKeyboard(**kwargs)` | Declarative `ReplyKeyboardMarkup` with `+` support; `resize_keyboard=True` by default. |

### Extension points

Additional classes are available from submodules:

```python
from aiogram_schemas.schemas import BaseButton, BaseKeyboard, ButtonType
from aiogram_schemas.errors import ButtonValidationError
from aiogram_schemas.inline.schemas import BaseInlineKeyboard, InlineButton
from aiogram_schemas.reply.schemas import BaseReplyKeyboard, ReplyButton
```

- `BaseButton` — base model for buttons; provides `identifier` and `get_placeholders()`.
- `BaseKeyboard` — generic base for keyboards; collects rows, resolves placeholders and provides `export()`.
- `ButtonType` — type alias for `BaseButton | InlineKeyboardButton | KeyboardButton`.
- `ButtonValidationError` — custom `ValueError` defined in `aiogram_schemas.errors`.

## Declarative keyboards

Declare buttons as class attributes:

- one `InlineButton` or `ReplyButton` attribute creates a row with one button;
- one `Row(...)` creates a row with several buttons;
- a `tuple` of buttons also creates one row.

Native markup fields can be passed to the constructor: `force_reply`, `one_time_keyboard`, `selective`, `input_field_placeholder`, `is_persistent`, and others.

Placeholder names use Python identifiers: `{name}`. Each detected placeholder must be supplied as a keyword argument; unknown keyword arguments are rejected.

```python
from aiogram_schemas import BaseInlineKeyboard, InlineButton

class ArticleMenu(BaseInlineKeyboard):
    open_article = InlineButton(
        text="Open {title}",
        callback_data="article:{article_id}",
    )

markup = ArticleMenu(title="Docs", article_id=42)
# markup.inline_keyboard[0][0].text == "Open Docs"
# markup.inline_keyboard[0][0].callback_data == "article:42"
```

### Inline keyboard

```python
from aiogram_schemas import BaseInlineKeyboard, InlineButton, Row

class BackMenu(BaseInlineKeyboard):
    back = InlineButton(text="{label}", callback_data="back")

class MainMenu(BaseInlineKeyboard):
    settings = InlineButton(text="Settings", callback_data="settings")
    profile = Row(
        profile_btn=InlineButton(text="Profile", callback_data="profile"),
        wallet_btn=InlineButton(text="Wallet", callback_data="wallet"),
    )

main = MainMenu()
back = BackMenu(label="Back")

await message.answer("Main menu", reply_markup=main + back)
```

### Reply keyboard

```python
from aiogram_schemas import BaseReplyKeyboard, ReplyButton, Row

class ReplyMenu(BaseReplyKeyboard):
    info = ReplyButton(text="Info")
    contacts = Row(
        phone=ReplyButton(text="Phone", request_contact=True),
        location=ReplyButton(text="Location", request_location=True),
    )

await message.answer("Menu", reply_markup=ReplyMenu(one_time_keyboard=True))
```

## Composition

`BaseInlineKeyboard` and `BaseReplyKeyboard` implement `__add__` and `__radd__`. The left operand goes first; `__radd__` supports expressions such as `builder + SchemaKeyboard()`.

`BaseKeyboard.export()` accepts:

- `InlineKeyboardBuilder` / `ReplyKeyboardBuilder`;
- `InlineKeyboardMarkup` / `ReplyKeyboardMarkup`;
- `Row` or a `tuple` of buttons;
- a single `InlineButton`, `ReplyButton`, `InlineKeyboardButton` or `KeyboardButton`.

The result of addition is a plain aiogram `InlineKeyboardMarkup` or `ReplyKeyboardMarkup`.

```python
from aiogram.utils.keyboard import InlineKeyboardBuilder

builder = InlineKeyboardBuilder()
builder.button(text="Dynamic", callback_data="dynamic")

markup = MainMenu() + builder
markup = builder + MainMenu()  # dynamic row first
```

## Button fields

`InlineButton` forwards all `InlineKeyboardButton` fields, including `url`, `callback_data`, `web_app`, `login_url`, `switch_inline_query`, `switch_inline_query_current_chat`, `switch_inline_query_chosen_chat`, `copy_text`, `callback_game`, `pay` and `disabled`.

`ReplyButton` forwards all `KeyboardButton` fields, including `request_contact`, `request_location`, `request_poll`, `request_users`, `request_chat`, `request_managed_bot`, `web_app` and `request_user`.

Placeholders are resolved in all string fields of a button, not only in `text`.

## Helpers

```python
button.identifier          # owner and attribute name, or button text
button.get_placeholders()  # set of placeholder names found in string fields

BaseKeyboard.export(value) # rows for +, or None for unsupported values
```
