import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
from tools import TOOLS

from types import SimpleNamespace
client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


message=[
    {
        "role":"system",
        "content":"You are a humble agent answer in 20 words  any questions related to the company's policy like leave,hiring you must first call search_knowledge_base do not use outside knowldge for company facts  .if you coun not find an answer say exactly i could not find this in the knowldge base "
        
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


response=client.chat.completions.create(
       model=os.getenv("MODEL"),
       messages=message,
       tools=TOOLS,
)

print('response is ',response.choices[0].message.content)
full_response=""


c={}
for chunk in stream:
    if not chunk.choices:
        continue

    delta=chunk.choices[0].delta

    if delta.content:
     full_response += delta.content
    # print(delta.content, end="", flush=True)

    print(delta.tool_calls)
    for tc in (delta.tool_calls or []):
        obj = c.setdefault(
    tc.index,
    SimpleNamespace(
        id="",
        function=SimpleNamespace(
            name="",
            arguments=""
        )
    )
)
        if tc.id:
            obj.id=tc.id
        if tc.function and tc.function.name:
            obj.function.name+=tc.function.name
        if tc.function and tc.function.arguments:
            obj.function.arguments+=tc.function.arguments

message.append({
    "role":"assistant",
    "content":full_response
})











#  Controls output buffering. Normally, Python collects output in a temporary storage area (a buffer) and writes it in chunks to save system resources. Setting flush=True forces Python to empty that buffer immediately


# flush - does not put the result in the temporray buffer 


# pythin prints new line as well you need to tell to not print  next line 

# set deafult check  if the key is present then returns that only and if it does not then  i creates a object 
# now we get index 0 initially it creates and later on it just uses that 


# index 0 is the key in the dictionary, and the name and arguments keep getting updated inside the same object.