import importlib.util
from pathlib import Path

from from_scratch import Bike, Rental, announce, requires_paid


TEST_SUITE_NAME = "From Scratch Tests"


def test_announce_prints_before_the_function_runs(capsys):
    """announce - it prints 'calling' and the function's own name"""
    @announce
    def dock(serial):
        return f"{serial} docked"

    dock("A1")

    assert "calling dock" in capsys.readouterr().out, \
        "Print 'calling ' followed by func.__name__."


def test_announce_returns_the_original_result():
    """announce - the wrapper hands back what the function returned"""
    @announce
    def dock(serial):
        return f"{serial} docked"

    assert dock("A1") == "A1 docked", \
        "wrapper must return func(...), not just call it."


def test_announce_is_not_tied_to_one_function():
    """announce - it wraps any one-argument function"""
    @announce
    def release(serial):
        return f"{serial} released"

    assert release("B7") == "B7 released"


def test_announce_returns_a_function():
    """announce - it returns the wrapper rather than calling it"""
    def plain(serial):
        return "ok"

    decorated = announce(plain)

    assert callable(decorated), "Return wrapper itself, with no parentheses."
    assert decorated("A1") == "ok"


import pytest



def rental():
    return Rental(Bike("A1", "Grand Army", needs_repair=False))


def test_a_rental_starts_reserved():
    """Rental - __init__ holds the bike and the first status"""
    booked = rental()

    assert booked.status == "reserved"
    assert booked.bike.serial == "A1"


def test_paying_moves_the_status():
    """Rental - pay is not guarded, so it runs from reserved"""
    booked = rental()
    booked.pay()

    assert booked.status == "paid"


def test_collecting_an_unpaid_rental_is_refused():
    """requires_paid - collect raises ValueError from the wrong status"""
    with pytest.raises(ValueError):
        rental().collect()


def test_a_refused_collect_changes_nothing():
    """requires_paid - the guard raises before the method body runs"""
    booked = rental()

    with pytest.raises(ValueError):
        booked.collect()

    assert booked.status == "reserved", \
        "Raise before calling the method, so the body never moves the status."


def test_collecting_a_paid_rental_works():
    """requires_paid - the method runs and its result comes back"""
    booked = rental()
    booked.pay()

    assert booked.collect() == "A1 collected"
    assert booked.status == "collected"


def test_the_decorator_can_guard_any_method():
    """requires_paid - it reads self.status, so it is not tied to collect"""
    class Refund:
        def __init__(self):
            self.status = "reserved"

        @requires_paid
        def refund(self):
            return "refunded"

    with pytest.raises(ValueError):
        Refund().refund()


COLLECT_TESTS = Path(__file__).parent.parent / "my_tests" / "test_collect_guard.py"


def paid_only(method):
    def wrapper(self):
        if self.status != "paid":
            raise ValueError(f"{method.__name__} needs a paid rental.")
        return method(self)
    return wrapper


class WorkingRental:
    def __init__(self, bike):
        self.bike = bike
        self.status = "reserved"

    def pay(self):
        self.status = "paid"

    @paid_only
    def collect(self):
        self.status = "collected"
        return f"{self.bike.serial} collected"


class RentalWithoutTheGuard(WorkingRental):
    def collect(self):
        self.status = "collected"
        return f"{self.bike.serial} collected"


def collects_then_refuses(method):
    def wrapper(self):
        result = method(self)
        if self.status != "paid":
            raise ValueError(f"{method.__name__} needs a paid rental.")
        return result
    return wrapper


class RentalThatCollectsBeforeRefusing(WorkingRental):
    @collects_then_refuses
    def collect(self):
        self.status = "collected"
        return f"{self.bike.serial} collected"


def your_collect_test(name, rental_class, monkeypatch):
    """One of the fellow's collect tests, set to run against the given rental class.

    Their file imports Rental from from_scratch. Replacing that name in the
    loaded file grades the test itself, whatever state their own Rental is in.
    """
    spec = importlib.util.spec_from_file_location("your_collect_tests", COLLECT_TESTS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "Rental", rental_class)
    test = getattr(module, name, None)
    assert test is not None, f"Keep the name {name} for your test in {COLLECT_TESTS.name}."
    return test


def test_your_refusal_test_catches_a_rental_without_the_guard(monkeypatch):
    """Your tests - the refusal test passes on a working rental and fails on one with no guard"""
    name = "test_collecting_an_unpaid_rental_is_refused"

    your_collect_test(name, WorkingRental, monkeypatch)()

    broken_test = your_collect_test(name, RentalWithoutTheGuard, monkeypatch)
    # pytest.raises reports a missing error with its own exception, not AssertionError.
    try:
        broken_test()
    except (AssertionError, pytest.fail.Exception):
        return
    pytest.fail("Your test passed against a rental whose collect() has no guard, so it would not catch a missing @requires_paid.")


def test_your_unchanged_status_test_catches_a_guard_that_runs_the_method_first(monkeypatch):
    """Your tests - the unchanged-status test passes on a working rental and fails when the guard runs collect() before it raises"""
    name = "test_a_refused_collect_leaves_the_status_unchanged"

    your_collect_test(name, WorkingRental, monkeypatch)()

    broken_test = your_collect_test(name, RentalThatCollectsBeforeRefusing, monkeypatch)
    try:
        broken_test()
    except (AssertionError, pytest.fail.Exception):
        return
    pytest.fail("Your test passed against a rental whose guard runs collect() before raising, so it would not catch a refusal that leaves the status moved.")
