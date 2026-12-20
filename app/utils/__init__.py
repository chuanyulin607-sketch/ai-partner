# 定义对外暴露的功能
from .common import generate_session_name

# 控制 import * 的导入行为
__all__ = ["generate_session_name"]