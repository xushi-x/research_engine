from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os
load_dotenv()
def get_openaillm():
    return ChatOpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
    model ="qwen3-max"
)

def get_ollamallm():
    return  ChatOllama(
        base_url="http://localhost:11434",
        model = "deepseek-r1:8b"
    )