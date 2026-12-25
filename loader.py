import os     #helps us interact with file and folder paths 
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI


from semantic_search_test import get_embedding,cosine_similarity

knowledge_base_path=os.getenv("KNOWLEDGE_BASE_PATH")


# 
#folder_path = os.path.dirname(os.path.abspath(__file__))


folder_path=os.path.dirname(__file__)
print("folder path:",folder_path)
# print(folder_path)

knowledge_path = os.path.join(folder_path, knowledge_base_path)




client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)




document=[]





files=os.listdir(knowledge_path)

for filename in files:

    file_path=os.path.join(knowledge_path,filename)
    with open(file_path, 'r',encoding="utf-8") as f:
        content = f.read()
        document.append({
            "source":filename,
            "content":content
        })

    print(document)

#utf-8  computer encoding standard that can represent every character in the Unicode character set. It is widely used for encoding text files and web pages, allowing for the representation of a wide range of characters from different languages and scripts. UTF-8 is backward compatible with ASCII, meaning that any valid ASCII text is also valid UTF-8 text.



#with - context manager for handling file operations it closes after the block of code is executed, even if an error occurs. It ensures that resources are properly released and helps prevent resource leaks.



#make  embeddings of the documnts and add them to the docs


def   add_embedding(document):

    for docs in document:
        vector=get_embedding(docs["content"])
        docs["vector"]=vector








def search(query,document,top_k=3):
    query_vector=get_embedding(query)
    results=[]
    for doc in document:
        similarity=cosine_similarity(query_vector,doc["vector"])


        results.append({
            "score":float(similarity),
            "source":doc["source"],
            "content":doc["content"],
            "size":len(doc["content"]),
            "query":query_vector
        })


# sort in desecending order based on similarity

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

# testing method 


def test_search(user_query,document,top_k=3):
    print(f"user query is {user_query}")
    results=search(user_query,document,top_k)


    context=""


    for r in results:
        print(f"score :{r["score"]:.2f} - {r["source"]} - {r["size"]} characters")
        
        context += f"\nSource: {r['source']}\nContent: {r['content']}\n"
    
    response=client.chat.completions.create(
    model=os.getenv("MODEL"),
      messages=[
            {
                "role": "system",
                "content": "Answer the user's question using the provided context. If the answer is not available in the context, say you don't know."
            },
            {
                "role": "user",
                "content": f"""
                Context:
                {context}

                Question:
                {user_query}
                """
            }
        ]
    )


    print(f"LLM response :{response.choices[0].message.content}")
    



add_embedding(document)
print(f"embedding added for documents")



user_query="How many casual leaves can i get in a year ?"

test_search(user_query,document,top_k=3)

#call LLM 


