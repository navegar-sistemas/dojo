from abc import ABC, abstractmethod

from ex3.creature import Creature


class StrategyError(Exception):
    pass


class BattleStrategy(ABC):
    name: str

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass

    @abstractmethod
    def act(self, creature: Creature) -> None:
        pass
