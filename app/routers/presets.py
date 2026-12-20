from fastapi import Depends,APIRouter
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import AiPreset, get_session
from app.schemas import ApiResponse

router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

#3.加载伴侣预设信息列表---------------------->FastAPI的依赖 注入Depends
@router.get("/presets",summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session))->ApiResponse:

    # 执行查询操作->查询ai_preset表中所有数据，根据sort_order排序升序
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list=jsonable_encoder(result.scalars().all())

    return ApiResponse(code=200,message="伴侣预设模板文件加载成功~!",data=presets_list)














