from research_summarization.tools.auto_required_banned import generate_search_filter_keywords
from research_summarization.tools.build_result_text_list import build_result_text_list
from research_summarization.tools.web_scraping import web_scraping
import time
import uuid
from research_summarization.tools.web_searching import web_search
from research_summarization.llmclient.client import get_openaillm, get_ollamallm
from research_summarization.utilities.utilities import to_obj
from research_summarization.llmclient.prompt import (
  ASSISTANT_SELECTION_PROMPT_TEMPLATE,
  WEB_SEARCH_PROMPT_TEMPLATE,
  SEARCH_RESULT_SCORING_PROMPT_TEMPLATE,
  SUMMARY_PROMPT_TEMPLATE,
  RESEARCH_REPORT_PROMPT_TEMPLATE
)

NUM_SEARCH_QUERIES = 2
NUM_SEARCH_RESULTS_PRE_QUERY =3
RESULT_TEXT_MAX_CHARACTERS = 2000

question = '我在西班牙啊斯托加可以看到和做些什么？'

llm = get_openaillm()
score_llm = get_ollamallm()

#在生成网页搜索和收集结果的过程中，第一步是执行LLM提示，根据用户
#的研究问题确定正确的研究助手及相关指令
assistant_selection_prompt = ASSISTANT_SELECTION_PROMPT_TEMPLATE.format(user_question=question)
assistant_instructions = llm.invoke(assistant_selection_prompt)


assistant_instructions_dict = to_obj(assistant_instructions.content)

#根据原始用户调研问题生成网页搜索

web_search_prompt = WEB_SEARCH_PROMPT_TEMPLATE.format(
  assistant_instructions=assistant_instructions_dict['assistant_instructions'],
  num_search_queries=NUM_SEARCH_QUERIES,
  user_question=assistant_instructions_dict['user_question']
)
web_search_queries = llm.invoke(web_search_prompt)

web_search_queries_list = to_obj(web_search_queries.content.replace('\n', ''))

# 先根据用户问题自动生成过滤关键词
search_filter = generate_search_filter_keywords(
    llm=llm,
    user_question=question
)

required_keywords = search_filter["required_keywords"]
banned_keywords = search_filter["banned_keywords"]

print("自动生成 required_keywords:", required_keywords)
print("自动生成 banned_keywords:", banned_keywords)

searches_and_result = []

for wq in web_search_queries_list:
    search_query = wq["search_query"]

    print(f"正在搜索：{search_query}")

    results = web_search(
        web_query=search_query,
        num_results=NUM_SEARCH_RESULTS_PRE_QUERY,
        required_keywords=required_keywords,
        banned_keywords=banned_keywords
    )

    searches_and_result.append({
        "search_query": search_query,
        "result": results
    })

    # 每个 query 之间稍微等一下，降低搜索失败概率
    time.sleep(1.5)
print(searches_and_result)
search_query_and_result_url_list = []
for qr in searches_and_result:
    for r in qr['result']:
        search_query_and_result_url_list.append({
            'source_id':str(uuid.uuid4()),
            'search_query': qr['search_query'],
            'title': r.get('title', ''),
            'snippet': r.get('snippet', ''),
            'result_url': r.get('result_url', '')
        })
print (search_query_and_result_url_list)

score_search_prompt = SEARCH_RESULT_SCORING_PROMPT_TEMPLATE.format(user_question=question,search_results=search_query_and_result_url_list)
score_response= llm.invoke(score_search_prompt)
score_text = score_response.content if hasattr(score_response, "content") else str(score_response)

print("模型评分原始 JSON：")
print(score_text)

search_scores = to_obj(score_text)

print("解析后的评分结果：")
print(search_scores)

score_map = {
    item["source_id"]: item
    for item in search_scores
}

for item in search_query_and_result_url_list:
    source_id = item["source_id"]

    if source_id in score_map:
        item["llm_score"] = score_map[source_id].get("score", 0)
        item["keep"] = score_map[source_id].get("keep", False)
        item["score_reason"] = score_map[source_id].get("reason", "")
    else:
        item["llm_score"] = 0
        item["keep"] = False
        item["score_reason"] = "模型没有返回该 source_id 的评分"

selected_results = [
    item for item in search_query_and_result_url_list
    if item.get("keep") is True and item.get("llm_score", 0) >= 7
]

selected_results = sorted(
    selected_results,
    key=lambda x: x.get("llm_score", 0),
    reverse=True
)


print("第一轮打分后保留网页数量：", len(selected_results))
print(selected_results)

for item in selected_results:
    print("source_id：", item.get("source_id", ""))
    print("分数：", item["llm_score"])
    print("标题：", item["title"])
    print("网址：", item["result_url"])
    print("理由：", item["score_reason"])
    print("-" * 80)

MAX_SCRAPE_RESULTS = 3
selected_results = selected_results[:MAX_SCRAPE_RESULTS]
# 如果太少，就放宽到 6 分
if len(selected_results) < 3:
    selected_results = [
        item for item in search_query_and_result_url_list
        if item.get("keep") is True and item.get("llm_score", 0) >= 6
    ]

    selected_results = sorted(
        selected_results,
        key=lambda x: x.get("llm_score", 0),
        reverse=True
    )[:MAX_SCRAPE_RESULTS]

print("准备抓取网页数量：", len(selected_results))

for item in selected_results:
    print(item["llm_score"], item["title"], item["result_url"])
#Scraping the web results
result_text_list = build_result_text_list(
   search_query_and_result_url_list=selected_results,
   result_text_max_characters=RESULT_TEXT_MAX_CHARACTERS,
   required_keywords=required_keywords
)
print("抓取后有效网页数量：", len(result_text_list))

for item in result_text_list:
    print("source_id：", item.get("source_id", ""))
    print("标题：", item.get("title", ""))
    print("网址：", item.get("result_url", ""))
    print("是否使用兜底：", item.get("used_fallback", False))
    print("正文长度：", len(item.get("result_text", "")))
    print("正文预览：", item.get("result_text", "")[:500])
    print("-" * 80)
