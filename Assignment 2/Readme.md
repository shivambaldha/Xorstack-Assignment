
# Assignment 2: Mini RAG Bot – PDF Q&A

## 📌 Overview

This assignment implements a **Retrieval-Augmented Generation (RAG)** based Q&A chatbot that answers user queries using the content of a **single PDF document**. The system combines document chunking, embeddings, vector storage, and LLM-based answer generation to provide accurate and context-aware responses.

---

## 🎯 Objective

* Build a simple Q&A chatbot over a PDF using **RAG**
* Convert PDF content into searchable embeddings
* Retrieve relevant chunks for a given query
* Generate reliable answers grounded in retrieved context

---

## 🧪 Evaluation Criteria Alignment

This project is designed to satisfy the following evaluation metrics:

* **Chunking Strategy**
  Logical and consistent splitting of PDF text to balance context size and retrieval accuracy.

* **Embedding Approach**
  High-quality text embeddings are generated and stored in a vector database for semantic search.

* **Retrieval Quality**
  Relevant chunks are fetched using similarity search to ensure answers are contextually grounded.

* **Answer Reliability**
  Answers are generated strictly from retrieved content to minimize hallucinations.

---

## 📂 Project Structure

```text
└── Assignment 2
    ├── chroma
    │   ├── 93ed61c6-c189-43c0-870e-70a77cebcf4e
    │   │   ├── data_level0.bin
    │   │   ├── header.bin
    │   │   ├── length.bin
    │   │   └── link_lists.bin
    │   └── chroma.sqlite3       # Chroma vector database
    ├── Data
    │   ├── Brochure_Star_Health_Assure_Insurance_Policy_V_7_7081a856e1.pdf
    │   └── new-complete-health-insurance-brochure.pdf
    ├── .env                     # Environment variables (API keys)
    ├── get_embedding_function.py # Embedding model definition
    ├── populate_database.py     # PDF ingestion & vector DB population
    ├── test_rag.ipynb           # Q&A testing and experimentation
    └── requirements.txt         # Python dependencies
```

---

## 🧠 RAG Architecture

### 1. Document Ingestion

* PDF files are loaded from the `Data/` directory
* Text is extracted and cleaned

### 2. Chunking Strategy

* Documents are split into manageable text chunks
* Overlap is used to preserve semantic continuity
* Chunk size is optimized for embedding and retrieval efficiency

### 3. Embeddings

* Each chunk is converted into a vector embedding
* Embeddings are generated using a consistent embedding function
* Stored persistently using **ChromaDB**

### 4. Retrieval

* User queries are embedded
* Similarity search retrieves the most relevant chunks from the vector store

### 5. Answer Generation

* Retrieved chunks are passed to the LLM as context
* The model generates answers strictly based on retrieved content

---

## 🛠️ File Responsibilities

### `get_embedding_function.py`

* Defines and returns the embedding model
* Ensures consistent embeddings for both documents and queries

### `populate_database.py`

* Reads PDF files
* Chunks text and generates embeddings
* Stores vectors in ChromaDB

### `test_rag.ipynb`

* Used to test:

  * Retrieval quality
  * Query responses
  * Answer grounding and reliability

---

## ⚙️ Setup Instructions

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables**
   Create a `.env` file:

   ```env
   APIKEY=your_api_key_here
   ```

3. **Populate the vector database**

   ```bash
   python populate_database.py
   ```

4. **Test the RAG system**

   * Open `test_rag.ipynb`
   * Run queries against the PDF content