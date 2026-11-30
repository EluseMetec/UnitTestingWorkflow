from enum import Enum, auto
from math import isfinite


def _finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float")
    try:
        value = float(value)
    except OverflowError:
        raise ValueError(f"{name} must be finite") from None
    if not isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


class AxisState(Enum):
    DISABLED = auto()
    ENABLED = auto()
    ERROR = auto()


class AxisBase:
    def __init__(self) -> None:
        self._state = AxisState.DISABLED
        self._error = None

    @property
    def state(self) -> AxisState:
        return self._state

    @property
    def error(self) -> str | None:
        return self._error

    def enable(self) -> None:
        if self.state is AxisState.ERROR:
            raise RuntimeError("Reset the axis before enabling it")
        self._state = AxisState.ENABLED

    def disable(self) -> None:
        if self.state is AxisState.ENABLED:
            self._state = AxisState.DISABLED

    def set_error(self, message: str) -> None:
        if not isinstance(message, str):
            raise TypeError("Error message must be a string")
        if not message.strip():
            raise ValueError("Error message must contain text")
        self._error = message
        self._state = AxisState.ERROR

    def reset(self) -> None:
        self._error = None
        self._state = AxisState.DISABLED

    def _require_enabled(self) -> None:
        if self.state is not AxisState.ENABLED:
            raise RuntimeError("Axis must be enabled")


class PositionAxis(AxisBase):
    """Move immediately to targets within optional inclusive limits."""

    def __init__(
        self, *, min_position: float | None = None, max_position: float | None = None
    ) -> None:
        super().__init__()
        self._min_position = (
            None if min_position is None else _finite(min_position, "min_position")
        )
        self._max_position = (
            None if max_position is None else _finite(max_position, "max_position")
        )
        if (
            self._min_position is not None
            and self._max_position is not None
            and self._min_position > self._max_position
        ):
            raise ValueError("min_position must be less than or equal to max_position")
        self._position = 0.0

    @property
    def position(self) -> float:
        return self._position

    def _validate_motion_input(self, value: float, name: str) -> float:
        self._require_enabled()
        return _finite(value, name)

    def move_to(self, target: float) -> None:
        target = self._validate_motion_input(target, "target")
        if self._min_position is not None and target < self._min_position:
            raise ValueError("target is below min_position")
        if self._max_position is not None and target > self._max_position:
            raise ValueError("target is above max_position")
        self._position = target


class GearAxis(PositionAxis):
    """Follow an explicitly supplied master position using a fixed ratio."""

    def __init__(self, ratio: float = 1.0) -> None:
        super().__init__()
        self._ratio = _finite(ratio, "ratio")
        if self._ratio == 0.0:
            raise ValueError("ratio must be nonzero")

    @property
    def ratio(self) -> float:
        return self._ratio

    def follow(self, master_position: float) -> None:
        master_position = self._validate_motion_input(master_position, "master position")
        position = master_position * self.ratio
        self._position = _finite(position, "resulting position")
