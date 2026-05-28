from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import subprocess
import tempfile
import os

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="deepseek-v4-pro",
    temperature=0
)

# ─────────────────────────────────────────
# 代码执行工具（沙箱执行，有超时限制）
# ─────────────────────────────────────────
@tool
def execute_python(code: str) -> str:
    """执行 Python 代码并返回输出结果。
    适用场景：需要动态计算、数据处理、生成图表时使用。
    注意：代码会在独立进程中执行，有10秒超时限制。
    """
    try:
        # 写入临时文件执行，比 eval 更安全
        with tempfile.NamedTemporaryFile(
            mode='w', suffix='.py', delete=False, encoding='utf-8'
        ) as f:
            f.write(code)
            tmp_path = f.name

        result = subprocess.run(
            ['python', tmp_path],
            capture_output=True,
            text=True,
            timeout=10,
            encoding='gbk'
        )

        os.unlink(tmp_path)  # 删除临时文件

        if result.returncode == 0:
            return result.stdout or "代码执行成功，无输出"
        else:
            return f"执行错误：{result.stderr}"

    except subprocess.TimeoutExpired:
        return "执行超时（超过10秒）"
    except Exception as e:
        return f"执行失败：{e}"


# ─────────────────────────────────────────
# 测试
# ─────────────────────────────────────────
tools = [execute_python]
agent = create_agent(llm, tools)

tasks = [
    "用Python计算1到100的所有质数，并统计个数",
    "用Python生成一个包含10个随机数的列表，然后排序输出",
    "用Python写一段代码，统计字符串'hello world hello python'中每个单词出现的次数",
]

for task in tasks:
    print(f"\n{'='*50}")
    print(f"任务：{task}")
    print('='*50)
    result = agent.invoke({"messages": [("human", task)]})
    print(f"结果：{result['messages'][-1].content}")