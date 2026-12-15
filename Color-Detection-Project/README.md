# Interactive Color Detection System Using Python and OpenCV

An interactive image-color exploration dashboard built with Python, OpenCV,
NumPy, Pandas, Matplotlib, and Streamlit. Upload a picture, click a pixel, and
inspect its color values; adjust RGB sliders and analyze the five most dominant
colors in the image.

## Project structure

```text
Color-Detection-Project/
├── app.py
├── color_detection.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── assets/
│   └── sample_palette.png
├── screenshots/
│   └── .gitkeep
└── tests/
    └── test_color_detection.py
```

## Objectives

- Read JPG, JPEG, and PNG image uploads safely.
- Select pixels by clicking directly on the displayed image.
- Show the selected pixel's coordinates, approximate name, RGB, BGR, HSV, and
  HEX values.
- Adjust red, green, and blue channels with interactive sliders.
- Cluster the image pixels and visualize its top five dominant colors.
- Explain the image and color processing in approachable terms.

## Technologies

- **Python** — application and image-processing logic.
- **OpenCV (`cv2`)** — image decoding, color conversion, resizing, and k-means.
- **NumPy** — pixel arrays and channel calculations.
- **Pandas** — the dominant-color results table.
- **Matplotlib** — the dominant-color distribution chart.
- **Streamlit** — the web dashboard.
- **streamlit-image-coordinates** — click coordinates for the image component.

## Features

- Upload JPG, JPEG, or PNG images and report invalid image data clearly.
- Click to inspect an image pixel; large images are resized for display and the
  click is mapped back to the original image.
- See a color preview, pixel coordinates, named-color approximation, RGB, BGR,
  OpenCV HSV, and HEX values.
- Change RGB slider values and preview the adjusted color immediately.
- View a ranked table and chart of up to five dominant colors.
- Reuse image/color-processing helpers independently of the Streamlit UI.

## Color and pixel concepts

- **Pixel:** a single image point storing channel values. This project reads a
  pixel as `(red, green, blue)` after converting OpenCV's decoded image.
- **RGB:** red, green, and blue channels, each in the range 0–255.
- **BGR:** blue, green, and red channel order, used by OpenCV's standard image
  decoder.
- **HSV:** hue, saturation, and value. In OpenCV's 8-bit HSV representation,
  hue is 0–179 and saturation/value are 0–255.
- **HEX:** a web color string such as `#FF0000`, encoding RGB as two
  hexadecimal digits per channel.
- **Color name:** the nearest CSS4 named color by Euclidean distance in RGB.
  This is a useful label, not a perceptual guarantee.
- **Dominant colors:** OpenCV k-means groups similar pixels; the reported shares
  are cluster proportions, so results are estimates rather than exact named
  color counts.

## Installation on Windows

### 1. Install Python

Install **Python 3.11 or 3.12** from [python.org/downloads](https://www.python.org/downloads/).
During setup, select **Add python.exe to PATH**. Confirm in PowerShell:

```powershell
py --version
```

The project dependencies support Python 3.10 and newer; Python 3.11/3.12 are
recommended for a straightforward Windows setup.

### 2. Install Visual Studio Code

Install [Visual Studio Code](https://code.visualstudio.com/). In VS Code, install
the Microsoft **Python** extension, then choose **File → Open Folder** and open
the `Color-Detection-Project` folder.

### 3. Create and activate a virtual environment

Open the VS Code terminal (**Terminal → New Terminal**) and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for this terminal, run the following command
once for the current user, then activate the environment again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Alternatively, do not activate the environment and call its executables with
`.venv\Scripts\python.exe` and `.venv\Scripts\streamlit.exe`.

### 4. Install packages

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the application

From the project directory, with `.venv` active:

```powershell
python -m streamlit run app.py
```

Streamlit opens the dashboard in your browser (normally at
`http://localhost:8501`). Upload `assets/sample_palette.png` to try the sample,
then click on a color block and try the RGB sliders.

To stop the local server, focus the terminal and press **Ctrl+C**.

## Tests

Run the focused processing tests with Python's built-in test runner:

```powershell
python -m unittest discover -s tests -v
```

The tests cover channel conversions, invalid input handling, image decoding,
and ranking of dominant colors.

## Screenshots

![Color detection dashboard with the sample palette](screenshots/dashboard.png)

The image component displays the uploaded picture, and the dashboard provides
the clicked pixel's values, an adjustable color preview, a dominant-color
table, and a distribution chart.

## Sample output

For the sample image, clicking the first (red) block reports
`RGB (239, 68, 68)`, `BGR (68, 68, 239)`, `HSV (0, 182, 239)`, and
`HEX #EF4444`. The nearest CSS color label is **Tomato**. Pixel coordinates
depend on where you click.

## Key insights

- Convert BGR to RGB before displaying web-style swatches or interpreting RGB
  channel order.
- A click on a resized image must be mapped back to source-image coordinates
  before reading the original pixel.
- HSV and RGB describe the same color in different channel systems and are
  useful for different image-processing tasks.
- Clustering groups similar shades; more complex images naturally produce
  approximate dominant-color results.

## Future enhancements

- Add a brush/hover mode and a color history.
- Allow users to export the dominant-color table as CSV.
- Offer selectable color-name datasets and alternative distance metrics.
- Add batch image analysis and an optional downloadable report.

## GitHub submission

Create an empty repository on GitHub (do not initialize it with a README if you
already have this local README). Replace `YOUR-USERNAME` and `YOUR-REPOSITORY`
with your GitHub account and repository name. Run these commands from this
project directory:

```powershell
git init
git add .
git commit -m "Build interactive color detection project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

If the repository already has a remote, inspect it with `git remote -v` and use
`git remote set-url origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git`
instead of adding a second `origin`. Sign in when Git prompts you; never put a
GitHub token in the source files.
