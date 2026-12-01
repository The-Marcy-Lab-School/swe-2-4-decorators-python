def logged(func):
    def wrapper(rate, hours):
        print(f"logged {func.__name__}")
        func(rate, hours)
    return wrapper


@logged
def rental_cost(rate, hours):
    return rate * hours


def require_rentable(method):
    def wrapper(self):
        if self.needs_repair:
            raise ValueError(f"{self.serial} needs repair, so it cannot be rented.")
        return method(self)


class Trip:
    def __init__(self, serial, needs_repair):
        self.serial = serial
        self.needs_repair = needs_repair
        self.started = False

    @require_rentable
    def start(self):
        self.started = True
        return f"{self.serial} started"
