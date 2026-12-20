import logging
from datetime import datetime
from fastapi import Depends,APIRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import SYSTEM_PROMPT, client
from app.db import get_session, AiSession, AiMessage
from app.schemas import ApiResponse, ChatRequestModel

router = APIRouter(prefix="/api", tags=["AI交互信息"])


#5.与AI大模型交互
@router.post("/chat",summary="与AI大模型交互",response_model=ApiResponse)
async def chat(request:ChatRequestModel,session: AsyncSession = Depends(get_session))->ApiResponse:
    logging.info(f"与AI大模型交互,{request.session_name}-{request.message}-{request.nick_name}-{request.nature}")

    # 1. 加载会话数据
    session_result = await session.execute(select(AiSession).where(AiSession.session_name == request.session_name))
    ai_session = session_result.scalars().one()

    msg_result = await session.execute(select(AiMessage).where(AiMessage.session_id == ai_session.id))
    ai_messages = msg_result.scalars().all()

    session_data=[{"role":i.role,"content":i.content}for i in ai_messages]

    #组装系统提示词
    system_prompt=SYSTEM_PROMPT % (request.nick_name,request.nature)

    #构建与AI交互的消息列表
    messages=[ {"role":"system","content":system_prompt}]    ##系统提示词
    for msg in session_data: #历史会话信息
        messages.append(msg)
    messages.append({"role":"user","content":request.message}) #用户最新消息

    logging.info(f"------------->请求的会话信息:{messages}")
    #调用deekseek
    response = await client.chat.completions.create(
        model="deepseek-flash",
        messages = messages,
        stream = False,
        reasoning_effort = "high",
        extra_body = {"thinking": {"type": "disabled"}}
    )
    #获取响应数据
    ai_response_data=response.choices[0].message.content  #ai的回复

    #插入两条信息 user和assistant
    session.add(AiMessage(session_id=ai_session.id,role="user",content=request.message, create_time=datetime.now()))        # type:ignore
    session.add(AiMessage(session_id=ai_session.id,role="assistant",content=ai_response_data, create_time=datetime.now()))  # type:ignore

    # 更新性格,昵称
    ai_session.nature = request.nature
    ai_session.nick_name = request.nick_name

    # 提交数据
    await session.commit()

    #响应数据到前端
    return ApiResponse(code=200,message="操作成功",data=ai_response_data)