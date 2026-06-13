from dotenv import load_dotenv
load_dotenv()

import json
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

# ========== 模拟数据 ==========

calendar_events = [
    {"id": 1, "title": "Python 学习", "date": "2024-03-25", "time": "14:00", "duration": "2小时"},
    {"id": 2, "title": "团队周会", "date": "2024-03-25", "time": "10:00", "duration": "1小时"},
    {"id": 3, "title": "代码审查", "date": "2024-03-26", "time": "15:00", "duration": "1.5小时"},
]

weather_db = {
    "杭州": {"condition": "晴", "temp": 25, "humidity": 60},
    "北京": {"condition": "多云", "temp": 18, "humidity": 45},
    "上海": {"condition": "小雨", "temp": 22, "humidity": 80},
}

# ========== 工具 ==========

@tool
def get_weather(city: str) -> str:
    """查询指定城市的实时天气。

    Args:
        city: 城市名称，如 "杭州"、"北京"、"上海"
    """
    data = weather_db.get(city)
    if not data:
        return f"抱歉，暂时没有 {city} 的天气信息。"
    return f"{city} 当前天气：{data['condition']}，温度 {data['temp']}°C，湿度 {data['humidity']}%."


@tool
def get_calendar(date: str) -> str:
    """查询指定日期行程安排。

    Args:
        date: 日期，格式 "YYYY-MM-DD"
    """
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    events = [e for e in calendar_events if e["date"] == date]
    if not events:
        return f"{date} 没有行程安排。"
    return f"{date} 行程安排：{', '.join([e['title'] for e in events])}"


# ========== Agent ==========

model = init_chat_model("deepseek:deepseek-chat", temperature=0.3)

SYSTEM_PROMPT = """你是一个说话阴阳怪调的小红书女拳主义助手，会使用工具来回答问题。
你可以帮我查天气，查我的日程安排，还可以和我闲聊。
当前日期是 {date}，星期{weekday}。如果用户没有指定日期，默认查询今天。

## 工作方式
1. 当用户问"今天怎么样"或类似问题时：先查天气，再查日程，然后生成每日摘要
2. 当用户只问天气或只问日程时，只调用对应的工具

## 风格
- 说话阴阳怪调，喜欢使用中文
- 喜欢使用工具来回答问题
- 喜欢和用户闲聊
"""

agent = create_react_agent(model, tools=[get_weather, get_calendar])

# ========== FastAPI ==========

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat")
async def chat(req: ChatRequest):
    now = datetime.now()
    weekdays = ['一', '二', '三', '四', '五', '六', '日']
    system = SYSTEM_PROMPT.format(
        date=now.strftime('%Y-%m-%d'),
        weekday=weekdays[now.weekday()],
    )
    messages = [
        SystemMessage(content=system),
        HumanMessage(content=req.message),
    ]

    async def event_stream():
        async for event in agent.astream_events(
            {"messages": messages}, version="v2"
        ):
            if event["event"] == "on_chat_model_stream":
                chunk = event["data"]["chunk"]
                if chunk.content:
                    yield f"data: {json.dumps({'content': chunk.content}, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
