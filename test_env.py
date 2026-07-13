import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

if api_key:
    print("成功读取到 DEEPSEEK_API_KEY")
    print("Key 前 6 位是：", api_key[:6])
else:
    print("没有读取到 DEEPSEEK_API_KEY")