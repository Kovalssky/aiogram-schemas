from typing import Any

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram_schemas.schemas import BaseButton, BaseKeyboard


class InlineButton(InlineKeyboardButton, BaseButton):
    def __init__(self, text: str, callback_data: str | None= None, **kwargs):
        super().__init__(text=text, callback_data=callback_data, **kwargs)



class BaseInlineKeyboard(InlineKeyboardMarkup, BaseKeyboard[InlineKeyboardButton]):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def __add__(self, other: Any) -> InlineKeyboardMarkup:
        other_rows = self.export(other)
        if other_rows is None:
            return NotImplemented
        return InlineKeyboardMarkup(inline_keyboard=[*self.inline_keyboard, *other_rows])
    def __radd__(self, other):
        other_rows = self.export(other)
        if other_rows is None:
            return NotImplemented
        return InlineKeyboardMarkup(inline_keyboard=[*other_rows, *self.inline_keyboard])
