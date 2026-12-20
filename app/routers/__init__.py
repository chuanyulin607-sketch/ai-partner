# 定义对外暴露的功能
from .presets import router as presets_router      # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名
from .chat import router as chat_router            # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名
from .sessions import router as sessions_router    # 由于几个子模块中的APIRouter对象都叫 router, 为便于区分, 这里起个别名

# 控制 import * 的导入行为
__all__ = ["presets_router", "chat_router", "sessions_router"]