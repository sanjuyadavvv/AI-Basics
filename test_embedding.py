from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)



response=client.embeddings.create(
    model="nomic-embed-text",
    input=["Hello, my dog is cute","python is a programming language"]
)




for i ,emb in enumerate(response.data):
    print(f"Embeeding for input {i}:{emb.embedding[:5]}")

# print(len(response.data[0].embedding))
# print(len(response.data[1].embedding))




# combination of embedding and making a final embedding is called polling
