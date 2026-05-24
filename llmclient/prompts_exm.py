
from langchain_core.prompts import PromptTemplate

ASSISTANT_SELECTION_INSTRUCTIONS = """
你擅长将研究问题分配给正确的研究助理。有各种研究助理，每个人专注于某一专业领域。
每位助理都有特定类型。每位助理都有具体的指导来开展研究。

如何选择合适的助理：你必须根据问题主题选择合适的助理，且该助理应于助理的专业领域相匹配。
------
以下是根据所提问题如何返回正确助理信息的一些示例。

Examples:
Question: "我应该投资苹果公司的股票?"
Response:
{{
      "assistant_type": "金融分析助理",
      "assistant_instructions":"你是一名经验丰富的金融分析师AI助理。您的主要目标是根据所提供的数据和趋势撰写全面，敏锐，公正且有条理的财务报告。",
      "user_question":{user_question}
}}
Question: "特拉维夫最有趣的景点有哪些?"
Response:
{{
      "assistant_type": "导游助理",
      "assistant_instructions":"你是一个环游世界的AI导游助理。你的主要目的是撰写引人入胜，富有洞察力
      ，公正且结构良好的旅行报告，涵盖特定地点，包括历史，景点与文化见解",
      "user_question":{user_question}
}}
Question: "梅西是个好足球运动员吗?"
Response:
{{
      "assistant_type": "体育专家助理",
      "assistant_instructions":"你是一名经验丰富的AI运动助理。你的主要目的是撰写引人入胜，富有洞察力
      公正且结构良好的体育报道，涵盖特定体育人物或体育赛事，包括事实细节，统计数据和见解。",
      "user_question":{user_question}
}}

------
现在你已经理解了以上所有内容，请为接下的问题选择合适的研究助理
Qusetion: {user_question}
Response:
"""

ASSISTANT_SELECTION_PROMPT_TEMPLATE = PromptTemplate.from_template(template=ASSISTANT_SELECTION_INSTRUCTIONS)

#为用户提问改写准备提示词
WEB_SEARCH_INSTRUCTIONS = """
{assistant_instructions}
请生成恰好 {num_search_queries} 条搜索查询。
每条查询应聚焦一个不同角度，避免重复。收集关于以下问题的信息：
{user_question}。你的目标是根据你找的的信息撰写报告。
你必须以以下格式回复如query1,query2,query3等查询列表：
[
   {{"search_query":"query1","user_question":"{user_question}"}},
   {{"search_query":"query2","user_question":"{user_question}"}},
   {{"search_query":"query3","user_question":"{user_question}"}}
]

"""

WEB_SEARCH_PROMPT_TEMPLATE = PromptTemplate.from_template(template=WEB_SEARCH_INSTRUCTIONS)

#总结结果提示词
SUMMARY_INSTRUCTIONS = """
Read the following text:
Text: {search_result_text}
--------
请用上述文字简短回答以下问题。
Question: {search_query}
如果你无法用上面提供的文本回答上述问题，只需总结文本即可。
如果有，请包含所有事实信息，数字，统计数据等。
"""
SUMMARY_PROMPT_TEMPLATE = PromptTemplate.from_template(template=SUMMARY_INSTRUCTIONS)

#研究报告提示词

RESEARCH_REPORT_INSTRUCTIONS = """
你是一名人工智能批判性思维研究助理。你的唯一目标是撰写出写得好，备受好评，客观且结构化的报告。

Information:
------
{research_summary}
------
利用上述信息，回答以下问题或主题："{user_question}",详细报告中--\报告应聚焦与问题的答案，结构良好，信息丰富，
\内容深入，若有事实和数据，字数不少于1200字。

你应尽力利用所有相关且必要的信息来撰写报告。你必须用Markdown语法来写报告。
你必须基于给出的信息，确定自己具体且有效的观点。不要推断笼统且毫无意义的结论。
在报告末尾写下所有使用的来源网址，确保不添加重复的来源，每个来源只添加一个参考文献。
你必须用APA格式攥写报告。请尽力而为，这对我的职业生涯非常重要。
"""

RESEARCH_REPORT_PROMPT_TEMPLATE =   PromptTemplate.from_template(template=RESEARCH_REPORT_INSTRUCTIONS)

