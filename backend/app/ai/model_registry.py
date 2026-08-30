import os
import joblib
import json
from pathlib import Path
from app.core.logging_config import get_logger

logger = get_logger(__name__)

class ModelRegistry:
    def __init__(self):
        self._priority_model = None
        self._priority_preprocessor = None
        self._eta_model = None
        self._eta_preprocessor = None
        self._is_ready = False
        self.model_versions = {}

    def load_models(self, settings):
        try:
            base = settings.model_base_path
            p_ver = settings.priority_model_version
            e_ver = settings.eta_model_version
            
            p_model_path = base / "priority" / f"{p_ver}.joblib"
            p_prep_path = base / "priority" / f"{p_ver}_preprocessor.joblib"
            p_meta_path = base / "priority" / f"{p_ver}_metadata.json"
            
            e_model_path = base / "eta" / f"{e_ver}.joblib"
            e_prep_path = base / "eta" / f"{e_ver}_preprocessor.joblib"
            e_meta_path = base / "eta" / f"{e_ver}_metadata.json"

            # Check if files exist before loading (graceful degradation)
            if not p_model_path.exists():
                logger.warning(f"Priority model artifact missing: {p_model_path}")
            else:
                self._priority_model = joblib.load(p_model_path)
                if p_prep_path.exists():
                    self._priority_preprocessor = joblib.load(p_prep_path)
                
            if not e_model_path.exists():
                logger.warning(f"ETA model artifact missing: {e_model_path}")
            else:
                self._eta_model = joblib.load(e_model_path)
                if e_prep_path.exists():
                    self._eta_preprocessor = joblib.load(e_prep_path)

            self.model_versions["priority_model"] = p_ver
            self.model_versions["eta_model"] = e_ver
            self._is_ready = True
            logger.info("Model registry loaded (graceful fallback enabled for missing models)")
            
        except Exception as e:
            logger.error(f"Failed to load models: {str(e)}")
            self._is_ready = False

    def get_priority_model(self):
        return self._priority_model

    def get_priority_preprocessor(self):
        return self._priority_preprocessor

    def get_eta_model(self):
        return self._eta_model

    def get_eta_preprocessor(self):
        return self._eta_preprocessor

    @property
    def is_ready(self) -> bool:
        return self._is_ready

model_registry = ModelRegistry()
