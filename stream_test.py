import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
from tools import TOOLS


client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


message=[
    {
        "role":"system",
        "content":"You are a humble agent answer in 10 words"
    }
]


user_input= input("Enter your question ")

message.append({
    "role":"user",
    "content":user_input
})

stream=client.chat.completions.create(
       model=os.getenv("MODEL"),
       messages=message,
       tools=TOOLS,
       stream=True
)


full_response=""

for chunk in stream:
    if not chunk.choices:
        continue

    piece=chunk.choices[0].delta.content
    if piece:
        print(piece,end=" ",flush=True)
        full_response+=piece


message.append({
    "role":"assistant",
    "content":full_response
})

#  Controls output buffering. Normally, Python collects output in a temporary storage area (a buffer) and writes it in chunks to save system resources. Setting flush=True forces Python to empty that buffer immediately


# flush - does not put the result in the temporray buffer 


# pythin prints new line as well you need to tell to not print  next line 

