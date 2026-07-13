# ⚙️ Cortex — OS Automation Suite

**Cortex** is a professional, GUI-based automation toolkit built in Python for the **InternGrow Python Programming Track** internship (Task 3: Multi-Functional OS Automation Suite). It combines three independent automation utilities — file sorting, regex-based text extraction, and targeted web scraping — into a single unified application.

> Upgrade Feature Implemented: A unified script that categorizes directories by file type, compresses log files into zip archives, and fires a desktop notification on completion.

## 📸 Screenshots

| Dashboard | File Sorter | Regex Extractor | Web Scraper |
|:---:|:---:|:---:|:---:|
| ![Dashboard](screenshots/dashboard.png) | ![File Sorter](screenshots/file-sorter.png) | ![Regex Extractor](screenshots/regex-extractor.png) | ![Web Scraper](screenshots/web-scraper.png) |


## 🚀 Features

- **📁 File Sorter** — automatically categorizes files into folders by type (Images, Documents, Videos, Audio, Archives, Code, Logs, Others)
- **👁 Dry-Run Preview** — see exactly what will happen before anything is moved, for safe, non-destructive automation
- **🗜 Log Compression (Upgrade Feature)** — compresses all `.log` files into a single timestamped zip archive
- **🔔 Desktop Notifications (Upgrade Feature)** — fires a native OS notification when sorting or compression completes
- **🔍 Regex Text Extractor** — pulls emails, phone numbers, URLs, dates, hashtags, IP addresses, or any custom regex pattern out of text or a `.txt` file
- **🌐 Targeted Web Scraper** — fetches a webpage and extracts links, headings, images, paragraphs, or elements matching a custom CSS selector
- **📊 Live Dashboard** — tracks stats across all three tools (files sorted, logs compressed, extractions run, scrapes run)
- **☀️ Dark / Light Theme Toggle**
- **💾 Export Results** — save extraction/scraping results to `.txt`
- **Threaded Operations** — file sorting and web requests run in the background so the GUI never freezes


## 🛠️ Tech Stack

- **Python 3** — core language
- **Tkinter** — GUI framework (custom tabbed interface, gradient header, cards)
- **Requests** + **BeautifulSoup4** — web scraping
- **re** (built-in) — regex-based text extraction
- **shutil** + **zipfile** + **pathlib** (built-in) — file sorting and log compression
- **plyer** — cross-platform desktop notifications
- **Threading** — non-blocking file and network operations


## 📂 Project Structure

```
InternGrow_OSAutomationSuite/
├── screenshots/          # README screenshots
├── cortex_app.py          # Main GUI application (entry point)
├── file_sorter.py          # File categorization, preview, and log compression logic
├── text_extractor.py        # Regex extraction logic
├── web_scraper.py            # Web scraping logic (requests + BeautifulSoup)
├── notifier.py                 # Desktop notification helper (plyer)
├── cortex_icon.ico              # Custom app icon
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```


## ⚙️ Installation & Usage

1. **Clone the repository**
   ```bash
   git clone https://github.com/mubashirjaved78/InternGrow_OSAutomationSuite.git
   cd InternGrow_OSAutomationSuite
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python cortex_app.py
   ```


## 🧠 How It Works

### File Sorter
```
Select a folder
     │
     ▼
Preview (Dry Run) → shows the sort plan without touching any files
     │
     ▼
Sort Now → moves each file into a category subfolder based on its extension
     │
     ▼
Compress Logs → zips all .log files into a timestamped archive, deletes originals
     │
     ▼
Desktop notification fires on completion
```

### Regex Extractor
```
Paste text or load a .txt file → choose a pattern (or write a custom regex)
     │
     ▼
re.findall() scans the text and returns unique matches
     │
     ▼
Results shown in-app, optionally exported to .txt
```

### Web Scraper
```
Enter a URL → choose a target (links, headings, images, paragraphs, or a custom CSS selector)
     │
     ▼
requests fetches the page → BeautifulSoup parses the HTML
     │
     ▼
Matching elements extracted and shown in-app, optionally exported to .txt
```


## 🎥 Demo Video

_Link to LinkedIn demo video will be added here._


## 👤 Author

**Mubashir Javed**
BSAI Student, Emerson University Multan

Built as part of the **InternGrow Python Programming Track** internship.


## 📄 License

This project is licensed under the [MIT License](LICENSE).
