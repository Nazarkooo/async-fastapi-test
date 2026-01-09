from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


class DatabaseFactory:
    @staticmethod
    def create_engine(url: str, echo: bool = False) -> AsyncEngine:
        return create_async_engine(url=url, echo=echo)

    @staticmethod
    def create_session_maker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(engine)
