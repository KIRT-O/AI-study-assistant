# 🤖 AI Study Assistant

An interactive, AI-powered web application designed to convert static study materials into dynamic learning tools using Flask and Google's Gemini API.

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask-black.svg)](https://flask.palletsprojects.com/)
[![Gemini API](https://img.shields.io/badge/AI-Google%20Gemini-orange.svg)](https://ai.google.dev/)

🎬 **[Watch Video Demo on YouTube](https://youtu.be/OYU2Aozz2-M)**

---

## 🌟 Key Features

* **📄 Smart PDF Summarizer:** Automatically extracts text from uploaded PDFs and generates structured summaries categorized by main headings and key concepts.
* **🎯 AI Quiz Generator:** Converts study material into interactive Multiple Choice Quizzes (MCQ) with instant answer feedback and score tracking.
* **📇 Dynamic Flashcards:** Automatically generates interactive flip-cards to support active recall and memory testing.
* **🔄 AI Learning Loop:** An adaptive reinforcement tool where the AI continuously re-tests the same concepts using varied sentence structures and alternative answer options until full mastery is achieved.

---

## 🛠️ Tech Stack & Architecture

* **Backend:** Python, Flask, Jinja2
* **Database:** SQLite3
* **AI Integration:** Google Gemini API (`google-genai`)
* **PDF Processing:** PyMuPDF (`fitz`)
* **Frontend:** HTML, Modern CSS (Cyberpunk Theme), JavaScript )

---

## 📁 File Structure

```text
├── app.py              # Main Flask application, routes, and session management
├── gemini.py           # Gemini API interface with rate-limit handling
├── prompts.py          # Optimized prompt engineering templates returning JSON
├── helpers.py          # PDF text extraction utilities (PyMuPDF)
├── database.db         # You have to create this file which is SQLite database for user authentication
├── static/             # Custom Cyberpunk CSS stylesheets and main.js
├── templates/          # Jinja2 HTML templates
└── uploads/            # Create this file which is temporary directory for file processing
```

---

# 💡 Key Design Choices
* **Strict JSON Formatting:** Prompts are made to enforce valid JSON responses from the Gemini API, enabling robust parsing into Python dictionaries without string processing errors.

* **Session State Management:** Quiz progress, active loop iterations, and temporary scores are saved within Flask's encrypted session, minimizing database read/write overhead.

* **Rate-Limit Resilience:** Exponential backoff algorithms are integrated into gemini.py to handle potential HTTP 429 rate-limit responses during heavy API usage.

* **Cyberpunk Aesthetic:** Features a futuristic dark-mode UI designed to create an engaging, modern learning environment.

---

# 🚀 How to Run ?
1. In terminal, clone the repository:
```bash
git clone https://github.com/KIRT-O/AI-study-assistant.git
```

```bash
cd AI-study-assistant   
```


2. Install dependencies inside the project's folder:
```bash
pip install -r requirements.txt
```

3. Create a .env file in the in the project's folder and add your Gemini API Key:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

4. Create `database.db` file and `uploads` folder in the project's folder and leave it

5. Run with:
```bash
flask run
```

---

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## **This was my CS50x final project**
