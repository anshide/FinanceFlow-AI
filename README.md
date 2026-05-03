# 🚀 FinanceFlow-AI

An intelligent, end-to-end Personal Finance Manager and Bill Scanner. 

FinanceFlow-AI streamlines expense tracking by processing raw receipt images through a custom Computer Vision pipeline, extracting structured financial data using the state-of-the-art **Gemini 2.5 Flash** model, and storing records in a relational database for real-time analytics and visualization.

---

## ✨ Features

*   **Intelligent OCR Extraction**: Replaced traditional, brittle Regex/Tesseract pipelines with Google's latest **Gemini 2.5 Flash** LLM for highly accurate, context-aware data extraction.
*   **Computer Vision Preprocessing**: Utilizes **OpenCV** to dynamically resize high-resolution images and apply Unsharp Masking, optimizing the image for AI processing while reducing API token usage and latency.
*   **Automated Database Management**: Self-healing **SQLite** database that automatically creates schemas and handles state management.
*   **Interactive Analytics Dashboard**: Built with **Streamlit** and **Pandas**. Features automated data cleaning (standardizing messy date formats into `datetime` objects) and generates dynamic visual charts for:
    *   Category-wise spending
    *   Month-by-month trends
    *   Yearly overview & Top Vendors

---

## 🛠️ Tech Stack

*   **Frontend / Dashboard**: Streamlit
*   **AI / Extraction**: Google GenAI SDK (`gemini-2.5-flash`)
*   **Image Processing**: OpenCV (`opencv-python`), NumPy, Pillow
*   **Data Analysis**: Pandas
*   **Database**: SQLite
*   **Security**: `python-dotenv` (for API key management)

---

## ⚙️ How to Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/anshide/FinanceFlow-AI.git
cd FinanceFlow-AI
```

### 2. Install Dependencies
Make sure you have Python installed, then run:
```bash
pip install -r requirements.txt
```

### 3. Set Up Your API Key
You will need a free Google Gemini API key to run the extraction model.
1. Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Create a file named `.env` in the root folder.
3. Add your key to the file like this:
```env
GEMINI_API_KEY=your_api_key_here
```

### 4. Run the Application
Start the Streamlit server:
```bash
streamlit run app.py
```
The app will automatically create a local `bills.db` file to store your expenses safely on your own machine.

---

## 📂 Project Structure
```text
FinanceFlow-AI/
├── app.py                  # Main Streamlit UI and Analytics logic
├── database.py             # SQLite database connection and queries
├── requirements.txt        # Python dependencies
├── .env                    # Hidden API keys (Not tracked by Git)
└── utils/
    ├── __init__.py
    ├── llm_parser.py       # Gemini AI prompting and JSON extraction
    └── preprocessing.py    # OpenCV image optimization
```
