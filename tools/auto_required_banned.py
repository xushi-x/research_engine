import json
import re
from typing import Dict, List
from research_summarization.llmclient.prompt import SEARCH_FILTER_KEYWORDS_PROMPT_TEMPLATE


def parse_json_from_llm_text(text: str):
    """
    尽量从模型输出中解析 JSON。
    防止模型输出 ```json ... ``` 或多余文字。
    """

    text = text.strip()

    # 去掉 markdown 代码块
    text = re.sub(r"^```json", "", text)
    text = re.sub(r"^```", "", text)
    text = re.sub(r"```$", "", text)
    text = text.strip()

    # 如果模型前后加了废话，就截取第一个 { 到最后一个 }
    start = text.find("{")
    end = text.rfind("}")

    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]

    return json.loads(text)


def generate_search_filter_keywords(
        llm,
        user_question: str
) -> Dict[str, List[str]]:
    """
    根据用户问题，自动生成搜索结果过滤关键词。

    返回：
    {
        "required_keywords": [...],
        "banned_keywords": [...]
    }
    """

    prompt = SEARCH_FILTER_KEYWORDS_PROMPT_TEMPLATE.format(
        user_question=user_question
    )

    response = llm.invoke(prompt)

    # LangChain ChatModel 返回的是 AIMessage，正文在 .content
    content = response.content if hasattr(response, "content") else str(response)

    try:
        data = parse_json_from_llm_text(content)

        required_keywords = data.get("required_keywords", [])
        banned_keywords = data.get("banned_keywords", [])

        # 保证类型正确
        if not isinstance(required_keywords, list):
            required_keywords = []

        if not isinstance(banned_keywords, list):
            banned_keywords = []

        return {
            "required_keywords": required_keywords,
            "banned_keywords": banned_keywords
        }

    except Exception as e:
        print("关键词解析失败：", repr(e))
        print("模型原始输出：")
        print(content)

        # 解析失败时不要让程序崩掉
        return {
            "required_keywords": [],
            "banned_keywords": []
        }