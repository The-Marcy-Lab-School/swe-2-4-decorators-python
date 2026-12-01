import ast
import inspect
import textwrap


def attributes_set_on(instance):
    """The attribute names stored on this instance rather than on its class.

    An attribute written in the class body is shared by every instance, so it
    does not appear here. One assigned to self in __init__ does.
    """
    return set(vars(instance))


def assigns_in_class_body(cls):
    """The names assigned directly in a class body, read with the ast module.

    The source is parsed rather than searched as text, so a name mentioned in a
    comment or a docstring never counts.
    """
    source = textwrap.dedent(inspect.getsource(cls))
    body = ast.parse(source).body[0].body
    names = set()
    for node in body:
        if isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names

def code_of(func):
    """A function's source with its comments and docstring removed.

    A test that bans a substring has to look at code only. Reading raw source
    fails a fellow who mentions the banned thing in a comment -- "no isinstance
    here" would fail a check for "isinstance" -- which is a correct answer
    rejected for its prose.
    """
    source = textwrap.dedent(inspect.getsource(func))
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr)
                    and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                node.body = body[1:] or [ast.Pass()]
    return ast.unparse(ast.fix_missing_locations(tree))

def as_written(module, name, cls=None):
    """One function's body as it appears in the file, with decorators ignored.

    Reading a decorated function at runtime gives you the wrapper, so its own
    body is out of reach. Parsing the file instead shows what the fellow wrote,
    and works whatever shape their decorator took -- a closure, a class with
    __call__, or functools.wraps on top of either.
    """
    tree = ast.parse(inspect.getsource(module))
    scope = tree.body
    if cls is not None:
        scope = next(n.body for n in tree.body
                     if isinstance(n, ast.ClassDef) and n.name == cls)
    found = next((n for n in scope
                  if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                  and n.name == name), None)
    assert found is not None, f"Keep a function named {name}."
    return "\n".join(ast.unparse(stmt) for stmt in found.body)


from modify import Membership, Station, audit, dock, release, repair, requires_status, van_report, move_bike
import modify


TEST_SUITE_NAME = "Modify Tests"


import pytest


def test_every_result_is_unchanged():
    """audit - a refactor, so the three answers must not move"""
    assert dock("A1") == "A1 docked"
    assert release("A1") == "A1 released"
    assert repair("A1") == "A1 sent for repair"


def test_the_lines_still_print_around_the_work(capsys):
    """audit - start before, done after"""
    dock("A1")
    out = capsys.readouterr().out

    assert "start dock" in out
    assert "done dock" in out
    assert out.index("start dock") < out.index("done dock"), \
        "Print start before calling the function and done after it returns."


def test_audit_reads_the_name_off_the_function(capsys):
    """audit - it works on a function it was never told about"""
    @audit
    def inspect_frame(serial):
        return serial

    inspect_frame("A1")
    out = capsys.readouterr().out

    assert "start inspect_frame" in out
    assert "done inspect_frame" in out


def test_the_printing_left_the_three_bodies():
    """audit - each function's body is only its own work now"""
    for name in ("dock", "release", "repair"):
        body = as_written(modify, name)
        assert "print" not in body, \
            f"Take the printing out of {name} and put @audit on it instead."


def test_a_membership_still_activates_and_cancels():
    """Membership - pending, then active, then cancelled"""
    member = Membership("Ana")

    assert member.status == "pending"
    assert member.activate() == "Ana is active"
    assert member.status == "active"
    assert member.cancel() == "Ana cancelled"
    assert member.status == "cancelled"


def test_each_method_still_refuses_from_the_wrong_status():
    """Membership - the two rules did not change"""
    with pytest.raises(ValueError):
        Membership("Ana").cancel()

    active = Membership("Ben")
    active.activate()
    with pytest.raises(ValueError):
        active.activate()


def test_a_refused_call_leaves_the_status_alone():
    """Membership - the guard raises before the method body runs"""
    member = Membership("Ana")

    with pytest.raises(ValueError):
        member.cancel()

    assert member.status == "pending"


def test_the_checks_left_the_two_methods():
    """Membership - neither method still carries its own status check"""
    for name in ("activate", "cancel"):
        body = as_written(modify, name, cls="Membership")
        assert "raise" not in body, \
            f"{name} should not raise. @requires_status(...) does that now."
        assert "self.status !=" not in body, \
            f"{name} should not test the status. @requires_status(...) does that now."


def test_a_full_station_refuses_by_raising():
    """Station - dock raises ValueError when there is no free dock"""
    station = Station("Borough Hall", capacity=1)
    station.dock("A1")

    with pytest.raises(ValueError):
        station.dock("B7")


def test_a_refused_dock_leaves_the_station_unchanged():
    """Station - the refused bike is not added"""
    station = Station("Borough Hall", capacity=1)
    station.dock("A1")

    with pytest.raises(ValueError):
        station.dock("B7")

    assert station.bikes == ["A1"]


def test_dock_no_longer_prints():
    """Station - the refusal is raised, not printed"""
    body = as_written(modify, "dock", cls="Station")
    assert "print" not in body, \
        "dock should raise its refusal rather than print it."


def test_a_station_with_room_still_docks():
    """Station - an allowed dock still adds the bike"""
    station = Station("Borough Hall", capacity=2)

    assert station.dock("A1") == "A1"
    assert station.bikes == ["A1"]


def test_a_refused_move_leaves_the_bike_where_it_was():
    """move_bike - a move to a full station loses no bike"""
    grand_army = Station("Grand Army", capacity=5)
    grand_army.dock("A1")
    borough_hall = Station("Borough Hall", capacity=1)
    borough_hall.dock("B7")

    with pytest.raises(ValueError):
        move_bike("A1", grand_army, borough_hall)

    assert grand_army.bikes == ["A1"], "A refused move must leave the bike at its first station."
    assert borough_hall.bikes == ["B7"]


def test_the_van_report_says_why_a_move_was_refused():
    """van_report - it returns the refusal's message instead of claiming the move happened"""
    grand_army = Station("Grand Army", capacity=5)
    grand_army.dock("A1")
    borough_hall = Station("Borough Hall", capacity=1)
    borough_hall.dock("B7")

    assert van_report("A1", grand_army, borough_hall) == "Borough Hall is full."


def test_the_van_report_still_reports_a_move():
    """van_report - an allowed move reads as before"""
    grand_army = Station("Grand Army", capacity=5)
    grand_army.dock("A1")
    borough_hall = Station("Borough Hall", capacity=5)

    assert van_report("A1", grand_army, borough_hall) == "A1 moved to Borough Hall."
    assert grand_army.bikes == []
    assert borough_hall.bikes == ["A1"]
