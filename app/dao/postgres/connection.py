from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.declarative import declarative_base

from app.config import settings

Base = declarative_base()

engine = create_async_engine(settings.DATABASE_URL)
async_session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


# В lifespan или в асинхронной функции:
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
