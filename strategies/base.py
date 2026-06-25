from abc import ABC, abstractmethod
from typing import Dict, Any

class Strategy(ABC):
    @abstractmethod
    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        pass