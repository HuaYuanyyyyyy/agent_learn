from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_tavily import TavilySearch

search_tool = TavilySearch(
    max_results=5,
    tavily_api_key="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"
)

llm = ChatOpenAI(
    api_key="sk-nMorkI9vSXsNORHwtnNBTwB0WYk8wEEHi2KY5qTnhddbG2CH",
    base_url="https://onetoken.one/v1",
    model="deepseek-v4-pro",
    temperature=0
)

# DuckDuckGo 不需要 API key，直接用
search = search_tool

@tool
def web_search(query: str) -> str:
    """搜索互联网获取实时信息。输入搜索关键词，返回搜索结果。
    适用场景：需要获取最新信息、新闻、实时数据时使用。
    """
    return search.run(query)

tools = [web_search]
agent = create_agent(llm, tools)

questions = [
    "搜索五条2026年5月20号AI最新发展动态",
    "2026年5月20号人民币对美元汇率是多少？",
]

for q in questions:
    print(f"\n{'='*50}")
    print(f"问题：{q}")
    print('='*50)
    result = agent.invoke({"messages": [("human", q)]})
    print(f"答案：{result['messages'][-1].content}")