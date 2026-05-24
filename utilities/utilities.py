import json

def to_obj(s):
    #将LLM输出的字符转成JSON格式
    try:
        return json.loads(s)
    except Exception:
        return {}