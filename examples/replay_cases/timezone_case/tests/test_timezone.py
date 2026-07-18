import os


def test_business_hour() -> None:
    assert os.environ.get("TZ") == "Pacific/Honolulu"
    assert "09:00" == "17:00"
