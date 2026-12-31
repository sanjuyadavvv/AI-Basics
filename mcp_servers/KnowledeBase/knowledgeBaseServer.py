# servers should be self contained 
from datetime import datetime

from fastmcp import FastMCP
import requests
import os 
from dotenv import load_dotenv
from Rag import search
import logging
logger=logging.getLogger(__name__)

load_dotenv()


mcp=FastMCP("Knowldge server")

@mcp.tool()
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

   logger.info('blocks are',blocks)
   return blocks




mcp.run(show_banner=False)

