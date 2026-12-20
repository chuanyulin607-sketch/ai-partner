# 定义对外暴露的功能
from .config import client,SYSTEM_PROMPT

# 控制 import * 的导入行为
__all__ = ["client","SYSTEM_PROMPT"]