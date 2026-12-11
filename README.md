# Decorators

Wrap a function so extra code runs around it, and wrap a method so it refuses to run at the wrong moment.

**Practicing:** decorators, `@` syntax, wrapping a function, returning the wrapper, reusable refusal, decorator factories, refusing by raising, testing a refusal

- [AI Use on This Assignment](#ai-use-on-this-assignment)
- [Setup](#setup)
- [Before You Start](#before-you-start)
  - [Syntax to recognize](#syntax-to-recognize)
- [From Scratch](#from-scratch)
  - [Question 1: `announce`](#question-1-announce)
  - [Question 2: `requires_paid` and `Rental`](#question-2-requires_paid-and-rental)
  - [Question 3: Testing the Collect Guard](#question-3-testing-the-collect-guard)
- [Modify](#modify)
  - [Question 4: `audit`](#question-4-audit)
  - [Question 5: `Membership`](#question-5-membership)
  - [Question 6: `Station`](#question-6-station)
- [Debug](#debug)
  - [Question 7: `logged`](#question-7-logged)
  - [Question 8: `require_rentable`](#question-8-require_rentable)
- [Submitting](#submitting)
- [Good luck!](#good-luck)

## AI Use on This Assignment

**Tutor mode, for this whole quarter.** The AI explains, questions, quizzes,
and critiques, and you write every line you submit. Quarter 1 is where you
build the habit of writing code by hand; asking an AI to write it for you
comes later, in Quarter 2, where the job becomes judging code rather than
producing it.

For this assignment that means asking it why a wrapper can still reach a
variable after the function around it has returned, or having it quiz you on
what `@announce` does to the name of the function below it until you can say
it without looking. Ask it a hundred questions — that is the whole point. What
you do not do is ask it for the answer. Paste this at the start of a chat and
it will hold for the rest of the conversation:

> You are acting as a tutor. Your job is to explain what this coding question
> is asking, clarify confusing wording, and highlight the relevant concepts I
> need to know — but do not provide the full solution or code that directly
> answers the question. Instead, rephrase the problem in simpler terms,
> identify what is being tested, and suggest what steps or thought processes
> might help. Ask me guiding questions to make sure I am thinking critically.
> Do not write the final function, algorithm, or code implementation.

You own every line you submit, and you will be asked to explain it.

## Setup

Clone your repository in `development/mod-2` and then `cd` into it. Set up
your virtual environment and make a draft branch before you start.

```sh
git clone [your_repo]
cd [your_repo]
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
git checkout -b draft
```

Run `pytest` to test the entire assignment. To run one question, pass part of
its name: `pytest -k announce`. Every push runs the tests on GitHub and reports
which ones passed in the **Actions** tab.

Push before it is finished. Your instructor grades this against the rubric,
not against the test count, so treat submitting as a checkpoint rather than a
finish line and come back to improve it.

When you are done working on this assignment, turn off your virtual
environment by running:

```sh
deactivate
```

## Before You Start

Skim this section before you read the lessons, so you know what to look for in them. Classes, inheritance, properties, higher-order functions and closures are all assumed here. The new material is the **decorator**, a function that wraps another function so that extra code runs around it, and the decorator that **refuses**, which checks a rule before it lets the method it guards run.

This assignment has three sections:

1. From Scratch
2. Modify
3. Debug

<details>
<summary><strong>Ideas to look for</strong> — the ideas behind the questions, if you want them up front</summary>

Each question depends on one or more of these ideas. Part of the work is
deciding which.

| Idea                                                                                                                                                                                                                                                                               | Lesson              |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
| A function defined inside another function keeps access to the outer function's variables, and keeps it after the outer function has returned. That is a **closure**, and every decorator's wrapper is one: it keeps the function the decorator was given.                         | 2.6                 |
| Each call to the outer function makes a **new** closure with its own copy of those variables, so two methods decorated the same way each get their own wrapper.                                                                                                                    | 2.6                 |
| A **decorator** is a function that takes a function and returns a replacement for it. `@announce` above a definition means `dock = announce(dock)`.                                                                                                                                | 2.7                 |
| The decorator must `return wrapper`. Forgetting it binds the name to `None`, and calling it raises `'NoneType' object is not callable`.                                                                                                                                            | 2.7                 |
| The wrapper must `return func(...)`. Forgetting it makes every decorated function return `None`, with no error at all.                                                                                                                                                             | 2.7                 |
| A decorator on a **method** receives the instance as the wrapper's first argument, so the wrapper can read `self.status` before deciding whether to let the call through.                                                                                                          | 2.7                 |
| A decorator is a **reusable refusal**. One decorator named for the rule it enforces beats the same `if` copied into every method, where forgetting it once lets an invalid change through silently.                                                                                | 2.7                 |
| Raise **before** calling the method, so a refused call leaves the object exactly as it was. The order of those two lines is the whole guarantee.                                                                                                                                   | 2.7                 |
| A `ValueError` that is raised stops the function that raised it and every function that called it, unless one of those functions catches it with `try` and `except ValueError`.                                                                                                    | 1.5, 1.10           |
| A **decorator factory** takes an argument and builds a decorator from it, so it is applied with parentheses: `@requires_status("paid")`. Missing them is legal Python that passes your method in as the argument.                                                                  | 2.7                 |
| A decorated function reports the **wrapper's** name, so `dock.__name__` is `"wrapper"` once `@announce` is on it. `functools.wraps` copies the original's name and docstring onto the wrapper and fixes this. You will see it in real code and you are not asked to write it here. | 2.7 Advanced Topics |

</details>

### Syntax to recognize

```python
def announce(func):                  # a decorator
    def wrapper(serial):
        print(f"calling {func.__name__}")
        return func(serial)          # return the result
    return wrapper                   # return the wrapper


def requires_status(status):         # a decorator factory
    def decorator(method):
        def wrapper(self):
            if self.status != status:
                raise ValueError(...)   # refuse before running
            return method(self)
        return wrapper
    return decorator


@announce                            # dock = announce(dock)
def dock(serial): ...

@requires_status("paid")             # note the parentheses
def check_in(self): ...


try:
    station.dock("A1")
except ValueError as error:          # runs only if dock() raised a ValueError
    print(error)                     # the message the error was raised with


def test_checking_in_before_paying_is_refused():
    maya = Reservation(1001, "Maya Rodriguez")

    with pytest.raises(ValueError):      # the test fails unless the indented call raises ValueError
        maya.check_in()

    assert maya.status == "reserved"     # the refusal changed nothing
```

## From Scratch

Write these functions and classes in `src/from_scratch.py`.

### Question 1: `announce`

Boro Bikes wants to see which operations ran, without editing every operation
to print something. A **decorator** adds behavior around a function while
leaving the function alone.

Write `announce`, a decorator that prints a line before the function runs and
then returns whatever the function returned, unchanged.

```python
@announce
def dock(serial):
    return f"{serial} docked"

dock("A1")
# prints: calling dock
# returns: "A1 docked"
```

**Requirements:**

- The printed line is `calling ` followed by the function's name. Every function knows its own name as `__name__`, so `announce` does not take the name as an argument.
- Calling the decorated function returns exactly what the original function returns.
- `announce` works on any function that takes one argument, not only on `dock`. A test checks this by wrapping a second function.

`@announce` above a definition is shorthand. It means `dock = announce(dock)` —
the name `dock` is rebound to whatever `announce` gave back.

### Question 2: `requires_paid` and `Rental`

A rental moves through statuses: `"reserved"`, then `"paid"`, then `"collected"`. A bike may only be collected once it has been paid for, and a refused collection leaves the rental exactly as it was.

Write a decorator called `requires_paid` that refuses the call unless the rental's status is `"paid"`, and a class called `Rental` that uses it.

| Write           | Does                                                                                                                                             |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `requires_paid` | A decorator. If the rental's status is not `"paid"`, raise `ValueError`. Otherwise run the method                                                |
| `Rental`        | `__init__` takes a bike and starts at status `"reserved"`. `pay()` moves it to `"paid"`. `collect()` is decorated, and moves it to `"collected"` |

```python
rental = Rental(Bike("A1", "Grand Army", needs_repair=False))
rental.status                    # "reserved"

rental.collect()                 # raises ValueError — not paid yet
rental.status                    # "reserved" — the method body never ran

rental.pay()
rental.status                    # "paid"
rental.collect()                 # returns "A1 collected"
rental.status                    # "collected"
```

**Requirements:**

- `Rental` stores the bike it was given in an attribute called `bike`.
- `collect()` returns the bike's serial followed by ` collected`, such as `"A1 collected"`.

**`Bike` is already written for you.**

The decorator wraps a **method**, so `wrapper`'s argument is the rental itself.
Call it `self`, read `self.status`, and pass it through to the method.

Raise `ValueError` **before** calling the method, so a refused call leaves the
object exactly as it was. A test checks that the status did not move.

This is the shape your project needs. One decorator per status, named for the
rule it enforces, is the difference between a rule written once and the same
`if` copied into every method that needs it — where forgetting it in one place
lets an invalid change through silently.

### Question 3: Testing the Collect Guard

Your `Rental` from Question 2 refuses to collect an unpaid rental, and that refusal makes two promises:

1. `collect()` raises a `ValueError`
2. afterwards the rental's status is still `"reserved"`

A guard clause can keep the first promise and break the second. A guard clause that calls the method before it checks the status still raises the `ValueError`, but by then the rental reads `"collected"`, and a rider has been handed a bike that nobody paid for.

Write two pytest tests that answer the questions "does a rental refuse to be collected before it is paid?" and "does a refused collection leave the status at `"reserved"`?" Write them in `my_tests/test_collect_guard.py`, which already imports `pytest`, `Bike` and `Rental` and names both tests for you.

| Write                                                  | Does                                                                                                                                     |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `test_collecting_an_unpaid_rental_is_refused()`        | Makes a `Rental`, calls `collect()` without paying, and uses `pytest.raises(ValueError)` to check that the call raises a `ValueError`    |
| `test_a_refused_collect_leaves_the_status_unchanged()` | Makes a `Rental`, calls `collect()` without paying inside `pytest.raises(ValueError)`, and asserts that its status is still `"reserved"` |

If you are stuck, the last example in [Syntax to recognize](#syntax-to-recognize) is a test of the same kind, written for a different class.

Run your tests with:

```sh
pytest my_tests
```

Both tests should pass once your `Rental` works. The assignment's own tests then check each of your tests twice: once against a rental that works, where it must pass, and once against a rental that breaks the promise it checks, where it must fail. The first test must fail against a rental whose `collect()` has no guard. The second test must fail against a rental whose guard calls `collect()` before it raises the `ValueError`, which is the mistake the first test cannot catch.

> Your tests go in `my_tests/` rather than `tests/` because `tests/` is replaced with the assignment's own tests when your work is graded, so anything you write there is lost.

## Modify

Change the code already in `src/modify.py`.

### Question 4: `audit`

Boro Bikes keeps an audit log. Every dock, release and repair prints one line when it starts and one line when it finishes, so staff can see which operations ran and whether each one finished.

Each of the three functions in `src/modify.py` prints its own pair of lines around its real work, so the same two `print()` calls are copied three times. An operation added later needs a fourth copy, and an operation written without one is missing from the log with no error to say so. Finish the `audit` decorator in `src/modify.py` and put it on all three.

When you are done, each function's body is only its own work, and every answer is unchanged.

```python
dock("A1")
# prints: start dock
# prints: done dock
# returns: "A1 docked"

release("A1")                    # returns "A1 released"
repair("A1")                     # returns "A1 sent for repair"
```

The printed lines use the function's own name, so `audit` works on a function it
has never seen. The lines are `start ` then the name, and `done ` then the name.

All three take one argument, so `wrapper` takes one and passes it through.

The "after" line has to print **after** the function runs but the result still
has to come back, so hold the result in a variable, print, then return it.

### Question 5: `Membership`

A Boro Bikes membership starts out `"pending"`. It becomes `"active"` once the first payment clears, and it can be `"cancelled"` only while it is active. A membership that is refused a change keeps the status it had.

`Membership` in `src/modify.py` checks its status by hand at the top of both of its methods, and the two checks differ only in the status each one requires. A method added later needs another copy of the check, and a method written without one lets a membership change from the wrong status with no error. `requires_status`, above the class, is already written. It is a **decorator factory**: it takes the status a method requires and builds a decorator for that status.

Use `requires_status` on `activate()` and `cancel()`, and delete the hand-written checks.

When you are done:

- `activate()` and `cancel()` each carry `@requires_status(...)`, and **neither contains an `if` or a `raise` any more**.
- Every answer is what it is now, and each refusal still raises `ValueError`.

```python
member = Membership("Ana")
member.status                    # "pending"

member.cancel()                  # raises ValueError: cancel needs a membership that is active, not pending.
member.status                    # "pending", unchanged

member.activate()                # returns "Ana is active"
member.cancel()                  # returns "Ana cancelled"
```

Read `requires_status` before you use it. It is one layer deeper than `requires_paid`: calling `requires_status("active")` returns a decorator, and that decorator then takes a method and returns a wrapper.

### Question 6: `Station`

A Boro Bikes station holds at most its capacity of bikes. Each night a van moves bikes from crowded stations to emptier ones. The van takes a bike out of its old station only after the new station has accepted it, so that a bike is never left out of every station (think about why that is...). After each move, the driver's screen shows one line: either where the bike went or why it stayed.

**The code in `src/modify.py` breaks both of those rules when the new station is full.** It takes the bike out of its old station anyway, so the bike ends up in neither station, and the driver's screen says that the move happened. As you read the three pieces of code below, look for the point where the refusal gets lost.

- `Station.dock()` adds a bike to a station. When the station is full, it refuses by printing a message and returning `None`.
- `move_bike()` docks the bike at its new station, and then takes it out of its old station.
- `van_report()` calls `move_bike()` and returns the line for the driver's screen.

Here the van tries to move bike A1 from Grand Army to Borough Hall, which is already full:

```python
grand_army = Station("Grand Army", capacity=5)
grand_army.dock("A1")
borough_hall = Station("Borough Hall", capacity=1)
borough_hall.dock("B7")

van_report("A1", grand_army, borough_hall)
# prints: Borough Hall is full.
# returns: "A1 moved to Borough Hall."

grand_army.bikes                 # []
borough_hall.bikes               # ["B7"]
```

Step by step, this is what happened:

1. `van_report()` called `move_bike()`, which called `borough_hall.dock("A1")`. Borough Hall is full, so `dock()` printed `Borough Hall is full.` and returned `None`.
2. Nothing told `move_bike()` that the bike was refused, so `move_bike()` went on to its next line and took A1 out of Grand Army.
3. Nothing told `van_report()` either, so it returned `"A1 moved to Borough Hall."`

Bike A1 is now in neither station, and the driver's screen says that it moved.

A refusal that raises a `ValueError` cannot be missed this way. A raised error stops the function that raised it, and then stops each function that called it, one after another, until one of them catches the error with `try` and `except`.

Change `dock()` so that it refuses by raising a `ValueError` instead of printing. Then change `van_report()` so that it catches the error and returns the error's message for the driver's screen. Starting from the same two stations, the same move then gives:

```python
van_report("A1", grand_army, borough_hall)   # returns "Borough Hall is full."

grand_army.bikes                             # ["A1"]
borough_hall.bikes                           # ["B7"]
```

**Requirements:**

- `dock()` raises a `ValueError` whose message is the one it prints now, such as `"Borough Hall is full."`, and it no longer prints anything.
- `move_bike()` lets the `ValueError` reach its caller, so it must not catch the error itself.
- `van_report()` still returns `"A1 moved to Borough Hall."` when a move happens.

## Debug

Fix the code in `src/debug.py`.

### Question 7: `logged`

A rental costs its hourly rate times the number of hours. Boro Bikes logs every price calculation, so `@logged` prints a line naming the function each time a price is worked out.

**The decorator in `src/debug.py` loses every price.** `@logged` prints its line and the function runs, but the caller gets `None`:

```python
rental_cost(3.00, 2)
# prints: logged rental_cost
# returns: None     <- should be 6.00
```

Nothing raises. The function ran, its line printed, and the answer vanished
between the function and the caller. Fix `logged` in `src/debug.py`.

```python
rental_cost(3.00, 2)             # 6.0
rental_cost(4.50, 4)             # 18.0
```

A decorator replaces the function with `wrapper`, so from the caller's side
`wrapper`'s return value **is** the function's return value. A `wrapper` that
calls `func(...)` and does not return the result returns `None`, because every
Python function with no `return` does.

This bug is quiet, which is what makes it worth meeting here. Nothing raises at
the point of the mistake. It surfaces later as a `None` in arithmetic or an
empty report, somewhere that has nothing to do with the decorator.

One word fixes it.

### Question 8: `require_rentable`

A trip cannot start on a bike that needs repair. `@require_rentable` guards `start()` to enforce that rule, and `start()` sets the trip's `started` attribute to `True`.

**The check inside `require_rentable` is written correctly, but calling `start()` fails for every trip, even one on a working bike:**

```python
Trip("A1", needs_repair=False).start()
# TypeError: 'NoneType' object is not callable
```

Read the message. Something that is `None` is being called. The thing being
called is `start`. So what is `start` now?

Fix `require_rentable` in `src/debug.py`.

```python
Trip("A1", needs_repair=False).start()   # returns "A1 started"
Trip("B7", needs_repair=True).start()    # raises ValueError, and started stays False
```

`@require_rentable` means `start = require_rentable(start)`. Whatever
`require_rentable` gives back becomes `start`. A decorator that builds a
`wrapper` and then ends without returning it gives back `None`, so `start`
becomes `None`, and calling it fails before any of the guard's logic runs.

This is the second of the two mistakes every decorator author makes. The first
one loses the function's **result**; this one loses the **function**. The error
messages are different enough to tell apart:

- `'NoneType' object is not callable` — the decorator did not return the wrapper.
- No error, but the answer is `None` — the wrapper did not return the result.

Worth knowing both, because the project asks you to write one of these.

## Submitting

```sh
git add -A
git commit -m "your message"
git push
```

Pushing runs the tests on GitHub. Check the **Actions** tab to see which
passed, then open a pull request to your instructor for feedback.

## Good luck!

Every status rule in your project can be one decorator above the method it guards. You got this!
