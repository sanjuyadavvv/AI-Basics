from openai import OpenAI
import os
from dotenv import load_dotenv
from numpy import dot
from numpy.linalg import norm

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def get_embedding(text):
    response=client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(vec1,vec2):
    return dot(vec1,vec2)/(norm(vec1)*norm(vec2))




text1="python is a programming language"
text2="i love ziva"

text3="ziva is the cutest"





if __name__ == "__main__":


  embedding1=get_embedding(text1)
  embedding2=get_embedding(text2)
  embedding3=get_embedding(text3)



  similarity1=cosine_similarity(embedding1,embedding2)
  similarity2=cosine_similarity(embedding1,embedding3)
  similarity3=cosine_similarity(embedding2,embedding3)





  print(f"Similarity between text1 and text2: {similarity1:.2f}")
  print(f"Similarity between text1 and text3: {similarity2:.2f}")
  print(f"Similarity between text2 and text3: {similarity3:.2f}")