from openai import OpenAI
import os 
from dotenv import load_dotenv
from tools import TOOLS , FUNCTION_NAME_TO_FUNCTION_MAP
import json

from types import SimpleNamespace

from utilities.utils import log 

from run_tools import run_tool

load_dotenv()



client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)



# message=[]

message=[
    {
        "role":"system",
        "content":"You are a humble agent answer in 20 words  any questions related to the company's policy like leave,hiring you must first call search_knowledge_base do not use outside knowldge for company facts  .if you coun not find an answer say exactly i could not find this in the knowldge base "
        
    }
]


MAX_STEPS=5



# convertsao our collected tool calls in dictionary format tat the api expects in assistant message 

def build_tool_calls_payload(tool_calls):
    payload=[]
    for tool_call in tool_calls:
     tool_call_dict={
        "id":tool_call.id,
        "type":"function",
        "function":{
            "name":tool_call.function.name,
            "arguments":tool_call.function.arguments
        }


    }

    payload.append(tool_call_dict)
    return payload


calls={}



def stream_chat(history):
    stream=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,   
        tools=TOOLS,
        stream=True
    )
    full_response=""
    calls={}
    label_printed=False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta=chunk.choices[0].delta

            # content streaming
            if delta.content:
                if not label_printed:
                    print("Assistant:",end=" ",flush=True)
                    label_printed=True
                # print(delta.content,end=" ",flush=True)
                full_response+=delta.content


            # tool call streaming
            if delta.tool_calls:
                print(f"caling tools in delta {delta.tool_calls}")
                for tc in delta.tool_calls:
                    obj=calls.setdefault(
                        tc.index,
                        SimpleNamespace(
                            id=None,
                            function=SimpleNamespace(name="",arguments="")
                        )
                    )
                    if tc.id:
                        obj.id=tc.id
                    if tc.function and tc.function.name:
                        obj.function.name+=tc.function.name
                    if tc.function and tc.function.arguments:
                        obj.function.arguments+=tc.function.arguments

    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls={}

            
        if(label_printed):
            print()  # for new line after assistant response
        calls_list=[]
        for key in sorted(calls):
           calls_list.append(calls[key])
        return full_response,calls_list
    
    for chunk in stream:
        if not chunk.choices:
            continue
        delta=chunk.choices[0].delta

        # content streaming
        if delta.content:
            if not label_printed:
                print("Assistant:",end=" ",flush=True)
                label_printed=True
            # print(delta.content,end=" ",flush=True)
            full_response+=delta.content


        # tool call streaming
        if delta.tool_calls:
            for tc in delta.tool_calls:
                obj=calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None,
                        function=SimpleNamespace(name="",arguments="")
                    )
                )
                if tc.id:
                    obj.id=tc.id
                if tc.function and tc.function.name:
                    obj.function.name+=tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments+=tc.function.arguments



        
    if(label_printed):
        print()  # for new line after assistant response
    calls_list=[]
    for key in sorted(calls):
       calls_list.append(calls[key])
    return full_response,calls_list







while True:
    user_input=input("Enter your message ")      #Hii how are you ,what's the weather in delhi 
    if user_input.lower() in ["exit","quit","bye"]:
        break

    message.append({
        "role":"user",
        "content":user_input
    })                                        #message updated 


# chained tool calling 
    
    for steps in range(MAX_STEPS):
                                                   #LLM calling  - decided to call a tool 
        # response=client.chat.completions.create(
        #         model=os.getenv("MODEL"),
        #         messages=message,
        #         tools=TOOLS   
        #     )
        

        full_response,tool_calls=stream_chat(message)


        # msg=response.choices[0].message            #sent a response inwhich it decided to call  a tool 


        if not tool_calls:
            break
            
        
        message.append(
            {
                "role":"assistant",
                "content":full_response,
                "tool_calls":build_tool_calls_payload(tool_calls)
            }
        )                #message updated  (1 tool call)


        log(f"Step {steps+1} : model requested {len(tool_calls)} tool call  ")

        for tool_call in tool_calls:
            result =run_tool(tool_call)
            message.append({
               "role":"tool",
               "tool_call_id":tool_call.id,
               "content":str(result)

            })
        #    again call LLm to generate the final answer we have user question and the api resposne  now to generate final andwer we will call LLM
        response=client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message
        )
        msg=response.choices[0].message

    else:
        # in python else run only if for loop runs completely and does not break before
        print("We ran out of steps ")


    
    message.append({
        "role":"assistant",
        "content":msg.content
    })

    print(response.choices[0].message.content or "")





#limitations in this code
# every tool calling cost time and token 
# chained tool calling an run indefinetly

# tool1 ->tool2->tool3 
# if tool1 is wrong the same wrong answer goes to every other calling 
#LLM is  non deterministic
# prompt - read web page  - big concern (froad )


