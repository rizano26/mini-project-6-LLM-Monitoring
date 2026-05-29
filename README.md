# LLM Monitoring Dashboard & RAG System

A complete, production-ready Retrieval-Augmented Generation (RAG) application built for Mitsubishi after-sales customer service. This project features robust safety guardrails, structured logging, offline evaluation metrics, A/B testing, and cost analysis.

Developed as a capstone implementation for the BSI AI Engineer Bootcamp.

**Author:** Muhammad Rizano Lukman

---

## 🌟 Key Features

1. **Extractive RAG Pipeline:** Retrieves context from local documents (PDFs, CSVs, JSON) to ground LLM responses and minimize hallucinations.
2. **Safety Guardrails:** Intercepts and blocks toxic language, prompt injection attempts, and off-topic queries before they reach the LLM.
3. **Structured Logging:** Tracks detailed request metrics including latency, estimated token usage, refusal reasons, and exact retrieval sources in `.jsonl` format.
4. **Automated Offline Evaluation:** Computes text quality (BLEU, ROUGE-L, Lexical Similarity), retrieval hit rates, and groundedness against a golden dataset.
5. **A/B Testing Framework:** Compares different generation variants (e.g., modifying `top_k` retrieval parameters) to measure performance and cost trade-offs.
6. **Cost & Latency Dashboard:** Automatically generates visualizations (`dashboard.png`) and markdown reports detailing p95 latency and cost per query in IDR.

## 🛠️ Tech Stack
* **Backend:** FastAPI, Python 3.10+
* **Frontend:** Streamlit
* **LLM:** Gemini 3.1 Flash Lite (via OpenAI-compatible endpoint)
* **Data Science & Metrics:** Pandas, NumPy, Matplotlib
* **Document Processing:** PyPDF

---

## 🚀 Setup & Installation

**1. Clone the repository & create a virtual environment:**
```bash
git clone https://github.com/rizano26/mini-project-6-LLM-Monitoring.git
cd llm-monitoring-dashboard
python -m venv .venv

```

**2. Activate the virtual environment:**

* Windows: `.venv\Scripts\activate`
* Mac/Linux: `source .venv/bin/activate`

**3. Install dependencies:**

```bash
pip install -r requirements.txt

```

**4. Environment Variables:**
Copy `.env.example` to `.env` and fill in your API key:

```env
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-3.1-flash-lite
GENERATOR_MODE=openai_compatible
TOP_K=4

```

## 💻 Running the Application

**1. Start the FastAPI Backend:**

```bash
uvicorn src.main:app --reload --port 8010

```

**2. Start the Streamlit UI (in a new terminal):**

```bash
python -m streamlit run ui/streamlit_app.py

```

*Access the chatbot UI at `http://localhost:8501`.*

---

## 🧪 Evaluation & A/B Testing

To run the offline evaluation against the `gold_questions.csv` dataset:

**Run Variant A (top_k = 4):**

```bash
python -m src.eval_runner --variant A

```

**Run Variant B (top_k = 6):**

```bash
python -m src.eval_runner --variant B --top-k 6

```

**Generate the Monitoring Dashboard:**

```bash
python -m src.dashboard

```

This will process the evaluation logs and output a detailed comparison table (`ab_comparison.csv`), a markdown summary (`dashboard.md`), and visual charts (`dashboard.png`) into the `reports/` directory.