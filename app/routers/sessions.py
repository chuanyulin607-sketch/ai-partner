import logging
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,delete
from fastapi import Depends,APIRouter


from app.db import get_session,AiSession,AiMessage
from app.utils import generate_session_name
from app.schemas import ApiResponse,CreateSessionModel

router = APIRouter(prefix="/api", tags=["会话信息"])


#4.创建会话>会话名称------>将该会话的数据信息，保存到文件中；
@router.post("/sessions",summary="创建会话")
async def create_session(request: CreateSessionModel, session: AsyncSession =
Depends(get_session))->ApiResponse:
    logging.info(f"创建会话,{request.nick_name}:{request.nature}")

    # 1.生成会话名称--->2026-06-23_14-50-09
    session_name = generate_session_name()
    ai_session = AiSession(session_name=session_name,
        nick_name=request.nick_name,nature=request.nature,
        create_time=datetime.now(),update_time=datetime.now()
    )
    session.add(ai_session)
    await session.commit()  # 提交数据

    #3.返回
    return ApiResponse(code=200,message="创建会话成功",data=session_name)


#6.加载历史会话列表
@router.get("/sessions",summary="加载历史会话列表")
async def load_sessions(session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info("加载历史会话列表")

    session_result = await session.execute(select(AiSession.session_name).order_by(AiSession.session_name.desc()))
    session_list = session_result.scalars().all()   # scalars 获取的就是第一列的数据

    return ApiResponse(code=200,message="加载历史会话列表成功",data=session_list)


#7.加载指定会话数据  --->/api/sessions/2026-06-24_08-52-27，/api/sessions/2026-06-24_08-56-09--->路径参数
@router.get("/sessions/{session_name}")
async def load_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"加载指定会话数据:{session_name}")
    #获取会话基本数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == session_name))
    ai_session = session_result.scalars().one()

    #获取会话信息
    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    #3.组装数据
    session_data={
        "nick_name":ai_session.nick_name,
        "nature":ai_session.nature,
        "session_name":ai_session.session_name,
        "messages":[{"role":i.role,"content":i.content} for i in ai_messages]
    }
    return ApiResponse(code=200,message="加载指定会话数据成功",data=session_data)


#8.删除指定会话数据
@router.delete("/sessions/{session_name}")
async def delete_session(session_name: str, session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"删除指定会话数据:{session_name}")
    #查询基本信息 拿到id
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == session_name))
    ai_session = session_result.scalars().one()

    #删除该条对应的会话信息
    await session.execute(delete(AiMessage).where(AiMessage.session_id == ai_session.id))

    #删除基本信息
    await session.execute(delete(AiSession).where(AiSession.id == ai_session.id))

    # 提交事务
    await session.commit()

    return ApiResponse(code=200,message="删除指定会话数据成功",data=None)



