from dotenv import load_dotenv
from tavily import TavilyClient
import os
load_dotenv()



client=TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)




def search_ai_news():
    response=client.search(
    query="Latest AI news and development",
    topic="news",
    days=1,
    max_results=10,
    search_depth="advanced"
    )
    for result in response["results"]:
      print("Title",result["title"])
      print("URL:",result["url"])
      print("Content",result["content"])
      print("--------------------------------------")




search_ai_news()



