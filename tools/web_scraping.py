import re
import requests
from bs4 import BeautifulSoup


def web_scraping(url: str) -> str:
    """
    抓取网页正文。
    尽量删除导航栏、页脚、脚本、菜单等无关内容。
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code != 200:
            return f"无法检索网页：状态码{response.status_code}"

        soup = BeautifulSoup(response.text, "html.parser")

        # 删除明显不是正文的标签
        for tag in soup([
            "script",
            "style",
            "noscript",
            "nav",
            "header",
            "footer",
            "aside",
            "form",
            "svg",
            "button"
        ]):
            tag.decompose()

        # 优先找 article / main 正文区域
        main_content = (
            soup.find("article")
            or soup.find("main")
            or soup.find("div", class_=re.compile("content|article|post|entry|main", re.I))
            or soup.body
        )

        if main_content is None:
            return ""

        text = main_content.get_text(separator=" ", strip=True)

        # 压缩空白
        text = re.sub(r"\s+", " ", text).strip()

        return text

    except Exception as e:
        return f"无法检索网页：{repr(e)}"