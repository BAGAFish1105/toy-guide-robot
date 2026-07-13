import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

messages = [
    {
        "role": "system",
        "content": "你是一个中文助手，回答要简洁清楚。"
    }
]

print("DeepSeek 聊天助手已启动。输入 exit 退出。")

while True:
    user_input = input("\n你：").strip()

    if not user_input:
        continue

    if user_input.lower() in ["exit", "quit", "q"]:
        print("已退出。")
        break

    messages.append({
        "role": "user",
        "content": user_input
    })

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=messages
    )

    answer = response.choices[0].message.content

    messages.append({
        "role": "assistant",
        "content": answer
    })

    print("\n助手：")
    print(answer)