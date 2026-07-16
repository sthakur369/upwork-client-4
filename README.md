# Internal Company Knowledge Assistant

This app turns a public Google Spreadsheet into a private company knowledge assistant. Paste a spreadsheet link, then ask questions about SOPs, approvals, processes, and required fields.

The app reads every worksheet, stores embeddings locally on your computer, and uses Gemini only with the relevant spreadsheet content. It does not use Google Search or internet knowledge to answer questions.

## Dashboard

![Dashboard](screenshots/1.png)


---


![Dashboard](screenshots/2.png)


## What you need

- Python 3.10 or newer
- A Gemini API key
- A public Google Spreadsheet (shared as **Anyone with the link - Viewer**). I'm using this which i created for testing: [Google Sheet](https://docs.google.com/spreadsheets/d/1y4kM2jHWSOEuaNUJ0eg8zccY8GXZ-_ui3M4o1Zid-Es/edit?usp=sharing)
- Internet access for the initial package/model download and Gemini requests

## 1. Get a Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/apikey).
2. Sign in with your Google account.
3. Select **Create API key**.
4. Copy the key. Keep it private and do not add it to the project files.

## 2. Install the app

Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

## 3. Start the app

```bash
streamlit run app.py
```

Streamlit will display a local link, usually `http://localhost:8501`. Open it in your browser.

## 4. Load your company knowledge

1. In Google Sheets, click **Share**.
2. Set access to **Anyone with the link - Viewer**.
3. Copy the normal spreadsheet URL from your browser.
4. In the app sidebar, paste your **Gemini API key**.
5. Paste the Google Spreadsheet URL.
6. Click **Load knowledge**.

The first load may take a little longer because the local embedding model is downloaded. When complete, the sidebar shows the number of worksheets and indexed chunks.

## 5. Ask questions

Open the **Chat** page and ask questions such as:

- `Who approves a Purchase Order?`
- `How do I create a Purchase Order?`
- `What fields are mandatory before vendor payment?`

Each answer includes retrieved sources. Use:

- **Knowledge Explorer** to see what was learned from each worksheet.
- **Retrieval Inspector** to see the chunks used for each question.
- **Refresh knowledge** after the spreadsheet is updated.

## Important notes

- The default model is `gemini-3.1-flash-lite`.
- Your Gemini key is kept only for the current browser session and is not saved to disk.
- The local `chroma_db` folder stores the spreadsheet knowledge on your computer.
- Private spreadsheets are not supported in this version; the sheet must be link-accessible.
- If Gemini reports a quota or billing error, check the API key's billing and usage in Google AI Studio.
