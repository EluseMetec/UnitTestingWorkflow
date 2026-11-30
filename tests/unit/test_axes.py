import pytest

from automation_library import AxisBase, AxisState, GearAxis, PositionAxis


@pytest.mark.parametrize("axis_type", [AxisBase, PositionAxis, GearAxis])
def test_enable_disable_and_reset(axis_type):
    axis = axis_type()
    assert axis.state is AxisState.DISABLED
    assert axis.error is None
    axis.disable()
    assert axis.state is AxisState.DISABLED
    axis.enable()
    axis.enable()
    assert axis.state is AxisState.ENABLED
    axis.disable()
    assert axis.state is AxisState.DISABLED
    axis.enable()
    axis.reset()
    assert axis.state is AxisState.DISABLED


@pytest.mark.parametrize("axis_type", [AxisBase, PositionAxis, GearAxis])
@pytest.mark.parametrize("start_enabled", [False, True])
def test_fault_requires_reset(axis_type, start_enabled):
    axis = axis_type()
    if start_enabled:
        axis.enable()
    axis.set_error("Drive fault")
    assert axis.state is AxisState.ERROR
    assert axis.error == "Drive fault"
    # Regression guard for accidentally clearing a fault with disable().
    axis.disable()
    with pytest.raises(RuntimeError):
        axis.enable()
    assert axis.state is AxisState.ERROR
    assert axis.error == "Drive fault"
    axis.reset()
    assert axis.error is None
    assert axis.state is AxisState.DISABLED
    axis.enable()
    assert axis.state is AxisState.ENABLED


@pytest.mark.parametrize("message, error_type", [("", ValueError), (" ", ValueError), (1, TypeError)])
def test_invalid_error_message_preserves_state(message, error_type):
    axis = AxisBase()
    axis.enable()
    with pytest.raises(error_type):
        axis.set_error(message)
    assert axis.state is AxisState.ENABLED
    assert axis.error is None


@pytest.mark.parametrize("target", [-10.5, 0, 10.5])
def test_position_axis_moves_immediately(target):
    axis = PositionAxis()
    assert axis.position == 0.0
    axis.enable()
    axis.move_to(target)
    assert axis.position == target


@pytest.mark.parametrize("ratio, master, expected", [(1, 0, 0), (2, 3, 6), (-0.5, 4, -2)])
def test_gear_axis_follows_master(ratio, master, expected):
    axis = GearAxis(ratio)
    assert axis.position == 0.0
    axis.enable()
    axis.follow(master)
    assert axis.position == expected


@pytest.mark.parametrize(
    "axis_type, method", [(PositionAxis, "move_to"), (GearAxis, "follow")]
)
def test_motion_rejected_until_enabled_and_position_survives_reset(axis_type, method):
    axis = axis_type()
    command = getattr(axis, method)
    with pytest.raises(RuntimeError):
        command(2)
    assert axis.position == 0.0
    axis.enable()
    command(3)
    axis.set_error("Fault")
    with pytest.raises(RuntimeError):
        command(2)
    axis.reset()
    assert axis.position == 3.0
    with pytest.raises(RuntimeError):
        command(2)
    assert axis.position == 3.0


@pytest.mark.parametrize("axis_type, method", [(PositionAxis, "move_to"), (GearAxis, "follow")])
@pytest.mark.parametrize(
    "value, error_type", [(float("nan"), ValueError), (float("inf"), ValueError), (True, TypeError), ("1", TypeError)]
)
def test_invalid_motion_preserves_position(axis_type, method, value, error_type):
    axis = axis_type()
    axis.enable()
    command = getattr(axis, method)
    command(4)
    with pytest.raises(error_type):
        command(value)
    assert axis.position == 4.0


@pytest.mark.parametrize("ratio", [0.0, -0.0, float("nan"), float("-inf")])
def test_invalid_gear_ratios(ratio):
    with pytest.raises(ValueError):
        GearAxis(ratio)


def test_gear_overflow_preserves_position():
    axis = GearAxis(2)
    axis.enable()
    axis.follow(1)
    with pytest.raises(ValueError):
        axis.follow(1e308)
    assert axis.position == 2.0
