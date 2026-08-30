# SOTE AI Evaluation Report

> [!WARNING]
> **PROTOTYPE DISCLAIMER**: This report reflects performance on a prototype environment. 
> Data source is strictly **SYNTHETIC_DEMO_DATA**. It does not represent real EMS operations.

- Date of evaluation: [DATE]
- Data source: SYNTHETIC_DEMO_DATA (clearly labeled)
- Model versions: [versions]

## Priority Classifier Results
- Accuracy: [VALUE]
- Precision (macro): [VALUE]
- Recall (macro): [VALUE]
- F1 (macro): [VALUE]
- Confusion Matrix: 
  [TABLE]

## ETA Regressor Results
- MAE: [VALUE] minutes
- RMSE: [VALUE] minutes
- MAPE: [VALUE]% (computed on samples with actual ETA > 0.5 min)

## Dispatch Quality
- Top-1 Selection Rate vs Baseline: [VALUE]
- Mean ETA Improvement vs Baseline: [VALUE] minutes

## Unavailable Metrics
- Real-world response time improvement: NOT EVALUATED — requires real EMS data
- Fleet utilization: NOT EVALUATED — requires real dispatch outcome data
- Coverage: NOT EVALUATED — requires real geographic data
