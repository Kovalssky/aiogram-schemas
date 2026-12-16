from typing import Any

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton

from aiogram_schemas.schemas import BaseButton, BaseKeyboard


class ReplyButton(KeyboardButton, BaseButton):
    _allow_empty_action = True
    def __init__(self, text: str, **kwargs):
        super().__init__(text=text, **kwargs)

class BaseReplyKeyboard(ReplyKeyboardMarkup, BaseKeyboard[KeyboardButton]):
    def __init__(self, **kwargs: Any) -> None:
        kwargs.setdefault("resize_keyboard", True)
        super().__init__(**kwargs)

    def __add__(self, other: Any) -> ReplyKeyboardMarkup:
        other_rows = self.export(other)
        if other_rows is None:
            return NotImplemented
        return ReplyKeyboardMarkup(
            keyboard=[*self.keyboard, *other_rows],
            resize_keyboard=self.resize_keyboard,
            one_time_keyboard=self.one_time_keyboard,
            input_field_placeholder=self.input_field_placeholder,
            selective=self.selective,
            is_persistent=self.is_persistent,

        )
    def __radd__(self, other):
        other_rows = self.export(other)
        if other_rows is None:
            return NotImplemented
        return ReplyKeyboardMarkup(
            keyboard=[*other_rows, *self.keyboard],
            resize_keyboard=self.resize_keyboard,
            one_time_keyboard=self.one_time_keyboard,
            input_field_placeholder=self.input_field_placeholder,
            selective=self.selective,
            is_persistent=self.is_persistent,
        )