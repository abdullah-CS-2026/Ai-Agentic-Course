
from langchain_text_splitters import (
    CharacterTextSplitter,
    RecursiveCharacterTextSplitter,
    TokenTextSplitter,
    MarkdownHeaderTextSplitter
)

from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings


# ==========================================
# SAMPLE TEXT
# ==========================================

text = """
The detective entered the abandoned house just before midnight. 
The rooms were silent, and the windows were broken.

The man who did the crime was John.
Nobody in the village trusted him, but he had disappeared three days ago.

The next morning, the detective returned to the house.
Behind a loose brick, he discovered a photograph.

The photograph showed John standing beside the victim.
This discovery changed the entire direction of the investigation.
"""


# ==========================================
# 1. FIXED-SIZE CHUNKING
# ==========================================

fixed = CharacterTextSplitter(
    separator="",
    chunk_size=100,
    chunk_overlap=0
)

print("\n========== FIXED SIZE ==========")

for i, chunk in enumerate(fixed.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)


# ==========================================
# 2. SENTENCE CHUNKING
# ==========================================

sentence = CharacterTextSplitter(
    separator=". ",
    chunk_size=10,
    chunk_overlap=0,
    keep_separator=True
)

print("\n========== SENTENCE CHUNKING ==========")

for i, chunk in enumerate(sentence.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)


# ==========================================
# 3. PARAGRAPH CHUNKING
# ==========================================

paragraph = CharacterTextSplitter(
    separator="\n\n",
    chunk_size=200,
    chunk_overlap=0
)

print("\n========== PARAGRAPH CHUNKING ==========")

for i, chunk in enumerate(paragraph.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)


# ==========================================
# 4. RECURSIVE CHARACTER CHUNKING
# ==========================================

recursive = RecursiveCharacterTextSplitter(
    chunk_size=150,
    chunk_overlap=30,
    separators=["\n\n", "\n", ". ", " ", ""]
)

print("\n========== RECURSIVE CHUNKING ==========")

for i, chunk in enumerate(recursive.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)


# ==========================================
# 5. TOKEN-BASED CHUNKING
# ==========================================

token = TokenTextSplitter(
    chunk_size=30,
    chunk_overlap=5
)

print("\n========== TOKEN CHUNKING ==========")

for i, chunk in enumerate(token.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)


# ==========================================
# 6. MARKDOWN HEADER CHUNKING
# ==========================================

markdown_text = """
# Artificial Intelligence

AI enables machines to perform intelligent tasks.

## Machine Learning

Machine Learning learns patterns from data.

## Deep Learning

Deep Learning uses neural networks.

# Web Development

Web development involves frontend and backend technologies.
"""

headers = [
    ("#", "Main Topic"),
    ("##", "Sub Topic")
]

markdown = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers
)

print("\n========== MARKDOWN CHUNKING ==========")

for i, chunk in enumerate(
    markdown.split_text(markdown_text), 1
):
    print(f"\nChunk {i}:")
    print("Content:", chunk.page_content)
    print("Metadata:", chunk.metadata)


# ==========================================
# 7. SEMANTIC CHUNKING
# ==========================================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

semantic = SemanticChunker(
    embeddings,
    breakpoint_threshold_type="percentile",
    breakpoint_threshold_amount=80
)

print("\n========== SEMANTIC CHUNKING ==========")

for i, chunk in enumerate(semantic.split_text(text), 1):
    print(f"\nChunk {i}:")
    print(chunk)
