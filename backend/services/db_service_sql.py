from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.future import select
from models.db_models import Base, SchemeModel
import logging
import os

logger = logging.getLogger(__name__)

class SQLDatabaseService:
    def __init__(self, db_url: str = "sqlite+aiosqlite:///./schemes.db"):
        self.engine = create_async_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(self.engine, expire_on_commit=False, class_=AsyncSession)
        logger.info(f"SQL Database Service initialized with {db_url}")

    async def init_db(self):
        """Create tables if they don't exist."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created/verified.")

    async def get_db(self):
        async with self.SessionLocal() as session:
            yield session

    async def insert_scheme(self, scheme_data: dict):
        """Insert a scheme into the database."""
        async with self.SessionLocal() as session:
            try:
                # Check directly with select
                stmt = select(SchemeModel).where(SchemeModel.id == scheme_data["id"])
                result = await session.execute(stmt)
                existing = result.scalar_one_or_none()
                
                if existing:
                    # Update (simplified for now, just logging)
                    logger.info(f"Scheme {scheme_data['id']} already exists. Skipping.")
                    return

                new_scheme = SchemeModel(
                    id=scheme_data["id"],
                    scheme_name=scheme_data["scheme_name"],
                    description=scheme_data["description"],
                    state=scheme_data["state"],
                    category=scheme_data["category"],
                    target_group=scheme_data.get("target_group", ""),
                    eligibility_criteria=scheme_data.get("eligibility_criteria", {}),
                    benefits=scheme_data.get("benefits", {}),
                    application_process=scheme_data.get("application_process", {}),
                    official_link=scheme_data.get("official_link", ""),
                    tags=scheme_data.get("tags", [])
                )
                session.add(new_scheme)
                await session.commit()
                logger.info(f"Inserted scheme: {scheme_data['id']}")
            except Exception as e:
                logger.error(f"Error inserting scheme: {e}")
                await session.rollback()

    async def get_all_schemes(self):
        """Retrieve all schemes."""
        async with self.SessionLocal() as session:
            stmt = select(SchemeModel)
            result = await session.execute(stmt)
            schemes = result.scalars().all()
            return [s.to_dict() for s in schemes]

    async def filter_schemes(self, state: str = None, category: str = None):
        """Filter schemes by state and category."""
        async with self.SessionLocal() as session:
            stmt = select(SchemeModel)
            if state:
                stmt = stmt.where((SchemeModel.state == state) | (SchemeModel.state == "Central"))
            if category:
                stmt = stmt.where(SchemeModel.category == category)
            
            result = await session.execute(stmt)
            schemes = result.scalars().all()
            return [s.to_dict() for s in schemes]

    async def log_query(self, log_data: dict):
        """Log a user query for analytics."""
        from models.db_models import AnalyticsLog
        import time
        
        async with self.SessionLocal() as session:
            try:
                new_log = AnalyticsLog(
                    timestamp=time.time(),
                    query_text=log_data.get("query", ""),
                    detected_language=log_data.get("detected_language", "en"),
                    response_language=log_data.get("response_language", "en"),
                    location_city=log_data.get("location_city", "Unknown"),
                    location_state=log_data.get("location_state", "Unknown"),
                    response_time_ms=log_data.get("response_time_ms", 0)
                )
                session.add(new_log)
                await session.commit()
            except Exception as e:
                logger.error(f"Error logging query: {e}")
                await session.rollback()

    async def get_analytics(self):
        """Get analytics stats."""
        from models.db_models import AnalyticsLog, SchemeModel
        from sqlalchemy import func, desc
        
        async with self.SessionLocal() as session:
            try:
                # 1. Total Queries
                total_queries = await session.execute(select(func.count(AnalyticsLog.id)))
                total_queries_count = total_queries.scalar() or 0
                
                # 2. Total Schemes
                total_schemes = await session.execute(select(func.count(SchemeModel.id)))
                total_schemes_count = total_schemes.scalar() or 0
                
                # 3. Top Languages
                top_langs_stmt = select(
                    AnalyticsLog.detected_language, 
                    func.count(AnalyticsLog.detected_language).label('count')
                ).group_by(AnalyticsLog.detected_language).order_by(desc('count')).limit(5)
                
                top_langs_res = await session.execute(top_langs_stmt)
                top_languages = [{"language": row[0], "count": row[1]} for row in top_langs_res.all()]
                
                # 4. Top States (Locations)
                top_states_stmt = select(
                    AnalyticsLog.location_state, 
                    func.count(AnalyticsLog.location_state).label('count')
                ).group_by(AnalyticsLog.location_state).order_by(desc('count')).limit(5)
                
                top_states_res = await session.execute(top_states_stmt)
                top_states = [{"state": row[0], "count": row[1]} for row in top_states_res.all()]
                
                # 5. Avg Response Time
                avg_time = await session.execute(select(func.avg(AnalyticsLog.response_time_ms)))
                avg_response_time = avg_time.scalar() or 0
                
                return {
                    "total_queries": total_queries_count,
                    "schemes_database_size": total_schemes_count,
                    "top_languages": top_languages,
                    "top_states": top_states,
                    "avg_response_time": round(avg_response_time, 2)
                }
            except Exception as e:
                logger.error(f"Error fetching analytics: {e}")
                return {
                    "total_queries": 0,
                    "schemes_database_size": 0,
                    "top_languages": [],
                    "top_states": [],
                    "avg_response_time": 0
                }

# Singleton instance
sql_db_service = SQLDatabaseService()
