from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_tavily import TavilySearch
import subprocess
import tempfile
import os
import csv
import json

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="deepseek-v4-pro",
    temperature=0
)

# ─────────────────────────────────────────
# 工具集合
# ─────────────────────────────────────────
@tool
def read_file(file_path: str) -> str:
    """读取文件内容，支持 txt、csv、py 等文本文件。"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"读取失败：{e}"

@tool
def write_file(file_path: str, content: str) -> str:
    """写入内容到文件，文件不存在则创建。"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"已保存：{file_path}"
    except Exception as e:
        return f"写入失败：{e}"

@tool
def execute_python(code: str) -> str:
    """执行 Python 代码，返回输出结果。有10秒超时限制。"""
    try:
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(code)
            tmp_path = f.name

        result = subprocess.run(
            ['python', tmp_path],
            capture_output=True,
            timeout=10,
            encoding='gbk'
        )
        os.unlink(tmp_path)
        return result.stdout or result.stderr or "执行成功，无输出"
    except subprocess.TimeoutExpired:
        return "执行超时"
    except Exception as e:
        return f"执行失败：{e}"

@tool
def list_files(directory: str = ".") -> str:
    """列出目录下的所有文件。"""
    try:
        files = os.listdir(directory)
        return json.dumps(files, ensure_ascii=False)
    except Exception as e:
        return f"失败：{e}"

# 搜索工具
search_tool = TavilySearch(
    max_results=5,
    tavily_api_key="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"
)

tools = [read_file, write_file, execute_python, list_files, search_tool]
agent = create_agent(llm, tools)

# ─────────────────────────────────────────
# 测试：复杂多步骤任务
# ─────────────────────────────────────────
task = """
请完成以下任务：
1. 搜索2026年最热门的3个Python库
2. 用Python代码生成一个包含这3个库名称和简介的字典并打印
3. 把结果保存到 python_libs.txt 文件里
"""

print(f"任务：{task}")
print("="*50)
result = agent.invoke({"messages": [("human", task)]})
print(f"\n最终答案：{result['messages'][-1].content}")