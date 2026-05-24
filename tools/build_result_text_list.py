import re


from research_summarization.tools.web_scraping import web_scraping


def is_bad_scraped_text(text: str) -> bool:
    """
    判断网页抓取是否失败。
    """

    if not text:
        return True

    bad_signals = [
        "无法检索网页",
        "Could not retrieve",
        "HTTPError",
        "ConnectionError",
        "状态码202",
        "状态码403",
        "状态码404",
        "状态码500",
        "Access Denied",
        "Forbidden",
        "Just a moment",
        "Enable JavaScript",
    ]

    return any(signal.lower() in text.lower() for signal in bad_signals)
def cut_to_relevant_part(text: str, required_keywords: list[str]) -> str:
    """
    从更像正文的位置开始截取。
    优先找正文特征词，而不是只找 Astorga。
    """

    if not text:
        return ""

    lower_text = text.lower()

    content_markers = [
        "阿斯托爾加位在",
        "阿斯托加是",
        "阿斯托尔加是",
        "阿斯托加位于",
        "歷史古城",
        "主要景點",
        "必訪景點",
        "大教堂",
        "主教宮",
        "巧克力博物館",
        "古羅馬",
        "roman",
        "cathedral",
        "episcopal palace",
        "chocolate museum",
        "camino de santiago",
    ]

    positions = []

    # 优先找正文特征词
    for marker in content_markers:
        pos = lower_text.find(marker.lower())
        if pos != -1:
            positions.append(pos)

    # 如果找不到正文特征词，再找 required_keywords
    if not positions:
        for kw in required_keywords:
            kw = kw.strip()
            if not kw:
                continue

            pos = lower_text.find(kw.lower())
            if pos != -1:
                positions.append(pos)

    if not positions:
        return text

    start = max(min(positions) - 80, 0)

    return text[start:]

def clean_scraped_text(text: str) -> str:
    """
    清洗网页文本中的导航栏、菜单、页脚等噪声。
    """

    if not text:
        return ""

    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)

    garbage_patterns = [
        # 英文噪声
        r"Jump to content",
        r"Skip to content",
        r"Main menu",
        r"Navigation",
        r"Search",
        r"Copyright.*",
        r"Privacy Policy",
        r"Terms.*",
        r"Cookie.*",

        # 简体中文噪声
        r"跳至内容",
        r"主菜单",
        r"搜索：?",
        r"滚动至顶部",

        # 繁体中文噪声
        r"跳至主要內容",
        r"找不到符合條件的結果",
        r"首頁",
        r"朝聖之路攻略",
        r"準備指南",
        r"路線介紹",
        r"裝備",
        r"住宿",
        r"交通",
        r"預算",
        r"出發季節",
        r"體能準備",
        r"App 推薦",
        r"證書領取",
        r"美食住宿交通花費紀錄",
        r"朝聖日記心得",
    ]

    for pattern in garbage_patterns:
        text = re.sub(pattern, " ", text, flags=re.IGNORECASE)

    # 英文粘连词拆开，如 MainMenu -> Main Menu
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)

    # 再压缩空白
    text = re.sub(r"\s+", " ", text).strip()

    return text

def build_result_text_list(
        search_query_and_result_url_list,
        result_text_max_characters,
        required_keywords,
        min_text_characters=200
):
    """
    抓取网页正文，清洗，并保留可用于摘要的文本。
    """

    result_text_list = []

    for item in search_query_and_result_url_list:

        url = item.get("result_url", "")
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        search_query = item.get("search_query", "")

        print(f"正在抓取：{url}")

        raw_text = web_scraping(url)
        used_fallback = False

        if is_bad_scraped_text(raw_text):
            print(f"网页抓取失败，使用 title + snippet 兜底：{url}")
            raw_text = f"{title}. {snippet}"
            used_fallback = True

        cleaned_text = clean_scraped_text(raw_text)
        cleaned_text = cut_to_relevant_part(cleaned_text, required_keywords)

        if len(cleaned_text) < min_text_characters:
            fallback_text = f"{title}. {snippet}".strip()

            if len(fallback_text) >= 50:
                cleaned_text = fallback_text
                used_fallback = True
            else:
                print(f"跳过无有效内容网页：{url}")
                continue

        result_text_list.append({
            "source_id": item.get("source_id", ""),
            "search_query": search_query,
            "title": title,
            "snippet": snippet,
            "result_url": url,
            "llm_score": item.get("llm_score", 0),
            "keep": item.get("keep", False),
            "score_reason": item.get("score_reason", ""),
            "result_text": cleaned_text[:result_text_max_characters],
            "used_fallback": used_fallback
        })

    return result_text_list