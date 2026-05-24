import time
import random
from typing import List, Dict
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper


def web_search_candidates(
        web_query: str,
        num_results: int,
        max_retries: int = 3
) -> List[Dict]:
    """
    搜索 query，返回候选网页列表。

    增强点：
    1. DuckDuckGo 搜索失败时不会让整个程序崩掉；
    2. 自动重试；
    3. 重试之间等待，降低被限制概率；
    4. 最终失败则返回空列表。
    """

    wrapper = DuckDuckGoSearchAPIWrapper()

    for attempt in range(1, max_retries + 1):
        try:
            raw_results = wrapper.results(web_query, num_results)

            candidates = []

            for r in raw_results:
                candidates.append({
                    "search_query": web_query,
                    "title": r.get("title", ""),
                    "snippet": r.get("snippet", ""),
                    "result_url": r.get("link", "")
                })

            return candidates

        except Exception as e:
            print(f"搜索失败：{web_query}")
            print(f"第 {attempt}/{max_retries} 次尝试失败：{repr(e)}")

            if attempt < max_retries:
                sleep_time = 2 + random.random() * 2
                print(f"等待 {sleep_time:.1f} 秒后重试...")
                time.sleep(sleep_time)
            else:
                print(f"搜索最终失败，跳过该 query：{web_query}")
                return []

def deduplicate_by_url(results: List[Dict]) -> List[Dict]:
    """
    按 URL 去重。
    """

    seen_urls = set()
    unique_results = []

    for item in results:
        url = item.get("result_url", "")

        if not url:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)
        unique_results.append(item)

    return unique_results


def filter_relevant_results(
        results: List[Dict],
        required_keywords: List[str],
        banned_keywords: List[str] = None
) -> List[Dict]:
    """
    根据 title、snippet、url 判断搜索结果是否相关。
    """

    if banned_keywords is None:
        banned_keywords = []

    relevant_results = []

    for item in results:
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        url = item.get("result_url", "")

        text = f"{title} {snippet} {url}".lower()

        # 如果包含明显跑偏词，丢掉
        if any(word.lower() in text for word in banned_keywords):
            continue

        # 如果包含核心关键词，保留
        if any(word.lower() in text for word in required_keywords):
            relevant_results.append(item)

    return relevant_results

def add_source_ids(results):
    """
    给搜索结果添加 source_id，方便后续打分、排序、追踪。
    """
    new_results = []

    for idx, item in enumerate(results, start=1):
        new_item = dict(item)
        new_item["source_id"] = idx
        new_item["score"] = None
        new_item["keep"] = None
        new_item["score_reason"] = ""
        new_results.append(new_item)

    return new_results


def web_search(
        web_query: str,
        num_results: int,
        required_keywords: List[str],
        banned_keywords: List[str] = None
) -> List[Dict]:
    """
    完整搜索函数：
    1. 搜索候选网页；
    2. 按 URL 去重；
    3. 过滤不相关结果；
    4. 返回相关网页。
    """

    required_keywords = required_keywords or []
    banned_keywords = banned_keywords or []

    candidates = web_search_candidates(
        web_query=web_query,
        num_results=num_results
    )

    if not candidates:
        return []

    unique_candidates = deduplicate_by_url(candidates)

    relevant_results = filter_relevant_results(
        results=unique_candidates,
        required_keywords=required_keywords,
        banned_keywords=banned_keywords
    )

    return relevant_results

