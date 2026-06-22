import feedparser
from flask import Flask, jsonify, render_template_string
import requests

app = Flask(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

# HTML/CSS/JS bundled in one file for quick deployment.
# We will use modern web design conventions: Dark Mode, sleek glassmorphism panels, subtle animations,
# and integrations for Twitter/LinkedIn sharing.
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BigQuery Release Notes Tracker</title>
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Plus+Jakarta+Sans:wght@300;400;500;700&display=swap" rel="stylesheet">
    <!-- Font Awesome for icons -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    
    <style>
        :root {
            --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            --header-bg: rgba(15, 23, 42, 0.4);
            --card-bg: rgba(30, 41, 59, 0.7);
            --card-border: rgba(255, 255, 255, 0.08);
            --badge-bg: rgba(255, 255, 255, 0.05);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-content: #cbd5e1;
            --accent: #6366f1;
            --accent-hover: #4f46e5;
            --success: #10b981;
            --twitter: #1da1f2;
            --linkedin: #0a66c2;
            --font-display: 'Outfit', sans-serif;
            --font-sans: 'Plus Jakarta Sans', sans-serif;
            --btn-hover-bg: rgba(255, 255, 255, 0.05);
        }

        html[data-theme="light"] {
            --bg-gradient: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
            --header-bg: rgba(255, 255, 255, 0.4);
            --card-bg: rgba(255, 255, 255, 0.7);
            --card-border: rgba(15, 23, 42, 0.08);
            --badge-bg: rgba(0, 0, 0, 0.05);
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --text-content: #334155;
            --accent: #4f46e5;
            --accent-hover: #3730a3;
            --btn-hover-bg: rgba(0, 0, 0, 0.05);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: var(--font-sans);
            background: var(--bg-gradient);
            color: var(--text-primary);
            min-height: 100vh;
            padding: 2rem 1rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            transition: background 0.3s ease, color 0.3s ease;
        }

        header {
            width: 100%;
            max-width: 900px;
            margin-bottom: 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            backdrop-filter: blur(12px);
            background: var(--header-bg);
            padding: 1.5rem 2rem;
            border-radius: 20px;
            border: 1px solid var(--card-border);
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
            transition: background 0.3s ease, border-color 0.3s ease;
        }

        .logo-container {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .logo-icon {
            font-size: 2rem;
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        h1 {
            font-family: var(--font-display);
            font-weight: 800;
            font-size: 1.5rem;
            letter-spacing: -0.02em;
        }

        .subtitle {
            font-size: 0.85rem;
            color: var(--text-secondary);
        }

        .btn-refresh {
            background: var(--accent);
            color: #fff;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: 12px;
            font-family: var(--font-display);
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            align-items: center;
            gap: 0.5rem;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.3);
        }

        .btn-refresh:hover {
            background: var(--accent-hover);
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
        }

        .btn-refresh:active {
            transform: translateY(0);
        }

        .btn-refresh .spinner {
            display: none;
            animation: spin 1s linear infinite;
        }

        .btn-refresh.loading .spinner {
            display: inline-block;
        }

        .btn-refresh.loading .btn-text-icon {
            display: none;
        }

        .btn-export {
            background: transparent;
            color: var(--text-primary);
            border: 1px solid var(--card-border);
            padding: 0.75rem 1.5rem;
            border-radius: 12px;
            font-family: var(--font-display);
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .btn-export:hover {
            background: var(--btn-hover-bg);
            border-color: var(--card-border);
            transform: translateY(-2px);
        }

        .btn-export:active {
            transform: translateY(0);
        }

        .btn-theme {
            background: transparent;
            color: var(--text-primary);
            border: 1px solid var(--card-border);
            width: 2.75rem;
            height: 2.75rem;
            border-radius: 12px;
            font-size: 1.1rem;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .btn-theme:hover {
            background: var(--btn-hover-bg);
            border-color: var(--card-border);
            transform: translateY(-2px);
        }

        .btn-theme:active {
            transform: translateY(0);
        }

        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        main {
            width: 100%;
            max-width: 900px;
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .note-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 20px;
            padding: 2rem;
            backdrop-filter: blur(12px);
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            flex-direction: column;
            gap: 1.25rem;
            position: relative;
            overflow: hidden;
        }

        .note-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: linear-gradient(to bottom, #6366f1, #3b82f6);
            opacity: 0.8;
        }

        .note-card:hover {
            transform: translateY(-4px);
            border-color: rgba(255, 255, 255, 0.15);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }

        .note-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1rem;
        }

        .note-title {
            font-family: var(--font-display);
            font-size: 1.25rem;
            font-weight: 600;
            line-height: 1.4;
            color: var(--text-primary);
        }

        .note-date {
            font-size: 0.85rem;
            color: var(--text-secondary);
            background: var(--badge-bg);
            padding: 0.35rem 0.75rem;
            border-radius: 30px;
            border: 1px solid var(--card-border);
            white-space: nowrap;
            transition: background 0.3s ease, border-color 0.3s ease;
        }

        .note-content {
            font-size: 0.95rem;
            line-height: 1.6;
            color: var(--text-content);
        }

        .note-content a {
            color: #818cf8;
            text-decoration: none;
            transition: color 0.2s;
        }

        .note-content a:hover {
            color: #a5b4fc;
            text-decoration: underline;
        }

        .note-actions {
            display: flex;
            justify-content: flex-end;
            gap: 0.75rem;
            margin-top: 0.5rem;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            padding-top: 1.25rem;
        }

        .btn-social {
            padding: 0.5rem 1rem;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 600;
            font-family: var(--font-display);
            cursor: pointer;
            border: none;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            transition: all 0.2s ease;
            color: #fff;
        }

        .btn-copy {
            background: var(--badge-bg);
            border: 1px solid var(--card-border);
            color: var(--text-primary);
        }

        .btn-copy:hover {
            background: var(--btn-hover-bg);
            border-color: var(--card-border);
            transform: translateY(-2px);
        }

        .btn-twitter {
            background: var(--twitter);
        }

        .btn-twitter:hover {
            background: #1991db;
            transform: translateY(-2px);
        }

        .btn-linkedin {
            background: var(--linkedin);
        }

        .btn-linkedin:hover {
            background: #08529c;
            transform: translateY(-2px);
        }

        #loading-state, #error-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 4rem 2rem;
            text-align: center;
            gap: 1rem;
            background: var(--card-bg);
            border-radius: 20px;
            border: 1px solid var(--card-border);
        }

        .large-spinner {
            font-size: 3rem;
            color: var(--accent);
            animation: spin 1.5s linear infinite;
        }

        .error-icon {
            font-size: 3rem;
            color: #ef4444;
        }

        footer {
            margin-top: auto;
            padding: 2rem 0;
            font-size: 0.8rem;
            color: var(--text-secondary);
            text-align: center;
        }
    </style>
</head>
<body>

    <header>
        <div class="logo-container">
            <i class="fa-solid fa-database logo-icon"></i>
            <div>
                <h1>BigQuery Releases</h1>
                <div class="subtitle">Real-time BigQuery release notes & social sharer</div>
            </div>
        </div>
        <div class="header-actions" style="display: flex; gap: 0.75rem; align-items: center;">
            <button id="theme-toggle" class="btn-theme" onclick="toggleTheme()" aria-label="Toggle Theme">
                <i class="fa-solid fa-moon"></i>
            </button>
            <button id="export-btn" class="btn-export" onclick="exportToCSV()" style="display: none;">
                <i class="fa-solid fa-file-csv"></i>
                <span>Export CSV</span>
            </button>
            <button id="refresh-btn" class="btn-refresh" onclick="fetchNotes()">
                <i class="fa-solid fa-arrows-rotate btn-text-icon"></i>
                <i class="fa-solid fa-spinner spinner"></i>
                <span>Refresh</span>
            </button>
        </div>
    </header>

    <main id="content-area">
        <div id="loading-state">
            <i class="fa-solid fa-circle-notch large-spinner"></i>
            <h2>Fetching release notes...</h2>
            <p style="color: var(--text-secondary)">Parsing feeds from Google Cloud Platform</p>
        </div>
    </main>

    <footer>
        BigQuery Release Notes Tracker &copy; 2026. Made with Flask & Vanilla Web stack.
    </footer>

    <script>
        let currentNotes = [];

        // Clean and prepare texts for social sharing / copy / CSV
        function cleanTextForSharing(title, contentHtml) {
            // Create a temp element to strip HTML tags from content
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = contentHtml;
            let text = tempDiv.textContent || tempDiv.innerText || "";
            
            // Limit characters and append title
            const fullText = title ? `${title}: ${text}` : text;
            return fullText.replace(/\s+/g, ' ').trim();
        }

        function copyToClipboard(title, contentHtml, link, buttonEl) {
            const rawText = cleanTextForSharing(title, contentHtml);
            const textToCopy = `${rawText}\n\nRead more: ${link}`;
            
            navigator.clipboard.writeText(textToCopy).then(() => {
                const originalHtml = buttonEl.innerHTML;
                buttonEl.innerHTML = `<i class="fa-solid fa-check" style="color: var(--success)"></i> Copied!`;
                buttonEl.style.borderColor = "var(--success)";
                setTimeout(() => {
                    buttonEl.innerHTML = originalHtml;
                    buttonEl.style.borderColor = "";
                }, 2000);
            }).catch(err => {
                alert("Failed to copy text: " + err);
            });
        }

        function exportToCSV() {
            if (!currentNotes || currentNotes.length === 0) return;

            // Define CSV headers
            const headers = ["Title", "Published Date", "Link", "Content"];
            
            // Map notes to rows and handle CSV escaping (wrapping with double quotes, escaping double quotes)
            const rows = currentNotes.map(note => {
                const cleanContent = cleanTextForSharing("", note.content); // strip HTML
                return [
                    note.title,
                    note.published,
                    note.link,
                    cleanContent
                ].map(val => `"${val.replace(/"/g, '""')}"`);
            });

            // Combine headers and rows
            const csvContent = [headers.join(","), ...rows.map(e => e.join(","))].join("\n");
            
            // Create a blob and trigger download
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.setAttribute("href", url);
            link.setAttribute("download", `bigquery_release_notes_${new Date().toISOString().split('T')[0]}.csv`);
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }

        function shareTwitter(title, contentHtml, link) {
            const rawText = cleanTextForSharing(title, contentHtml);
            // Limit to fit tweet length safely
            const textToShare = rawText.length > 200 ? rawText.substring(0, 197) + "..." : rawText;
            const tweetText = encodeURIComponent(textToShare + "\\n\\nRead more: " + link);
            window.open(`https://twitter.com/intent/tweet?text=${tweetText}`, '_blank');
        }

        function shareLinkedin(title, contentHtml, link) {
            const encodedUrl = encodeURIComponent(link);
            const rawText = cleanTextForSharing(title, contentHtml);
            const textToShare = rawText.length > 300 ? rawText.substring(0, 297) + "..." : rawText;
            const summary = encodeURIComponent(textToShare);
            const source = encodeURIComponent("BigQuery Releases");
            // Modern LinkedIn sharing URL
            window.open(`https://www.linkedin.com/sharing/share-offsite/?url=${encodedUrl}`, '_blank');
        }

        function toggleTheme() {
            const html = document.documentElement;
            const themeBtn = document.getElementById('theme-toggle');
            const currentTheme = html.getAttribute('data-theme') || 'dark';
            
            if (currentTheme === 'dark') {
                html.setAttribute('data-theme', 'light');
                themeBtn.innerHTML = `<i class="fa-solid fa-sun"></i>`;
                localStorage.setItem('theme', 'light');
            } else {
                html.removeAttribute('data-theme');
                themeBtn.innerHTML = `<i class="fa-solid fa-moon"></i>`;
                localStorage.setItem('theme', 'dark');
            }
        }

        async function fetchNotes() {
            const refreshBtn = document.getElementById('refresh-btn');
            const exportBtn = document.getElementById('export-btn');
            const contentArea = document.getElementById('content-area');
            
            refreshBtn.classList.add('loading');
            refreshBtn.disabled = true;
            if (exportBtn) exportBtn.style.display = 'none';

            try {
                const response = await fetch('/api/notes');
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                const data = await response.json();
                
                if (data.error) {
                    showError(data.error);
                    return;
                }

                currentNotes = data.notes || [];
                renderNotes(currentNotes);
                if (exportBtn && currentNotes.length > 0) {
                    exportBtn.style.display = 'flex';
                }
            } catch (error) {
                showError("Failed to load release notes. Please check your internet connection.");
            } finally {
                refreshBtn.classList.remove('loading');
                refreshBtn.disabled = false;
            }
        }

        function renderNotes(notes) {
            const contentArea = document.getElementById('content-area');
            if (!notes || notes.length === 0) {
                contentArea.innerHTML = `
                    <div id="error-state">
                        <i class="fa-solid fa-triangle-exclamation error-icon" style="color: #eab308"></i>
                        <h2>No Release Notes Found</h2>
                        <p>Feed parsed successfully but contained no updates.</p>
                    </div>
                `;
                return;
            }

            let html = '';
            notes.forEach(note => {
                // Escape simple quotes and double quotes for JS inline arguments
                const escapedTitle = note.title.replace(/'/g, "\\\\'").replace(/"/g, '\\\\"');
                const escapedContent = note.content.replace(/'/g, "\\\\'").replace(/"/g, '\\\\"').replace(/\\n/g, ' ');
                const escapedLink = note.link.replace(/'/g, "\\\\'").replace(/"/g, '\\\\"');

                html += `
                    <div class="note-card">
                        <div class="note-header">
                            <h2 class="note-title">${note.title}</h2>
                            <span class="note-date">${note.published}</span>
                        </div>
                        <div class="note-content">
                            ${note.content}
                        </div>
                        <div class="note-actions">
                            <button class="btn-social btn-copy" onclick="copyToClipboard('${escapedTitle}', '${escapedContent}', '${escapedLink}', this)">
                                <i class="fa-regular fa-copy"></i> Copy
                            </button>
                            <button class="btn-social btn-twitter" onclick="shareTwitter('${escapedTitle}', '${escapedContent}', '${escapedLink}')">
                                <i class="fa-brands fa-x-twitter"></i> Tweet
                            </button>
                            <button class="btn-social btn-linkedin" onclick="shareLinkedin('${escapedTitle}', '${escapedContent}', '${escapedLink}')">
                                <i class="fa-brands fa-linkedin-in"></i> Share
                            </button>
                        </div>
                    </div>
                `;
            });
            contentArea.innerHTML = html;
        }

        function showError(message) {
            const contentArea = document.getElementById('content-area');
            contentArea.innerHTML = `
                <div id="error-state">
                    <i class="fa-solid fa-circle-exclamation error-icon"></i>
                    <h2>Error Occurred</h2>
                    <p style="color: var(--text-secondary)">${message}</p>
                </div>
            `;
        }

        // Set initial theme and load notes
        document.addEventListener('DOMContentLoaded', () => {
            const savedTheme = localStorage.getItem('theme') || 'dark';
            const html = document.documentElement;
            const themeBtn = document.getElementById('theme-toggle');
            
            if (savedTheme === 'light') {
                html.setAttribute('data-theme', 'light');
                if (themeBtn) themeBtn.innerHTML = `<i class="fa-solid fa-sun"></i>`;
            } else {
                html.removeAttribute('data-theme');
                if (themeBtn) themeBtn.innerHTML = `<i class="fa-solid fa-moon"></i>`;
            }
            fetchNotes();
        });
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/api/notes")
def get_notes():
    try:
        # GCP documentation pages sometimes block simple programmatic requests.
        # User-Agent header helps bypass this behavior if present.
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        res = requests.get(FEED_URL, headers=headers, timeout=15)
        if res.status_code != 200:
            return jsonify({"error": f"Failed to fetch feed, status code {res.status_code}"}), 500

        feed = feedparser.parse(res.content)
        notes = []

        # Iterate over entry entries in the feed
        for entry in feed.entries:
            notes.append({
                "title": entry.get("title", "No Title"),
                "link": entry.get("link", "#"),
                "published": entry.get("published", entry.get("updated", "Unknown Date")),
                "content": entry.get("summary", entry.get("description", ""))
            })
            
        return jsonify({"notes": notes})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
