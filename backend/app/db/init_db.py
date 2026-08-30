from app.db.base import Base, engine, SessionLocal
from app.db.seed import seed_demo_data
import app.models  # ensure models are loaded
from app.core.logging_config import get_logger

logger = get_logger(__name__)

def init_db():
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created.")
    
    db = SessionLocal()
    try:
        logger.info("Seeding demo data...")
        seed_demo_data(db)
        logger.info("Demo data seeded.")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
