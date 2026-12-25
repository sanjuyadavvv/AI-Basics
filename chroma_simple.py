import chromadb
import os
from openai import OpenAI
from dotenv import load_dotenv




load_dotenv()



client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


EMBEDD_MODEL=os.getenv("EMBEDDING_MODEL")



def get_embedding(text):
    response=client.embeddings.create(
        model=EMBEDD_MODEL,
        input=text
    )
    return response.data[0].embedding




chunks={
    "c0":"leave_policy=Leave Policy\n\nEvery employee gets 12 days of casual\nleave per year.\n\nEmployees must apply for casual leave\nat least one day in advance.",
    "c1":"hiring_process=Hiring Process\n\nThe company conducts three interview rounds.\n\n1. Technical Interview\n2. Managerial Interview\n3. HR Interview'"}



ids=list(chunks.keys())
document=list(chunks.values())


embeddings=[]
for s in document:
    embedding=get_embedding(s)
    embeddings.append(embedding)




# chroma=chromadb.Client()


chroma=chromadb.PersistentClient(path='./chromadbstorage')

zorvex_collection=chroma.get_or_create_collection(
    name="zorvex_technology",
    configuration={
        "hnsw":{
            "space":"cosine"
            }
            })



# it will updte if exist otherwise will create 
zorvex_collection.upsert(
    ids=ids,
    documents=document,
    embeddings=embeddings
)



query="what is the hiring process of the company"
query_embedding=get_embedding(query)

results=zorvex_collection.query(
    query_embeddings=query_embedding,
    n_results=1
)

print(results["documents"][0])
