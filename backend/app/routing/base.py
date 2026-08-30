from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class RouteResult:
    distance_km: float
    duration_minutes: float
    provider: str
    fallback_used: bool

class RoutingProvider(ABC):
    @abstractmethod
    async def get_route(self, origin_lat: float, origin_lon: float, dest_lat: float, dest_lon: float, **kwargs) -> RouteResult:
        pass
