from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine = None
session_factory = None

# 初始化引擎, 数据库连接池, 自动建表
async def init_db():
    global engine, session_factory
    engine = create_async_engine(settings.database_url)
    session_factory = async_sessionmaker(engine)
    from app.db import models  # noqa: F401  延迟导入, 确保模型注册到 Base.metadata
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# 销毁数据库连接池
async def close_db():
    global engine
    if engine:
        await engine.dispose()



# 3. 声明模型类(父类)
class Base(DeclarativeBase):
    pass

# 4. 获取会话对象session
async def get_session():
    session = session_factory()
    try:
        yield session  #暂停函数,返回session
    except Exception as e:
        await session.rollback()
        raise
    finally:

        await session.close()