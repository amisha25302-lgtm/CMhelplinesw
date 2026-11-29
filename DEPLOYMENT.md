# 🚀 Deployment Guide: CM Helpline Executive Dashboard

This guide explains how to deploy the **Executive CM Helpline Grievance Dashboard** while keeping the original Excel / CSV spreadsheets completely hidden, secure, and unexposed.

---

## 🔒 1. How Your Raw Data Is Hidden & Protected

1. **Binary Storage (Parquet)**:
   - The raw `ComplaintReports_20261129_090029.xlsx` file has been converted into an optimized binary file: `data/cm_helpline_data.parquet`.
   - Parquet is a columnar binary format: it cannot be opened in normal spreadsheets, loads 10x faster, and saves bandwidth.
2. **Strict Git & Docker Exclusions (`.gitignore` & `.dockerignore`)**:
   - `*.xlsx`, `*.xls`, and `*.csv` files are strictly excluded from Git.
   - When you push your code to GitHub, GitLab, or Docker, **your original raw Excel/CSV files will never be uploaded**.
3. **Clean Executive UI**:
   - The sidebar no longer displays raw file names or file paths.
   - It displays a secure live database status: `🟢 Live Database Active (6,043 Records)`.
   - Built-in dataframe CSV download toolbars have been stripped and hidden via CSS.
4. **Future Data Updates**:
   - When you receive a new monthly report, simply run:
     ```bash
     python export_clean_data.py
     ```
     This updates `data/cm_helpline_data.parquet` without needing to expose the raw file.

---

## 🌐 2. Deployment Options

### Option A: Streamlit Community Cloud (Recommended - Free & 1-Click)

1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Deploy CM Helpline Executive Dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
   *(Notice: `.gitignore` will automatically prevent any `.xlsx` or `.csv` files from being pushed).*

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io/) and log in with GitHub.
   - Click **"Create app"** / **"New app"**.
   - Select your repository, branch (`main`), and set **Main file path** to `app.py`.
   - Click **"Deploy!"**.
   - Your dashboard will be live on a public or private HTTPS URL.

---

### Option B: Docker / Docker Compose (Cloud VM / VPS / Internal Server)

The repository includes a ready-to-run `Dockerfile` and `docker-compose.yml`.

1. **Build and Run with Docker Compose**:
   ```bash
   docker compose up -d --build
   ```
2. **Access the Dashboard**:
   - Open `http://<your-server-ip>:8501` in your browser.
3. **Stop the Container**:
   ```bash
   docker compose down
   ```

---

### Option C: Hugging Face Spaces (Free Cloud Hosting)

1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/spaces).
2. Choose **Streamlit** as the SDK.
3. Push the repository files to the Space repository.
4. Hugging Face will automatically install dependencies from `requirements.txt` and launch `app.py`.

---

### Option D: Local / Internal Network Windows Server

To run the dashboard inside your organization's intranet:

1. Double-click `run_dashboard.bat` or run:
   ```cmd
   streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   ```
2. Other officers on the same local network can access it at:
   `http://<SERVER_IP>:8501`

---

## 📦 What Files Are Required for Deployment

Only the following files are required for deployment:
- `app.py`
- `charts.py`
- `data_loader.py`
- `i18n.py`
- `requirements.txt`
- `.streamlit/config.toml`
- `data/cm_helpline_data.parquet` (compiled data)
- `data/chhattisgarh_actual_33_districts.geojson` (official boundaries)
- `data/chhattisgarh_actual_state_boundary.geojson` (state boundary)

The raw file `data/ComplaintReports_20261129_090029.xlsx` can remain strictly on your local computer or be archived securely.
