🔎 Automated Research Agent

An Agentic AI demo project built with Streamlit + Wikipedia API.
This agent demonstrates an agentic workflow (Plan → Act → Reflect → Improve → Present) while researching any query.

🚀 Features

✅ Wikipedia API Integration → fetches real information
✅ Agentic Workflow Steps → PLAN → ACT → REFLECT → IMPROVE → PRESENT
✅ Confidence Scoring → color-coded 🟢/🟡/🔴
✅ Final Research Summary → compiled after refinement
✅ Download Option → export summary as .txt
✅ Interactive UI built with Streamlit

🛠 Installation & Setup
1. Clone this repo
git clone https://github.com/yourusername/automated-research-agent.git
cd automated-research-agent

2. Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows

3. Install dependencies
pip install -r requirements.txt


requirements.txt

streamlit
requests

4. Run the app
streamlit run app.py

💻 Usage

Enter a query in the text box (e.g., What is Global climatic change?).

Click 🚀 Start Research.

Watch as the agent goes through steps: PLAN → ACT → REFLECT → IMPROVE → PRESENT.

View the Final Summary and download it as a text file.

Inspect Workflow Steps with confidence scores and timestamps.
