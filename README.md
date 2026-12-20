# AI 智能伴侣

FastAPI + MySQL 后端，静态前端由 nginx 伺服（nginx 同时把 `/api` 反向代理到后端）。

## 架构

```
浏览器 → nginx :88（static/html 前端页面）
            └─ /api/* → 反代 → FastAPI :8000 → MySQL
```

## 前置要求

- Python（版本以 `pyproject.toml` 的 `requires-python` 为准）
- [uv](https://docs.astral.sh/uv/)（推荐）或 pip
- MySQL 8.x
- nginx（任意平台版本，Windows 可从 nginx.org 下载压缩包）

## 1. 克隆与配置

```bash
git clone https://github.com/chuanyulin607-sketch/ai-partner.git
cd ai-partner

# 复制环境变量模板并填写真实值
cp .env.example .env
```

`.env` 需要两项：

```
DATABASE_URL=mysql+aiomysql://root:你的密码@localhost:3306/ai_partner_db
DEEPSEEK_API_KEY=sk-你的key
```

## 2. 初始化数据库

只需先建好数据库（表结构会在后端首次启动时自动创建）：

```sql
CREATE DATABASE IF NOT EXISTS ai_partner_db DEFAULT CHARSET utf8mb4;
```

## 3. 启动后端（:8000）

```bash
# 用 uv（自动建虚拟环境并装依赖）
uv sync
uv run python main.py

# 或用 pip
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
python main.py
```

后端监听 `127.0.0.1:8000`，接口文档见 `http://127.0.0.1:8000/docs`。

## 4. 启动前端（nginx :88）

仓库的 `static/` 只含配置和前端代码，**不含 nginx 程序本身**（二进制与日志不入库），需自备 nginx：

**Windows：**

1. 从 nginx.org 下载 nginx/Windows 压缩包并解压
2. 用仓库的 `static/conf/nginx.conf` 覆盖解压目录的 `conf/nginx.conf`
3. 用仓库的 `static/html/` 覆盖解压目录的 `html/`
4. 运行 `nginx.exe`（停止用 `nginx.exe -s stop`）

**Linux / macOS：**

```bash
# 安装 nginx 后，将仓库配置软链或复制过去
sudo cp static/conf/nginx.conf /etc/nginx/nginx.conf
# 确保配置中 root 指向仓库的 static/html 绝对路径
sudo nginx
```

关键配置（已包含在 `static/conf/nginx.conf`）：

- 监听 `88` 端口，伺服 `static/html` 静态页
- `/api` 反向代理到 `http://localhost:8000`

## 5. 验证

浏览器访问 <http://localhost:88>，页面加载即前端成功；页面内发起对话能收到 AI 回复，说明 nginx → FastAPI → MySQL 全链路打通。