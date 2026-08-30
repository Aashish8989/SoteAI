from app.routing.base import RoutingProvider
from app.routing.mock_provider import MockRoutingProvider
from app.core.config import get_settings

def get_routing_provider() -> RoutingProvider:
    settings = get_settings()
    if settings.routing_provider == "mock":
        return MockRoutingProvider()
    raise ValueError(f"Unknown routing provider: {settings.routing_provider}")
