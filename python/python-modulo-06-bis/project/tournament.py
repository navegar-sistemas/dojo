from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    NormalStrategy,
    StrategyError,
)

Opponent = tuple[CreatureFactory, BattleStrategy]


def battle(opponents: list[Opponent]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    fighters = []
    for factory, strategy in opponents:
        fighters.append((factory.create_base(), strategy))
    try:
        for i in range(len(fighters)):
            for j in range(i + 1, len(fighters)):
                first, first_strategy = fighters[i]
                second, second_strategy = fighters[j]
                print("\n* Battle *")
                print(first.describe())
                print(" vs.")
                print(second.describe())
                print(" now fight!")
                first_strategy.act(first)
                second_strategy.act(second)
    except StrategyError as error:
        print(f"Battle error, aborting tournament: {error}")


def roster(opponents: list[Opponent]) -> str:
    entries = []
    for factory, strategy in opponents:
        entries.append(f"({factory.create_base().name}+{strategy.name})")
    return "[ " + ", ".join(entries) + " ]"


def run(number: int, label: str, opponents: list[Opponent]) -> None:
    print(f"Tournament {number} ({label})")
    print(f" {roster(opponents)}")
    battle(opponents)


def main() -> None:
    flame = FlameFactory()
    transform = TransformCreatureFactory()
    normal = NormalStrategy()
    aggressive = AggressiveStrategy()
    run(0, "basic", [(flame, normal), (transform, aggressive)])
    print()
    run(1, "error", [(transform, aggressive), (flame, aggressive)])


if __name__ == "__main__":
    main()
