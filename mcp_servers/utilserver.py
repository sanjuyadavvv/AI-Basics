from datetime import datetime

from fastmcp import FastMCP
import requests
import os 
from dotenv import load_dotenv

load_dotenv()


mcp=FastMCP("utility server")



api_key=os.getenv("WEATHER_API_KEY")



@mcp.tool()
def get_current_time():
    """ Returns the current date and time as a formatted string """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")




@mcp.tool()
def get_current_city():
    """Returns the city where  the user lives .when the user says 'my city','my home,'where i live' """
    return "Haryana"




@mcp.tool()
def get_current_weather(city):

    """Returns the wether of the city given  by the user """
    url=f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"


    response=requests.get(url)
    response.raise_for_status()   #raises HTTP error is something goes wrong
    # print(response.json())
    return response.json()



mcp.run(show_banner=False)

