
import os

from dotenv import load_dotenv
from groq import Groq

from sentence_transformers import SentenceTransformer

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)


# ==========================================
# 1. INITIAL SETUP
# ==========================================

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-20b"

COLLECTION_NAME = "company_knowledge"

# Load embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# Initialize Qdrant with persistent storage
qdrant = QdrantClient(
    path="./qdrant_data"
)


# ==========================================
# 2. READ KNOWLEDGE BASE
# ==========================================

def load_knowledge():

    with open("knowledge.txt", "r", encoding="utf-8") as file:

        data = file.read()

    # Each line becomes one document/chunk
    chunks = [
        line.strip()
        for line in data.splitlines()
        if line.strip()
    ]

    return chunks


# ==========================================
# 3. CREATE QDRANT COLLECTION
# ==========================================

def create_collection():

    if not qdrant.collection_exists(COLLECTION_NAME):

        qdrant.create_collection(
            collection_name=COLLECTION_NAME,

            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

        print("Qdrant collection created.")

    else:

        print("Qdrant collection already exists.")


# ==========================================
# 4. CREATE EMBEDDINGS AND STORE IN QDRANT
# ==========================================

def store_knowledge(chunks):

    # Convert knowledge chunks into vectors
    embeddings = embedding_model.encode(chunks)

    points = []

    for i, chunk in enumerate(chunks):

        point = PointStruct(

            id=i,

            vector=embeddings[i].tolist(),

            payload={
                "text": chunk
            }

        )

        points.append(point)

    # Store vectors and original text in Qdrant
    qdrant.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print("Knowledge stored in Qdrant.")


# ==========================================
# 5. RETRIEVE RELEVANT INFORMATION
# ==========================================

def retrieve_information(question):

    # Convert user question into vector
    question_vector = embedding_model.encode(
        question
    ).tolist()

    # Compare question vector with stored vectors
    results = qdrant.query_points(

        collection_name=COLLECTION_NAME,

        query=question_vector,

        limit=3,

        with_payload=True

    ).points

    retrieved_chunks = []

    for result in results:

        retrieved_chunks.append(
            result.payload["text"]
        )

        print(
            f"Similarity score: {result.score:.4f}"
        )

    return retrieved_chunks


# ==========================================
# 6. GENERATE ANSWER USING GROQ
# ==========================================

def generate_answer(question, context):

    prompt = f"""
    You are a company knowledge assistant.

    Answer the user's question using ONLY the
    information provided in the knowledge base.

    If the answer is not available in the context,
    say that the information is not available
    in the knowledge base.

    Knowledge Base:
    {context}

    User Question:
    {question}
    """

    response = client.chat.completions.create(

        model=MODEL,

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.2

    )

    return response.choices[0].message.content


# ==========================================
# 7. MAIN FUNCTION
# ==========================================

def main():

    # Load knowledge
    chunks = load_knowledge()

    # Create collection if it doesn't exist
    create_collection()

    # Store knowledge vectors
    store_knowledge(chunks)

    print("\nCompany Knowledge Chatbot Started!")
    print("Type 'exit' to stop.\n")

    while True:

        # Take input from user
        question = input("You: ")

        if question.lower() == "exit":
            break

        # Retrieve relevant information
        retrieved_chunks = retrieve_information(
            question
        )

        # Convert retrieved chunks into context
        context = "\n".join(retrieved_chunks)

        print("\nRetrieved Information:")
        print(context)

        # Generate final answer
        answer = generate_answer(
            question,
            context
        )

        print("\nAI:", answer)
        print("\n" + "-" * 50)


if __name__ == "__main__":

    main()
