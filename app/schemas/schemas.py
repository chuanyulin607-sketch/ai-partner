from pydantic import BaseModel
from typing import Any

# ------------------------Pydantic模型定义---------------------------------
# 统一响应的结果-封装
class ApiResponse(BaseModel):
    code:int =200  #状态码
    message:str ="操作成功"   #提示信息
    data:Any =None  #返回数据
#封装创建对话的数据信息
class CreateSessionModel(BaseModel):
    nick_name:str
    nature: str
#会话响应信息
class ChatRequestModel(BaseModel):
    session_name:str #会话名称
    message:str      #用户信息
    nick_name:str   #昵称
    nature:str    #性格











