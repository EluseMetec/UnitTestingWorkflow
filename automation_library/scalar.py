from .axes import _finite


class Scalar:
    """Linearly map a closed input interval to an output interval."""

    def __init__(
        self, input_min: float, input_max: float, output_min: float, output_max: float
    ) -> None:
        self._input_min = _finite(input_min, "input minimum")
        self._input_max = _finite(input_max, "input maximum")
        self._output_min = _finite(output_min, "output minimum")
        self._output_max = _finite(output_max, "output maximum")
        if self._input_min >= self._input_max:
            raise ValueError("input minimum must be less than input maximum")
        self._input_span = _finite(self._input_max - self._input_min, "input span")

    def scale(self, value: float) -> float:
        value = _finite(value, "input")
        if not self._input_min <= value <= self._input_max:
            raise ValueError("input is outside the configured interval")
        if value == self._input_min:
            return self._output_min
        if value == self._input_max:
            return self._output_max
        if self._output_min == self._output_max:
            return self._output_min
        fraction = (value - self._input_min) / self._input_span
        return (1.0 - fraction) * self._output_min + fraction * self._output_max
