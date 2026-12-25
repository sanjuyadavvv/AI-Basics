import asyncio
from fastmcp import Client
from pathlib import Path
import json

SERVER_FILE="mcp_servers/utilserver.py"
SAMPLE_INPUTS={"get_current_weather":{"city":"Gurgaon"}}


def result_to_text(result):
    parts = []

    if result.content:
        for item in result.content:
            if item.type == "text":
                try:

                    # json .loads converts the function into dictionary 
                    data = json.loads(item.text)

                    temp = data.get("current", {}).get("temp_c")

                    if temp is not None:
                        parts.append(f"Temperature: {temp}°C")
                    else:
                        parts.append(item.text)

                except json.JSONDecodeError:
                    parts.append(item.text)

    return "\n".join(parts).strip()

        


async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools=await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s) \n")
        for tool in tools:
            print("Tool : ",tool.name)
            print("Desciption :",tool.description)
            print("Inputs :",tool.input_schema)

            result=await client.call_tool(tool.name,SAMPLE_INPUTS.get(tool.name,{}))
            print(f"Result : ,{result_to_text(result)}")
            # print(f"Result is : {result}")
            print()



asyncio.run(main())
