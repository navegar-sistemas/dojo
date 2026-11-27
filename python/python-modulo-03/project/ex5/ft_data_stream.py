import random
import typing

PLAYERS = ["alice", "bob", "charlie", "dylan"]
ACTIONS = ["run", "eat", "sleep", "grab", "move", "climb", "swim", "use",
           "release"]

Event = tuple[str, str]


def gen_event() -> typing.Generator[Event, None, None]:
    """Yield random (player, action) events forever."""
    while True:
        yield (random.choice(PLAYERS), random.choice(ACTIONS))


def consume_event(events: list[Event]) -> typing.Generator[Event, None, None]:
    """Remove and yield random events from the list until it is empty."""
    while len(events) > 0:
        yield events.pop(random.randrange(len(events)))


def main() -> None:
    """Show 1000 streamed events, then consume a list of ten."""
    print("=== Game Data Stream Processor ===")
    stream = gen_event()
    for number in range(1000):
        name, action = next(stream)
        print(f"Event {number}: Player {name} did action {action}")
    events: list[Event] = []
    for _ in range(10):
        events.append(next(stream))
    print(f"Built list of 10 events: {events}")
    for event in consume_event(events):
        print(f"Got event from list: {event}")
        print(f"Remains in list: {events}")


if __name__ == "__main__":
    main()
