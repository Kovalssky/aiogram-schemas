from itertools import chain
from string import Formatter
from typing import Any, ClassVar, Iterator, TypeAlias, Union, TypeVar, Generic

from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from typing_extensions import Self

from aiogram.types import InlineKeyboardButton, KeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from pydantic import ConfigDict, BaseModel, model_validator, PrivateAttr

_VAR_PATTERN = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
ButtonType: TypeAlias = Union["BaseButton", InlineKeyboardButton, KeyboardButton]
BtnT = TypeVar("BtnT", bound=ButtonType)

class BaseButton(BaseModel):
    _allow_empty_action: ClassVar[bool] = False
    _ignored_fields: ClassVar[set[str]] = {"text"}

    _attr_name: str | None = PrivateAttr(default=None)
    _owner_name: str | None = PrivateAttr(default=None)

    def __set_name__(self, owner: type, name: str):
        self._owner_name = owner.__name__
        self._attr_name = name

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        cls._actions_fields = tuple(
            name for name in cls.model_fields if name not in cls._ignored_fields
        )

    @property
    def identifier(self) -> str | None:
        if self._owner_name and self._attr_name:
            return f"{self._owner_name}.{self._attr_name}"
        return self._attr_name or getattr(self, "text", "unknown")

    def get_placeholders(self) -> set[str]:
        vars_found: set[str] = set()

        for field_name in self.__class__.model_fields:
            value = getattr(self, field_name)
            if isinstance(value, str):
                vars_found.update(_VAR_PATTERN.findall(value))
        return vars_found


class Row:
    def __init__(self, *args_buttons: Any, **kwargs_buttons: Any):
        self.buttons: dict[str, ButtonType] = {}
        indexed_args = ((f"_{i}", btn) for i, btn in enumerate (args_buttons))
        for name, btn in chain(indexed_args, kwargs_buttons.items()):
            if not isinstance(btn, BaseButton):
                raise TypeError(f"Row expects InlineButton/ReplyButton instances, got {type(btn).__name__}")
            btn._attr_name = name
            self.buttons[name] = btn

    def __set_name__(self, owner: type, name: str):
        for btn in self.buttons.values():
            btn._owner_name = f"{owner.__name__}.{name}"

    def __iter__(self) -> Iterator[ButtonType]:
        return iter(self.buttons.values())

class BaseKeyboard(BaseModel, Generic[BtnT]):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        ignored_types=(Row, BaseButton, InlineKeyboardButton, KeyboardButton, tuple),
    )
    _keyboard_rows: ClassVar[list[list[BtnT]]] = []
    _required_vars: set[str] = set()


    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        rows: list[list[BtnT]] = []
        required: set[str] = set()

        for attr_value in cls.__dict__.values():
            if attr_value.startswith("__"): continue
            elif isinstance(attr_value, BaseButton):
                rows.append([attr_value])
                required.update(attr_value.get_placeholders())
            elif isinstance(attr_value, (Row, tuple)):
                buttons = list(attr_value)
                rows.append(buttons)
                for btn in buttons:
                    if isinstance(btn, BaseButton):
                        required.update(btn.get_placeholders())
        cls._keyboard_rows = rows
        cls._required_vars = required

    def __init__(self, **kwargs: Any) -> None:
        native_fields = self.__class__.model_fields.keys()
        native_kwargs = {k: v for k, v in kwargs.items() if k in native_fields}
        context = {k: v for k, v in kwargs.items() if k not in native_kwargs}

        missing = self._required_vars - context.keys()
        if missing:
            raise TypeError(f"{self.__class__.__name__}() missing required variables: {', '.join(sorted(missing))}")
        unexpected = context.keys() - self._required_vars
        if unexpected:
            raise TypeError(f"{self.__class__.__name__}() got unexpected keyword arguments: {', '.join(sorted(unexpected))}")

        rows = [
            [
                btn.model_copy(update={
                    f: _VAR_PATTERN.sub(lambda match: str(context[match.group(1)]), val)
                    for f in btn.__class__.model_fields
                    if isinstance(val := getattr(btn, f), str) and "{" in val
                })
                if isinstance(btn, BaseButton) and context else btn
                for btn in row
        ]
                for row in self._keyboard_rows
        ]

        field_name = "inline_keyboard" if "inline_keyboard" in native_fields else "keyboard"
        super().__init__(**{field_name: rows}, **native_kwargs)

    @staticmethod
    def export(other: Any) -> list[list[Any]] | None:
        if isinstance(other, (InlineKeyboardBuilder, ReplyKeyboardBuilder)):
            return BaseKeyboard.export(other.as_markup())
        if isinstance(other, InlineKeyboardMarkup):
            return [list(row) for row in other.inline_keyboard]
        if isinstance(other, ReplyKeyboardMarkup):
            return [list(row) for row in other.keyboard]

        if isinstance(other, (tuple, Row, list)):
            return [list(other)]
        if isinstance(other, (BaseButton, InlineKeyboardButton, KeyboardButton)):
            return [[other]]
        return None

