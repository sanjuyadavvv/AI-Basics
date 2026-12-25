import os
from dotenv import load_dotenv
import json
from datetime import datetime
load_dotenv()


CHAT_FOLDER=os.getenv('CHAT_HISTORY')





def list_chat():
    if not os.path.exists(CHAT_FOLDER):
       return []
    chats=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path= os.path.join(CHAT_FOLDER,chat_file_name)
        data=load_chat(path)

        if data is None:
            print(f"skipped unreadbale chat file :{chat_file_name}")
            continue

        chats.append({
                "path":path,
                "title":data.get("title","untitled"),
                "updated":data.get("updated",""),
                "count":len(data["messages"]),
            }
        )    

    chats.sort(key=lambda chat: chat["updated"], reverse=True)
    return chats


def load_chat(path):
    with open(path,"r",encoding='utf-8') as f:
     data=json.load(f)
     
    return data



def save_chats(path, messages):

    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        file_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{file_name}.json")

    data = {
        "title": messages[1]["content"][:40] if len(messages) > 1 else "New Chat",
        "updated": datetime.now().strftime("%Y-%m-%d_%H-%M-%S"),
        "messages": messages
    }

    tmp_path = path + ".tmp"

    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

    os.replace(tmp_path, path)

    return path

    




# def list_chats():
    if  not os.path.exists(CHAT_FOLDER):
        return
    chats=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path=os.path.join(CHAT_FOLDER,chat_file_name)
        print(path)
        data=load_chat(path)

        if data is None:
            print(f"skipped unreadable file {path}")

        chats.append(
          {
              "path":path,
              "title":data.get("title"),
              "updated":data.get("updated"),
              "count":len(data["messages"])
          }
        )

        chats.sort(key=lambda chat:chat["updated"],reverse=True)
        return chats