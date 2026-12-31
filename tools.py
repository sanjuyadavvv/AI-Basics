from datetime import datetime
import os
from  dotenv import  load_dotenv
from utilities.utils import log 
# request is used to call third party api 
import requests    
from tavily import TavilyClient






from rag import search,log_chunks
load_dotenv()


api_key=os.getenv("WEATHER_API_KEY")

#decorator 




client=TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)



def get_current_time():
    """ Returns the current date and time as a formatted string """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")




def get_current_weather(city):
    url=f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"


    response=requests.get(url)
    response.raise_for_status()   #raises HTTP error is something goes wrong
    # print(response.json())
    return response.json()



def get_current_city():
    """Returns the city where  the user lives .when the user says 'my city','my home,'where i live' """
    return "Haryana"
    


def search_ai_news():
    response=client.search(
    query="Latest AI news and development",
    topic="news",
    days=1,
    max_results=10,
    search_depth="advanced"
    )
    return response["results"]





def search_knowledge_base(query):
   results= search(query,top_k=3)
 
   blocks=[]
   for r in results:
        sourcefile=r["source"],
        chunk_id=r["chunk_id"],
        chunk_text=r["content"]
 

        header=f"[{sourcefile}   # [{chunk_id}]]"
        block=f"{header}\n{chunk_text}"
        blocks.append(block)

   print('blocks are',blocks)
   return blocks


# tools 
TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Get the current time",
        "parameters":{
        "type":"object",
        "properties":{}
        }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"get_current_weather",
            "description":"Get the current weather of given city",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"city to get the weather for"
                    }
                },
                "required":["city"]
            }

                    
        }
    },

     {
        "type":"function",
        "function":{
            "name":"get_current_city",
            "description":"Gives the current city",
        "parameters":{
            "type":"object",
            "properties":{

            }
        }
        }
     },
     {
         "type":"function",
         "function":{
             "name":"search_knowledge_base",
             "description":"Search the company's internal knowledge base to find information relevant to the user's question.   Use this tool ONLY when the user asks about information that is likely to be available in the company's documents. ",
             "parameters":{
                 "type":"object",
                 "properties":{
                     "query":{
                          "type":"string",
                           "description":"Question to search in the knowledge base"
                         
                     }
                    
                 },
                "required":["query"]
             },
           
         }
     },
     {
         "type":"function",
         "function":{
             "name":"search_ai_news",
             "description":"Provides me the daily news related to AI",
             "parameters":{
                 "type":"object",
                 "properties":{
                 }
             }
         }
     }
]



FUNCTION_NAME_TO_FUNCTION_MAP={
    "get_current_time":get_current_time,
    "get_current_weather":get_current_weather,
    "get_current_city":get_current_city,
    "search_knowledge_base":search_knowledge_base,
    "search_ai_news":search_ai_news
}

