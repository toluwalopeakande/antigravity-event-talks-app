# BigQuery Release Notes Tracker

An elegant, real-time web application to track Google Cloud BigQuery release updates and share them on social media. Built with a Flask back-end proxy and a highly responsive, modern glassmorphic front-end UI.

## 🚀 Features

*   **Live Scraping Proxy**: Bypasses rate-limiting and browser-agent restrictions to fetch up-to-date XML feeds directly from the Google Cloud Platform.
*   **Modern Glassmorphism UI**: Beautiful dark-themed aesthetic with blur filters, custom typography (Outfit and Plus Jakarta Sans), and smooth hover effects.
*   **Asynchronous Updates**: Implements on-demand refreshing via AJAX (`fetch`) to fetch and render content dynamically without reloading the page.
*   **Integrated Social Sharing**: Automatic HTML parsing and content sanitization that formats release notes into character-friendly snippets for instant X (Twitter) or LinkedIn sharing.

---

## 🛠️ Tech Stack

*   **Backend**: Python, Flask, requests, feedparser
*   **Frontend**: HTML5, Vanilla CSS3 (Custom Grid and Flexbox), Vanilla ES6 JavaScript
*   **Icons & Fonts**: Font Awesome, Google Fonts

---

## 💻 Setup and Installation

### Prerequisites
Make sure you have Python 3.8+ installed on your machine.

### 1. Clone or Download
Download or clone the files into your local directory.

### 2. Install Dependencies
Install the required packages using `pip` from [requirements.txt](file:///C:/Users/PC/agy-cli-projects/requirements.txt):
```bash
pip install -r requirements.txt
```

The app depends on:
*   `Flask` - Core Web Server
*   `requests` - Fetching XML data
*   `feedparser` - Parsing XML/RSS streams

### 3. Run the Application
Start the Flask development server:
```bash
python app.py
```

Open your browser and navigate to:
```
http://localhost:5000
```

---

## 📂 Project Structure

*   [app.py](file:///C:/Users/PC/agy-cli-projects/app.py): The single-file source containing both Flask API routes and the embedded HTML/CSS/JS client-side template.
*   [requirements.txt](file:///C:/Users/PC/agy-cli-projects/requirements.txt): Lists Python library dependencies.
*   [.gitignore](file:///C:/Users/PC/agy-cli-projects/.gitignore): Defines files and directories to ignore in version control.
*   [README.md](file:///C:/Users/PC/agy-cli-projects/README.md): Project overview and configuration guides.

---

## 🔄 How It Works

1.  **Request**: The client requests the page. Flask serves the embedded HTML template.
2.  **API Call**: The client's JavaScript automatically calls `/api/notes`.
3.  **Proxy Fetch**: The server makes a request to the GCP BigQuery feed with a user-agent header to avoid bot-blocking.
4.  **Parsing & Delivery**: `feedparser` parses the XML feed, extracts the title, content, link, and date, and returns it as a JSON object.
5.  **Rendering**: The browser dynamically generates glassmorphic cards for each note.
