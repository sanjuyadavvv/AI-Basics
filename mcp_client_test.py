import asyncio
from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport
from pathlib import Path
import json
import os 
from dotenv import load_dotenv
from datetime import datetime
from zoneinfo import ZoneInfo

import sys
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler


from openai import OpenAI
load_dotenv()

# Shows scheduler messages and job errors in the console / host logs
logging.basicConfig(level=logging.INFO)



SERVER_FILE="mcp_servers/utilserver.py"

# The MCP server runs as a separate process and does NOT inherit our environment
# variables by default. On a server / GitHub Actions there is no .env file, so we
# pass the keys the server needs explicitly.
SERVER_ENV_KEYS=["TAVILY_API_KEY","WEATHER_API_KEY","EMAIL_ADDRESS","EMAIL_PASSWORD"]


def make_mcp_client():
    server_env={key:os.environ[key] for key in SERVER_ENV_KEYS if os.getenv(key)}
    return Client(PythonStdioTransport(SERVER_FILE, env=server_env))

# SERVER_FILE="mcp_servers/KnowledeBase/knowledgeBaseServer.py"

# SERVER_FILE="mcp_servers/news_server.py"


SAMPLE_INPUTS={"search_knowledge_base":{"query":"How many casual leaves does the company allow ?"},
               "get_current_weather":{"city":"Haryana"}}


# Comma-separated list in .env, e.g. RECIPIENTS=a@gmail.com,b@gmail.com
RECIPIENTS=[email.strip() for email in os.getenv("RECIPIENTS","").split(",") if email.strip()]
if not RECIPIENTS:
    raise ValueError("RECIPIENTS is missing in .env (comma-separated email addresses)")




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




async def generate_daily_ai_report(mcp_client, skip_if_exists=True):

    # India date, even on servers that run in UTC (like GitHub Actions)
    today=datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")

    os.makedirs("reports",exist_ok=True)
    file_path=Path("reports")/f"ai_news_{today}.txt"

    if skip_if_exists and file_path.exists():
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
            "content":f"""Today's date is {today}. Your training data is outdated.
The news data you are given is current and accurate: report from it,
not from your own memory, and do not invent information.

You are an AI news analyst. Generate a daily AI news report organized into:
1. Top 5 important AI news stories
2. Important developments in AI
3. New AI tools and technologies
4. Overall AI industry trends

Keep the report informative and easy to understand."""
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
                "recipients": RECIPIENTS,
                "subject": f"AI Report - {today}",
                "body": report
            }
        )

    print("Email result:", result_to_text(email_result))

   



async def start_health_server():
    """Tiny HTTP server that answers OK, so hosts like Render see an open port."""
    port = int(os.getenv("PORT", "10000"))   # Render sets PORT for you

    async def handle(reader, writer):
        try:
            await reader.read(1024)
            writer.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK")
            await writer.drain()
        finally:
            writer.close()

    server = await asyncio.start_server(handle, "0.0.0.0", port)
    print(f"Health server listening on port {port}", flush=True)
    return server



async def main():
    # python mcp_client_test.py --once       -> send today's report now, then exit (GitHub Actions)
    # python mcp_client_test.py --scheduler  -> only the daily report, no chat (always-on servers)
    # python mcp_client_test.py              -> chat + daily report (for local use)
    run_once = "--once" in sys.argv
    scheduler_only = "--scheduler" in sys.argv

    async with  make_mcp_client()  as mcp_client:

        if run_once:
            # Always generate: each GitHub Actions run starts from a fresh checkout,
            # and an old report committed to the repo must not block today's email.
            await generate_daily_ai_report(mcp_client, skip_if_exists=False)
            return

        schedular =AsyncIOScheduler(
            timezone="Asia/Kolkata"
        )

        schedular.add_job(
            generate_daily_ai_report,
            trigger="cron",
            minute=30,
            args=[mcp_client],
            id="daily_ai_report",
            max_instances=1,
            coalesce=True,
            misfire_grace_time=3600   # still run if it fires up to 1 hour late
        )


        schedular.start()
        print("Scheduler started!", flush=True)
        print("Daily AI report scheduled for 9:30 AM IST.", flush=True)

        if scheduler_only:
            health_server = await start_health_server()   # keep a reference so it stays open
            print("Scheduler-only mode: no chat, waiting for the next run...", flush=True)
            await asyncio.Event().wait()   # waits forever, keeps the scheduler alive
        else:
            await chat_loop(mcp_client)



async def chat_loop(mcp_client):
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
