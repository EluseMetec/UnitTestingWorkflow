import pytest

from automation_library import GearAxis, PositionAxis, Scalar


def test_scaled_command_drives_master_and_geared_follower():
    scalar = Scalar(0, 100, -10, 10)
    master = PositionAxis()
    follower = GearAxis(-2)
    master.enable()
    follower.enable()

    for command, expected in [(0, 20), (75, -10), (100, -20)]:
        master.move_to(scalar.scale(command))
        follower.follow(master.position)
        assert follower.position == expected


def test_follower_recovers_and_uses_latest_master_position():
    master = PositionAxis()
    follower = GearAxis(3)
    master.enable()
    follower.enable()
    master.move_to(2)
    follower.follow(master.position)
    follower.set_error("Follower fault")
    master.move_to(5)

    with pytest.raises(RuntimeError):
        follower.follow(master.position)
    assert follower.position == 6.0

    follower.reset()
    follower.enable()
    follower.follow(master.position)
    assert follower.position == 15.0
