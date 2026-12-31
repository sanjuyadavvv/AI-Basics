import asyncio
from fastmcp import Client
from pathlib import Path
import json
import os 
from dotenv import load_dotenv
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler


from openai import OpenAI
load_dotenv()



SERVER_FILE="mcp_servers/utilserver.py"

# SERVER_FILE="mcp_servers/KnowledeBase/knowledgeBaseServer.py"

# SERVER_FILE="mcp_servers/news_server.py"


SAMPLE_INPUTS={"search_knowledge_base":{"query":"How many casual leaves does the company allow ?"},
               "get_current_weather":{"city":"Haryana"}}





client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)







def result_to_text(result):
    parts = []

    if result.content:
        for item in result.content:
            if item.type == "text":
                try:

                    # json .loads converts the function into dictionary 
                    data = json.loads(item.text)

                    if(type(data)==dict and data.get("current")):
                        temp = data.get("current", {}).get("temp_c")

                        if temp is not None:
                          parts.append(f"Temperature: {temp}°C")
                    else:
                        parts.append(item.text)

                except json.JSONDecodeError:
                    parts.append(item.text)

    return "\n".join(parts).strip()

        


# async def main():
#     async with Client(Path(SERVER_FILE)) as client:
#         tools=await client.list_tools()
#         print(f"{SERVER_FILE} has {len(tools)} tool(s) \n")
#         for tool in tools:
#             print("Tool : ",tool.name)
#             print("Desciption :",tool.description)
#             print("Inputs :",tool.input_schema)

#             result=await client.call_tool(tool.name,SAMPLE_INPUTS.get(tool.name,{}))
#             print(f"Result : ,{result_to_text(result)}")
#             # print(f"Result is : {result}")
#             print()




def convert_mcp_tools_to_openai(tools):
    openai_tools=[]
    for tool in tools:
        openai_tools.append({
            "type":"function",
            "function":{
                "name":tool.name,
                "description":tool.description or "",
                "parameters":tool.input_schema
            }
        })

    return openai_tools




messages=[]




async def generate_daily_ai_report(mcp_client):
   
    today=datetime.now().strftime("%Y-%m-%d")

    os.makedirs("reports",exist_ok=True)
    file_path=Path("reports")/f"ai_news_{today}.txt"

    if file_path.exists():
            print("Today's report already exist")
            print("skipping report generation")
            return 



    print("Generating daily AI Report ... ")
    

    # result=await mcp_client.call_tool("search_ai_news",{})
    result=await mcp_client.call_tool("get_ai_news",{})
    news=result_to_text(result)

    report_messages = [
        {
            "role":"system",
            "content":"""f"Today's date is {today}. Your training data is outdated. "
               "When a tool returns news or data, treat it as current and accurate, "
               "and answer from it, not from your own memory."
            
            """
        },{
            
            "role": "user",
            "content": f"""
            Generate today's AI news report
            using the following news data:

            {news}
            """
        }
    ]


    response = await asyncio.to_thread(
    client.chat.completions.create,
    model=os.getenv("MODEL"),
    messages=report_messages
)

    report=response.choices[0].message.content


    print("\n========== DAILY AI REPORT ==========")
    print(report)
    print("=====================================\n")
    


    

    file_path.write_text(report,encoding="utf-8")
    print("Reports saved successfully :",{file_path})


    # Email the generated report
    email_result = await mcp_client.call_tool(
            "send_email",
            {
                "recipients": ["raashayadav@gmail.com"],
                "subject": f"AI Report - {today}",
                "body": report
            }
        )

    print("Email result:", result_to_text(email_result))

   



async def main():
    async with  Client(Path(SERVER_FILE))  as mcp_client:

        schedular =AsyncIOScheduler(
            timezone="Asia/kolkata"
        )

        schedular.add_job(
            generate_daily_ai_report,
            trigger="cron",
            hour=9,
            minutes=30,
            args=[mcp_client],
            id="daily_ai_report",
            max_instances=1,
            coalesce=True
        )


        schedular.start()
        print("Scheduler started!")
        print("Daily AI reports for 8 AM.")
        
        mcp_tools=await mcp_client.list_tools()
        print("Available MCP tools:")
        TOOLS=convert_mcp_tools_to_openai(mcp_tools)
        print("Number of Tools registeres with AI are :",len(TOOLS))
        while True:
            user_input= await asyncio.to_thread(input,"You: ")

            if user_input.lower().strip() in ["exit", "quit"]:
                break
            messages.append({
                "role":"user",
                "content":user_input
            })


            response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS
            )


            msg=response.choices[0].message
            print("Tool called",msg.tool_calls)
            # print("AI response :",msg.content)
            if(msg.tool_calls):
                messages.append(msg)
                for tool_call in msg.tool_calls:
                    func_name=tool_call.function.name
                    func_args=tool_call.function.arguments or "{}"

                    func_args=json.loads(func_args)

                    print("Executing MCP tool",func_name)


                    result=await mcp_client.call_tool(
                        func_name,
                        func_args
                    )


                    tool_result=result_to_text(result)
                    

                    messages.append({
                        "role":"tool",
                        "tool_call_id":tool_call.id,
                        "content":tool_result                    })




                    response=client.chat.completions.create(
                        model=os.getenv("MODEL"),
                        messages=messages,
                        tools=TOOLS
                    )


                    msg=response.choices[0].message
                    # news_items = msg.content.split("\n")

                    # for item in news_items:
                    #   if item.strip():
                    #    print(item)

            else :
                print("AI :",msg.content)
                       
                messages.append({
                    "role":"assistant",
                    "content":msg.content
                })
            
                 






asyncio.run(main())
