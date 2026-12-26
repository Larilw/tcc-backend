from datetime import UTC, datetime, timedelta

from app.auth.lockout import LockoutPolicy

NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
POLICY = LockoutPolicy(
    max_failures=5, window=timedelta(minutes=15), duration=timedelta(minutes=15)
)


def _failures(*minutes: int) -> list[datetime]:
    return [NOW + timedelta(minutes=m) for m in minutes]


def test_five_failures_in_window_block():
    assert POLICY.is_blocked(_failures(0, 1, 2, 3, 14), NOW + timedelta(minutes=15))


def test_four_failures_do_not_block():
    assert not POLICY.is_blocked(_failures(0, 1, 2, 3), NOW + timedelta(minutes=4))


def test_five_failures_spread_beyond_window_do_not_block():
    assert not POLICY.is_blocked(
        _failures(0, 5, 10, 14, 16), NOW + timedelta(minutes=17)
    )


def test_block_ends_15_minutes_after_last_failure():
    failures = _failures(0, 1, 2, 3, 4)

    assert POLICY.is_blocked(failures, NOW + timedelta(minutes=18, seconds=59))
    assert not POLICY.is_blocked(failures, NOW + timedelta(minutes=19))


def test_single_failure_after_block_does_not_block_again():
    assert not POLICY.is_blocked(
        _failures(0, 4, 4, 4, 4, 19), NOW + timedelta(minutes=19)
    )
