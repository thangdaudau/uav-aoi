from typing import Any

from deap.base import Toolbox
from deap.tools import HallOfFame, Logbook, Statistics

def eaSimple(population: list[Any], toolbox: Toolbox, cxpb: float, mutpb: float, ngen: int,
             stats: Statistics | None = None, halloffame: HallOfFame | None = None,
             verbose: bool = ...) -> tuple[list[Any], Logbook]: ...
def eaMuPlusLambda(population: list[Any], toolbox: Toolbox, mu: int, lambda_: int, cxpb: float,
                   mutpb: float, ngen: int, stats: Statistics | None = None,
                   halloffame: HallOfFame | None = None,
                   verbose: bool = ...) -> tuple[list[Any], Logbook]: ...
def varAnd(population: list[Any], toolbox: Toolbox, cxpb: float, mutpb: float) -> list[Any]: ...
