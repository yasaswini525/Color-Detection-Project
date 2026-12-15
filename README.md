# Interactive Color Detection System

A beginner-friendly color detection dashboard built with Python, OpenCV, NumPy,
Pandas, Matplotlib, and Streamlit.

## Project files

- [Open the project folder](./Color-Detection-Project/)
- [Read the full setup and usage guide](./Color-Detection-Project/README.md)
- [View the sample dashboard](./Color-Detection-Project/screenshots/dashboard.png)

The app lets you upload an image, click a pixel to inspect its RGB, BGR, HSV,
and HEX values, preview adjusted RGB colors, and analyze the five most dominant
colors.

## Run on Windows

Open PowerShell in the `Color-Detection-Project` folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

See the [full README](./Color-Detection-Project/README.md) for concepts, tests,
troubleshooting, and GitHub instructions.
