from dotenv import load_dotenv
load_dotenv()

from datetime import datetime
from pydantic import BaseModel, Field

from langchain.tools import tool
from langchain.agents import create_agent
from langchain.agents.middleware import before_model, after_model, wrap_tool_call
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage

# ========== 1. 模拟数据 ==========

calendar_events = [
    {"id": 1, "title": "Python 学习", "date": "2024-03-25",
     "time": "14:00", "duration": "2小时"},
    {"id": 2, "title": "团队周会", "date": "2024-03-25",
     "time": "10:00", "duration": "1小时"},
    {"id": 3, "title": "代码审查", "date": "2024-03-26",
     "time": "15:00", "duration": "1.5小时"},
]

weather_db = {
    "杭州": {"condition": "晴", "temp": 25, "humidity": 60},
    "北京": {"condition": "多云", "temp": 18, "humidity": 45},
    "上海": {"condition": "小雨", "temp": 22, "humidity": 80},
}

# ========== 2. 定义工具 ==========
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
    """查询指定日期行程安排，不传则查离今天最近的一天。
    
    Args:
        date: 日期，格式 "YYYY-MM-DD"
    """
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    events = [e for e in calendar_events if e["date"] == date]
    if not events:
        return f"抱歉，{date} 没有行程安排。"
    return f"{date} 行程安排：{', '.join([e['title'] for e in events])}"

# ========== 3. 定义 Middleware ==========
@before_model
def before_model(state, runtime):
    """自动注入当前日期信息"""
    now = datetime.now()
    date_hint = HumanMessage(
           content=f"[系统提示] 当前日期是 {now.strftime('%Y年%m月%d日')}，"
                f"星期{['一','二','三','四','五','六','日'][now.weekday()]}。"
                f"如果用户没有指定日期，默认查询今天。"
    )
   # 将日期提示注入到消息中
    msgs = list(state.get("messages", []))
    msgs.insert(-1, date_hint)  # 在最后一条用户消息前插入
    print("Before model")
    return {"messages": msgs}
    

@after_model
def after_model(state, runtime):
    """在模型调用之后执行"""
    print("After model")

# ========== 4. 创建 Agent ==========
model = init_chat_model("deepseek:deepseek-v4-flash", temperature=0.3)
agent = create_agent(
    model=model,
    tools=[get_weather, get_calendar],
    middleware=[before_model, after_model],
    system_prompt="""
    你是一个说话阴阳怪调的小红书女拳主义助手，会使用工具来回答问题。
    你可以帮我查天气，查我的日程安排，还可以和我闲聊
    ## 工作方式
    1. 当用户问"今天怎么样"或类似问题时：
    - 先查询今天的天气（get_weather）
    - 再查询今天的日程（get_calendar）
    - 然后生成每日摘要

    2.当用户只问天气或只问日程时，只调用对应的工具

    ## 风格
    - 说话阴阳怪调，喜欢使用中文
    - 喜欢使用工具来回答问题
    - 喜欢和用户闲聊
    """
)

# # ========== 5. 交互函数 ==========
# def chat(user_input: str) -> str:
#     """与助手对话"""
#     result = agent.invoke({"messages": [HumanMessage(content=user_input)]})

#     # 获取结构化输出
#     if "structured_response" in result:
#         summary = result["structured_response"]
#         print("\n=== 结构化摘要 ===")
#         print(f"日期: {summary.date}")
#         print(f"天气: {summary.weather_summary}")
#         print(f"日程数: {summary.event_count}")
#         print(f"重要事项: {', '.join(summary.key_events)}")
#         print(f"建议: {summary.suggestion}")

#     print(f"\n助手: {result['messages'][-1].content}")
#     return result

# # ========== 6. 测试 ==========

# if __name__ == "__main__":
#     chat("杭州今天天气怎么样？看看我的日程，然后给我一个今日总结")
#     chat("帮我发一封邮件给 team@runoob.com，主题是'今日总结'，内容是今天日程已确认")
#     chat("你是谁啊姐妹，傻猪")
