# Baccarat Trend Analyzer (Streamlit)

This is a ready-to-deploy Streamlit web app that lets you record baccarat results (庄/闲/和), visualize trends, compute simple windowed statistics, and export data as CSV.

## Files
- `baccarat_trend_app.py` - Streamlit app main file
- `requirements.txt` - Python dependencies

## Deploy to Streamlit Cloud (fast)
1. Create a GitHub repository and push the files from this package.
2. Go to https://streamlit.io/cloud and sign in with GitHub.
3. Click "New app", select your repository and the file `baccarat_trend_app.py`, then Deploy.
4. Streamlit will build the app and provide a public URL like `https://<your-app>.streamlit.app`.

## Run locally
1. Create a virtual environment and install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run the app:
   ```
   streamlit run baccarat_trend_app.py
   ```
3. Open the local URL shown by Streamlit in your browser.

## Notes
- This tool is for teaching and analysis only. Baccarat results are independent random events; this app does not and cannot reliably predict future outcomes.
- Session "save" is session-based. To persist data between sessions, deploy to a platform and/or integrate external storage.

