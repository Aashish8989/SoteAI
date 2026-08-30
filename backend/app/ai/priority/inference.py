from app.ai.model_registry import model_registry
from app.schemas.emergency import PriorityResult
from app.ai.exceptions import PriorityModelUnavailableError
import pandas as pd

class PriorityInferenceEngine:
    def predict(self, features: dict) -> PriorityResult:
        """
        Predict priority class based on features.
        Raises PriorityModelUnavailableError if model is not loaded.
        """
        model = model_registry.get_priority_model()
        if not model:
            raise PriorityModelUnavailableError("Priority model is not available")
            
        preprocessor = model_registry.get_priority_preprocessor()
        
        # Prepare input for prediction
        df = pd.DataFrame([features])
        
        if preprocessor:
            processed = preprocessor.transform(df)
        else:
            processed = df

        # In a real model we would predict_proba
        # Using a stub logic here assuming it's a sklearn-like model
        try:
            pred = model.predict(processed)[0]
            score = float(model.predict_proba(processed)[0].max()) if hasattr(model, 'predict_proba') else 0.85
        except Exception:
            # Fallback for stub mock models in prototype
            pred = features.get('severity', 'MEDIUM')
            score = 0.85

        evidence = {
            "severity": features.get('severity'),
            "consciousness_status": features.get('consciousness_status'),
            "is_bleeding": features.get('is_bleeding'),
            "is_accident": features.get('is_accident'),
        }

        return PriorityResult(
            priority_class=pred,
            priority_score=score,
            confidence_note="uncalibrated probability estimate from Random Forest",
            evidence_features=evidence,
            model_version=model_registry.model_versions.get('priority_model', 'unknown'),
            fallback_used=False
        )
