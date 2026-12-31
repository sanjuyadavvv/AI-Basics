from datetime import datetime

from fastmcp import FastMCP
import requests
import os 
from dotenv import load_dotenv
from tavily import TavilyClient

import smtplib

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
load_dotenv()


mcp=FastMCP("utility server")



REPORTS_FOLDER="reports"

api_key=os.getenv("WEATHER_API_KEY")


EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

client=TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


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



@mcp.tool()
def search_ai_news():
    response=client.search(
    query="Latest AI news and development",
    topic="news",
    days=1,
    max_results=10,
    search_depth="advanced"
    )
    return response["results"]









# def list_chat():
#     if not os.path.exists(CHAT_FOLDER):
#        return []
#     chats=[]
#     for chat_file_name in os.listdir(CHAT_FOLDER):
#         if not chat_file_name.endswith(".json"):
#             continue
#         path= os.path.join(CHAT_FOLDER,chat_file_name)
#         data=load_chat(path)

#         if data is None:
#             print(f"skipped unreadbale chat file :{chat_file_name}")
#             continue

#         chats.append({
#                 "path":path,
#                 "title":data.get("title","untitled"),
#                 "updated":data.get("updated",""),
#                 "count":len(data["messages"]),
#             }
#         )    

#     chats.sort(key=lambda chat: chat["updated"], reverse=True)
#     return chats




# @mcp.tool()
# def get_hostorical_reports():
#     if not os.path.exists(REPORTS_FOLDER):
#         return []

#     list=[]
#     for news in os.listdir(REPORTS_FOLDER):
#         if not news.endswith(".json"):
#             continue
#         path=os.path.join(REPORTS_FOLDER,news)
#         data=load_data(path)

#         if data is None:
#             print("skipped unreadbale chat file ")
#             continue

#         news.append({
#             "path":path ,
#             "title":data.get("title","untitled"),
#             "updated":data.get("updated"),
#             "count":len(data["messages "])  
#         })





# @mcp.tool()
# def send_email():
#     todays_news=search_ai_news()




def format_news(news):
    """Convert Tavily news results into readable text."""

    articles = []

    for index, item in enumerate(news, start=1):
        articles.append(
            f"""
Article {index}
Title: {item.get('title', 'No title')}
URL: {item.get('url', 'No URL')}
Content: {item.get('content', 'No content')}
"""
        )

    return "\n".join(articles)


def _send_email(recipients, subject, body):

    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        raise ValueError("Email credentials are missing")

    message = MIMEMultipart()
    message["From"] = EMAIL_ADDRESS
    message["To"] = ", ".join(recipients)
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

        server.sendmail(
            EMAIL_ADDRESS,
            recipients,
            message.as_string()
        )

    return True


@mcp.tool()
def send_email(recipients: list[str], subject: str, body: str):
    """Sends an email."""

    _send_email(recipients, subject, body)

    return "Email sent successfully"


@mcp.tool()
def get_ai_news():
    """Fetches the latest AI news."""

    news = search_ai_news()

    if not news:
        return {"message": "No AI news found", "articles": []}

    return {
        "message": "AI news fetched successfully",
        "articles": news
    }





mcp.run(show_banner=False)






