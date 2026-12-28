# 🌿 WasteWise AI
**Think Smarter. Waste Less. Sustain More.**

WasteWise AI is an Autonomous Food Waste Prevention & Inventory Intelligence System built with **Python**, **Streamlit**, **LangGraph**, **Scikit-Learn**, **ChromaDB**, **Google Gemini**, **ReportLab**, and **Supabase PostgreSQL**.

## ✨ Key Features
- **Overview Dashboard**: Dynamic KPIs, category value, risk distribution, and expiry analytics.
- **Inventory Management**: Full CRUD, search/filter, CSV upload/validation, and CSV export.
- **ML Demand Forecasting**: Chronological train/test split (`GradientBoostingRegressor`) with MAE & RMSE evaluation and baseline fallback.
- **LangGraph Multi-Agent System**: 5 specialized agents (`Inventory`, `Demand`, `Waste Risk`, `Optimization`, `Decision`) with shared state and human-in-the-loop approval.
- **RAG Knowledge Base & AI Assistant**: PDF ingestion, `all-MiniLM-L6-v2` embeddings, ChromaDB semantic search, and Gemini-powered Q&A grounded in live inventory.
- **Smart Recommendations & Donations**: Deterministic markdown/donation suggestions with human verification.
- **Analytics & PDF Reports**: Downloadable CSV and ReportLab PDF reports.

## 🚀 Local Setup
```bash
git clone <your-repo-url>
cd WasteWise-AI
pip install -r requirements.txt
cp .env.example .env
# Add GEMINI_API_KEY and SUPABASE_DB_URL to .env
streamlit run app.py
```

## ☁️ Deploying on Render
1. Push this repository to GitHub.
2. Create a new **Web Service** on [Render](https://render.com) connected to your GitHub repo (or use `render.yaml` Blueprint).
3. Set environment variables in Render Dashboard:
   - `GEMINI_API_KEY`
   - `SUPABASE_DB_URL`
4. Render will run:
   ```bash
   streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true
   ```
