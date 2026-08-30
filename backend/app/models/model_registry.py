from sqlalchemy import Column, String, Boolean, DateTime, JSON, UniqueConstraint
from sqlalchemy.sql import func
from app.db.base import Base

class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(String, primary_key=True)
    model_name = Column(String, index=True, nullable=False)
    model_version = Column(String, nullable=False)
    model_type = Column(String, nullable=False)
    artifact_path = Column(String, nullable=False)
    preprocessor_path = Column(String, nullable=True)
    metadata_path = Column(String, nullable=True)
    feature_list = Column(JSON, nullable=False)
    training_metrics = Column(JSON, nullable=True)
    test_metrics = Column(JSON, nullable=True)
    training_timestamp = Column(DateTime, nullable=True)
    dataset_version = Column(String, nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint('model_name', 'model_version', name='uix_model_name_version'),
    )
