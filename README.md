# 📖 AI Story Narrator

An AI-powered application that transforms PDF stories and novels into meaningful summaries and engaging audio narration. Users can upload documents, explore story content through conversational Q&A, and listen to AI-generated summaries.

## 🚀 Features

- **PDF Upload:** Upload novels and story documents in PDF format.
- **AI Story Summarization:** Generate concise and meaningful summaries of lengthy stories.
- **Interactive Q&A:** Ask questions about uploaded stories and receive context-aware answers.
- **RAG-Based Retrieval:** Retrieve relevant information from documents using semantic search.
- **Audio Narration:** Convert generated summaries into audio for an engaging listening experience.
- **Document Processing:** Extract, split, and process PDF content into manageable chunks.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web interface |
| LangChain | LLM application development |
| ChromaDB | Vector database |
| HuggingFace Embeddings | Text embeddings |
| Groq / OpenAI API | AI-powered text generation |
| PyPDF | PDF document processing |
| Text-to-Speech | Audio narration |

## 🏗️ Project Architecture

The application follows a Retrieval-Augmented Generation (RAG) workflow:

1. **Document Upload:** User uploads a PDF story or novel.
2. **Text Extraction:** Extract text from the uploaded PDF.
3. **Text Chunking:** Split the extracted text into smaller chunks.
4. **Embedding Generation:** Convert text chunks into vector embeddings.
5. **Vector Storage:** Store embeddings in ChromaDB.
6. **Retrieval:** Retrieve relevant document chunks based on user queries.
7. **AI Generation:** Generate summaries and context-aware answers using an LLM.
8. **Audio Narration:** Convert the generated summary into audio.

## 📂 Project Structure

```text
AI_Story_Narrator/
│
├── app.py
├── requirements.txt
├── README.md
│
├── story_summarizer/
│   ├── ingestion.py
│   ├── ...
│
├── .gitignore
└── ...
```

*Note: Update the structure above to match your actual project files.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI_Story_Narrator.git
```

### 2. Navigate to the Project Directory

```bash
cd AI_Story_Narrator
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Keys

Create a `.env` file in the project root and add the API keys required by your application.

```env
GROQ_API_KEY=your_groq_api_key
OPENAI_API_KEY=your_openai_api_key
```

Only configure the providers you actually use. Never upload your API keys to GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access the application.

## 🎯 Project Objective

The primary goal of AI Story Narrator is to make reading and understanding lengthy stories more accessible through Generative AI. By combining document processing, RAG-based retrieval, AI summarization, and audio narration, the application provides an interactive way to explore stories and novels.

## 🔮 Future Enhancements

- Support for additional document formats.
- Multiple language support for narration.
- Voice customization and narration options.
- Chapter-wise story summarization.
- Improved conversational memory.
- Downloadable audio summaries.

## 👨‍💻 Author

**Deepak Kushwaha**

MCA Graduate | Python | Generative AI | Machine Learning | RAG

---

⭐ If you find this project interesting, consider giving the repository a star!