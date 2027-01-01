import screener


def _entry(iv_hv=1.1, days_away="30d", **extra):
    e = {
        "iv_hv_ratio": iv_hv,
        "earnings": {"days_away": days_away},
    }
    e.update(extra)
    return e


def test_flag_reasons_price_below_target():
    entry = _entry(price=12.0, target_below=12.5)
    assert "below PT $12.50" in screener.flag_reasons(entry)


def test_flag_reasons_price_at_target():
    entry = _entry(price=12.5, target_below=12.5)
    assert "below PT $12.50" in screener.flag_reasons(entry)


def test_flag_reasons_price_above_target():
    entry = _entry(price=13.0, target_below=12.5)
    assert screener.flag_reasons(entry) == []


def test_flag_reasons_target_missing():
    entry = _entry(price=10.0)
    assert screener.flag_reasons(entry) == []


def test_flag_reasons_target_with_other_flags():
    entry = _entry(iv_hv=1.7, price=10.0, target_below=11.0)
    reasons = screener.flag_reasons(entry)
    assert "IV/HV 1.70x" in reasons
    assert "below PT $11.00" in reasons
