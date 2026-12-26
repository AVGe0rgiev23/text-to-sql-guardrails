from shopsql import config


def test_limits_are_positive():
    assert config.MAX_QUESTION > 0
    assert config.MAX_ROWS > 0
    assert config.TIMEOUT_SECONDS > 0
