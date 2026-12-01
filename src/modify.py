def audit(func):
    """Finish this, then put it on the three functions below."""
    pass


def dock(serial):
    print("start dock")
    result = f"{serial} docked"
    print("done dock")
    return result


def release(serial):
    print("start release")
    result = f"{serial} released"
    print("done release")
    return result


def repair(serial):
    print("start repair")
    result = f"{serial} sent for repair"
    print("done repair")
    return result


def requires_status(status):
    """Already written. Use it on the two methods of Membership."""
    def decorator(method):
        def wrapper(self):
            if self.status != status:
                raise ValueError(f"{method.__name__} needs a membership that is {status}, not {self.status}.")
            return method(self)
        return wrapper
    return decorator


class Membership:
    def __init__(self, name):
        self.name = name
        self.status = "pending"

    def activate(self):
        if self.status != "pending":
            raise ValueError(f"activate needs a membership that is pending, not {self.status}.")
        self.status = "active"
        return f"{self.name} is active"

    def cancel(self):
        if self.status != "active":
            raise ValueError(f"cancel needs a membership that is active, not {self.status}.")
        self.status = "cancelled"
        return f"{self.name} cancelled"


class Station:
    def __init__(self, name, capacity):
        self.name = name
        self.capacity = capacity
        self.bikes = []

    def dock(self, serial):
        if len(self.bikes) >= self.capacity:
            print(f"{self.name} is full.")
            return None
        self.bikes.append(serial)
        return serial

    def undock(self, serial):
        self.bikes.remove(serial)
        return serial


def move_bike(serial, from_station, to_station):
    """Docks the bike at its new station, then takes it out of its old one."""
    to_station.dock(serial)
    from_station.undock(serial)


def van_report(serial, from_station, to_station):
    """The line the van driver's screen shows after a move."""
    move_bike(serial, from_station, to_station)
    return f"{serial} moved to {to_station.name}."
