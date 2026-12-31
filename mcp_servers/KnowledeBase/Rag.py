import os
import json
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
import logging
from numpy import dot 

from numpy.linalg import norm
logger=logging.getLogger(__name__)

# from semantic_search_test import get_embedding,cosine_similarity







def get_embedding(text):
    response=client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(vec1,vec2):
    return dot(vec1,vec2)/(norm(vec1)*norm(vec2))





load_dotenv()
client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


EMBED_MODEL=os.getenv("EMBED_MODEL")
KB_FOLDER=os.getenv('KNOWLEDGE_BASE_PATH')
VECTOR_STORE_FILE= os.getenv("VECTOR_STORE_FILE")






def load_document():
    document=[]
    folder_path=os.path.dirname(__file__)    #path of python file executing  C:\Projects\simpleAiAssistant
    Knowledge_path=os.path.join(folder_path,KB_FOLDER)   #in the resule add KB_FOLDER    ex-C:\Projects\simpleAiAssistant\KB_FOLDER
    file=os.listdir(Knowledge_path)    #get all the files 
    for filenames in file:  

      file_path=os.path.join(Knowledge_path,filenames)    # combines with the file name ex-C:\Projects\simpleAiAssistant\KB_FOLDER\leave.txt
      with open(file_path,'r',encoding="UTF-8") as f:
        
            content=f.read()
            document.append({
           "source":filenames,
           "content":content
            })
    return document



def add_embedding(chunks):
        for chunk in chunks:
           vector=get_embedding(chunk["content"])
           chunk["vector"]=vector

        return chunks




#chunks=[]
# 3 chunks here 

# 1 section = 1 chunk 
def chunk_document(document):
    chunks=[]
    chunk_id=0
    for part in document["content"].split("\n\n"):
        part=part.strip()

        if part:
            chunks.append(
                {
                    "source":document["source"],
                    "chunk_id":chunk_id,
                    "content":part

                }
            )
            chunk_id+=1

    return chunks

      
def create_chunks():
    documents=load_document()
    chunks=[]

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks



# chunks =[[3 chunks],[2 chunks]]

 



def load_vector_store():
    with open(VECTOR_STORE_FILE,"r",encoding='utf-8') as f:
        return json.load(f)



# search is performing similarity search between query and chunk 
def search(user_query,top_k):
    query_vector=get_embedding(user_query)
    # chunks=load_document()
    chunks=load_vector_store()
    result=[]
    for chunk in chunks:        
        score=cosine_similarity(query_vector,chunk["vector"])
        logger.info('score is',score )
        result.append({
            "score":float(score),
            "source":chunk["source"],
            "chunk_id":chunk["chunk_id"],
            "content":chunk["content"],
            "size":len(chunk["content"])
        })
    # Sort by score in descending order and return top_k results
    result.sort(key=lambda x: x["score"], reverse=True)
    return result[:top_k]





#save 
def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE,"w",encoding='utf-8') as f:
        json.dump(chunks,f,indent=4)







chunks=[]
if os.path.exists(VECTOR_STORE_FILE):
    chunks=load_vector_store()
    logger.info(f"loaded {len(chunks)} chunks from the vector store file ")

else:
    chunks_data=create_chunks() 
    chunks=add_embedding(chunks_data)
    save_vector_store(chunks)



def log_chunks():
    for chunk in chunks:
        logger.info(chunk)



# search_answer=search(user_query,chunks,top_k=3)


# log_chunks(search_answer)



