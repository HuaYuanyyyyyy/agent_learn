from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.agents import create_agent

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="claude-sonnet-4-6"
)

# ─────────────────────────────────────────
# 定义工具
# ─────────────────────────────────────────
@tool
def calculate(expression: str) -> str:
    """计算数学表达式，输入数学表达式字符串，返回计算结果"""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"

@tool
def get_weather(city: str) -> str:
    """获取城市天气，输入城市名称，返回天气信息"""
    weather_data = {
        "北京": "晴天，气温25°C，空气质量良好",
        "上海": "多云，气温28°C，湿度较高",
        "广州": "小雨，气温32°C，注意携带雨具",
    }
    return weather_data.get(city, f"暂无{city}的天气数据")

@tool
def search_standard(pollutant: str) -> str:
    """查询污染物排放标准，输入污染物名称，返回排放标准"""
    standards = {
        "二氧化硫": "燃煤锅炉限值50mg/m³，天然气锅炉限值35mg/m³",
        "氮氧化物": "火力发电厂限值100mg/m³",
        "烟尘": "燃煤锅炉限值20mg/m³",
    }
    return standards.get(pollutant, f"未找到{pollutant}的排放标准")

# ─────────────────────────────────────────
# 创建 Agent
# ─────────────────────────────────────────
tools = [calculate, get_weather, search_standard]
agent = create_agent(llm, tools)

# ─────────────────────────────────────────
# 测试
# ─────────────────────────────────────────
questions = [
    "北京今天天气怎么样？",
    "二氧化硫的排放标准是多少？实测值45mg/m³是否超标？",
    "计算一下 (123 * 456) + 789 等于多少",
]

for q in questions:
    print(f"\n{'='*50}")
    print(f"问题：{q}")
    print('='*50)
    result = agent.invoke({"messages": [("human", q)]})
    print(f"最终答案：{result['messages'][-1].content}")