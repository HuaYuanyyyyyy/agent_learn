from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import json
import csv
import os

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="deepseek-v4-pro",
    temperature=0
)

# ─────────────────────────────────────────
# 工具1：读取CSV文件并分析
# ─────────────────────────────────────────
@tool
def read_csv(file_path: str) -> str:
    """读取CSV文件内容，返回数据摘要。
    输入CSV文件路径，返回列名和前5行数据。
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if not rows:
                return "文件为空"
            summary = {
                "列名": list(rows[0].keys()),
                "总行数": len(rows),
                "前5行": rows[:5]
            }
            return json.dumps(summary, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"读取失败：{e}"

# ─────────────────────────────────────────
# 工具2：统计数据
# ─────────────────────────────────────────
@tool
def analyze_column(file_path: str, column_name: str) -> str:
    """统计CSV文件中某一列的数据，返回最大值、最小值、平均值。
    输入文件路径和列名。
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            values = []
            for row in reader:
                try:
                    values.append(float(row[column_name]))
                except (ValueError, KeyError):
                    continue
        if not values:
            return f"列 {column_name} 没有数值数据"
        result = {
            "列名": column_name,
            "数量": len(values),
            "最大值": max(values),
            "最小值": min(values),
            "平均值": round(sum(values) / len(values), 2)
        }
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:
        return f"分析失败：{e}"

# ─────────────────────────────────────────
# 工具3：生成报告
# ─────────────────────────────────────────
@tool
def save_report(content: str, file_name: str = "report.txt") -> str:
    """将分析结果保存为报告文件。
    输入报告内容和文件名。
    """
    try:
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"报告已保存：{file_name}"
    except Exception as e:
        return f"保存失败：{e}"


# ─────────────────────────────────────────
# 先创建测试数据
# ─────────────────────────────────────────
test_data = """工厂名称,二氧化硫(mg/m3),氮氧化物(mg/m3),烟尘(mg/m3)
工厂A,45,80,18
工厂B,60,120,25
工厂C,30,90,15
工厂D,80,150,35
工厂E,25,70,10
"""
with open("pollution_data.csv", "w", encoding="utf-8") as f:
    f.write(test_data)
print("测试数据已创建：pollution_data.csv")


# ─────────────────────────────────────────
# 让 Agent 完成数据分析任务
# ─────────────────────────────────────────
tools = [read_csv, analyze_column, save_report]
agent = create_agent(llm, tools)

task = """
请分析 pollution_data.csv 文件：
1. 查看文件内容
2. 分别统计二氧化硫、氮氧化物、烟尘三列的数据
3. 判断哪些工厂的二氧化硫超标（标准：50mg/m3）
4. 把分析结果保存到 pollution_report.txt
"""

print(f"\n任务：{task}")
print("="*50)
result = agent.invoke({"messages": [("human", task)]})
print(f"\n最终答案：{result['messages'][-1].content}")