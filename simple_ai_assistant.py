from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS,FUNCTION_NAME_TO_FUNCTION_MAP
import json
import os

from fastmcp import client


from memory import list_chat,load_chat,save_chats
# load_dotenv()   #looks for env file in the current directory and loads the environment variables from it


load_dotenv()


client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


SYSTEM_MESSAGE={
   "role":"system",
   "content":"Act like you are a  humble agent  and answer in 30 words "
}


messages=[SYSTEM_MESSAGE]
chat_file_path = None

print("running simple ai assistant file  ")
# # response=client.chat.completions.create(
# #     model=os.getenv("MODEL"),
# #     messages=[
# #         {"role": "user", 
# #          "content": "Hello LLM"}
# #     ]
# # )

# # print("LLM response")

# # print(response)

# # print(response.choices[2].message.content)  #response from LLM model 

# # print(len(response.choices))



# # code for conversation loop  lec-4 


# basic tool calling 


# while True:
#   user_input=  input("you:")
#   if user_input.lower() in ["exit","quit","bye"]:
#     break
#   response=client.chat.completions.create(
#     model=os.getenv("MODEL"),
#     messages=[{
#       "role":"user",
#       "content":user_input
#     }]
#   )
#   print("Assistant:",response.choices[0].message.content)






existing_chats=list_chat()
print('existing chats are ',existing_chats)

if existing_chats:
    last_chat = existing_chats[0]
    answer = input(f"continue your last chat {last_chat['title']}? (y/n): ").strip().lower()

    if answer == 'y':
        data = load_chat(last_chat["path"])

        if data is not None:
            messages = [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path = last_chat["path"]


def show_chat(chats):
     chat_number=1
     for chat in chats:
        title=chat['title']
        count=chat['count']
        updated=chat['updated']

        print(f"{chat_number} {title}-{count} messages last updated :{updated}")
        chat_number+=1

# code for context memory lec-5 


while True:
  user_input=input("You:")

  command=user_input.strip().lower()


  if command=='/new':
    messages=[SYSTEM_MESSAGE]
    chat_file_path=None
    continue


  if command=='/chat':
     chats=list_chat()
     if chats:
       show_chat(chats)
     else:
       print("No saved chats yet")
     continue


  if command=='/resume':
      chats=list_chat()
      print(f"lenght of chats is {len(chats)}")
      if not chats:
        continue
      show_chat(chats)
      choice=input(' Enter the chat number  to resume (press enter to cancel)')

      choice=choice.strip()
      if not choice.isdigit() or not (1<=int(choice)<=len(chats)):
         print("invalid chats")
         continue
  
      picked_chat=chats[int(choice)-1]
      data=load_chat(picked_chat["path"])
      if data is None:
         print("that  chat could not be open")
      else :
          messages = [SYSTEM_MESSAGE] + data["messages"]
          chat_file_path = picked_chat["path"]

          print("Chat resumed:", picked_chat["title"])
      continue
  if user_input.lower() in ["exit","quit","bye"]:
    break
  messages.append({"role":"user","content":user_input})


  response=client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=messages,
    tools=TOOLS

  )


  msg=response.choices[0].message
  if msg.tool_calls:
    messages.append(msg)
    for tool_call in msg.tool_calls:
      func_name=tool_call.function.name
      func_args= tool_call.function.arguments or "{}"

      func_args=json.loads(func_args)
      fn=FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
      result= fn(**func_args)
      messages.append({
        "role":"tool",
        "tool_call_id":tool_call.id,
        "content":str(result)

      })
      # 2d call to LLM to send the tool result and get the final response from LLM
    

    messages.append({
    "role": "assistant",
    "content": msg.content
    })

    response=client.chat.completions.create(
              model=os.getenv("MODEL"),
              messages=messages,
              tools=TOOLS
            )
          
    msg=response.choices[0].message
    print("Assitant :",msg.content)

  else:
     messages.append(
        {
           "role":"assistant",
           "content":msg.content
        }
     )
     chat_file_path=save_chats(chat_file_path,messages[1:])
     print(f"Assiatant: {msg.content}")
  



 