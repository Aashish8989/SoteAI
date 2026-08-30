from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import SecretStr, validator
from pathlib import Path

class Settings(BaseSettings):
    """Application settings and configuration."""
    app_name: str = "SOTE AI"
    app_version: str = "1.0.0"
    api_version: str = "v1"
    secret_api_key: SecretStr = SecretStr("change-me-to-a-secure-random-key")
    database_url: str = "postgresql://soteai:soteai@localhost:5432/soteai"
    database_url_sqlite: str = "sqlite:///./soteai_local.db"
    use_sqlite: bool = True
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8080", "null"]
    model_base_path: Path = Path("./models")
    priority_model_version: str = "priority-v1.0.0"
    eta_model_version: str = "eta-v1.0.0"
    
    ranking_eta_weight: float = 0.35
    ranking_capability_weight: float = 0.25
    ranking_availability_weight: float = 0.20
    ranking_distance_weight: float = 0.10
    ranking_hospital_suitability_weight: float = 0.10
    
    hospital_suitability_enabled: bool = False
    routing_provider: str = "mock"
    log_level: str = "INFO"
    max_request_size_bytes: int = 1048576
    synthetic_data_seed: int = 42

    @validator('ranking_eta_weight', 'ranking_capability_weight', 'ranking_availability_weight', 'ranking_distance_weight', 'ranking_hospital_suitability_weight', pre=True)
    def check_non_negative(cls, v):
        val = float(v)
        if val < 0:
            raise ValueError("Ranking weights must be non-negative")
        return val
        
    def normalize_weights(self):
        total = (self.ranking_eta_weight + self.ranking_capability_weight + 
                 self.ranking_availability_weight + self.ranking_distance_weight + 
                 self.ranking_hospital_suitability_weight)
        if total > 0:
            self.ranking_eta_weight /= total
            self.ranking_capability_weight /= total
            self.ranking_availability_weight /= total
            self.ranking_distance_weight /= total
            self.ranking_hospital_suitability_weight /= total

    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    settings = Settings()
    settings.normalize_weights()
    return settings
