from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from typing import Optional
import json
import os

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="deepseek-v4-pro"
)


# ─────────────────────────────────────────
# 原则1：工具描述要清晰，LLM 靠描述决定用哪个工具
# ─────────────────────────────────────────
@tool
def read_file(file_path: str) -> str:
    """读取文件内容。输入文件路径，返回文件内容。
    适用场景：需要查看某个文件的内容时使用。
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"文件不存在：{file_path}"
    except Exception as e:
        return f"读取失败：{e}"

@tool
def write_file(file_path: str, content: str) -> str:
    """写入内容到文件。输入文件路径和内容，创建或覆盖文件。
    适用场景：需要保存结果或创建新文件时使用。
    """
    try:
        os.makedirs(os.path.dirname(file_path) or '.', exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"文件已保存：{file_path}"
    except Exception as e:
        return f"写入失败：{e}"

@tool
def list_files(directory: str = ".") -> str:
    """列出目录下的所有文件。输入目录路径，返回文件列表。
    适用场景：需要了解目录结构时使用。
    """
    try:
        files = os.listdir(directory)
        return json.dumps(files, ensure_ascii=False)
    except Exception as e:
        return f"读取目录失败：{e}"

# ─────────────────────────────────────────
# 原则2：工具要有错误处理，不能让 Agent 崩溃
# ─────────────────────────────────────────
@tool
def safe_calculate(expression: str) -> str:
    """安全计算数学表达式。只允许数字和基本运算符。"""
    # 白名单校验，防止代码注入
    allowed = set('0123456789+-*/.() ')
    if not all(c in allowed for c in expression):
        return "错误：只允许数字和 + - * / . () 运算符"
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"

# ─────────────────────────────────────────
# 测试：让 Agent 完成一个多步骤任务
# ─────────────────────────────────────────
tools = [read_file, write_file, list_files, safe_calculate]
agent = create_agent(llm, tools)

task = """
请完成以下任务：
1. 在当前目录创建一个文件 result.txt
2. 文件内容写入：计算结果 = (100 + 200) * 3
3. 读取刚才创建的文件，确认内容正确
"""

print("任务：", task)
print("="*50)
result = agent.invoke({"messages": [("human", task)]})
print("最终答案：", result['messages'][-1].content)