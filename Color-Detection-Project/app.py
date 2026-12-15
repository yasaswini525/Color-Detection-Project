"""Streamlit interface for the interactive color detection project."""

from __future__ import annotations

import hashlib

import cv2
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

from color_detection import (
    DominantColor,
    decode_image,
    get_dominant_colors,
    nearest_color_name,
    rgb_to_bgr,
    rgb_to_hex,
    rgb_to_hsv,
)

st.set_page_config(
    page_title="Interactive Color Detection",
    page_icon="🎨",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(145deg, #f8fafc 0%, #eef2ff 100%); }
    .block-container { max-width: 1280px; padding-top: 2rem; }
    .hero {
        padding: 1.5rem 1.8rem; border-radius: 18px; color: white;
        background: linear-gradient(115deg, #4338ca, #0f766e);
        margin-bottom: 1.2rem;
    }
    .hero h1 { margin: 0; color: white; }
    .hero p { margin: .55rem 0 0; color: #e0e7ff; }
    .color-swatch {
        min-height: 100px; border: 1px solid #cbd5e1; border-radius: 12px;
        display: flex; align-items: flex-end; padding: 12px;
        font-weight: 700; box-shadow: 0 5px 16px #0f172a18;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>Interactive Color Detection System</h1>
      <p>Click any point in an image to inspect its color, adjust RGB values,
      and explore the image's most common colors.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write(
    "Upload a JPG, JPEG, or PNG image. The image is processed locally by this "
    "app; click on it to read the color at that pixel."
)

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, and PNG.",
)

if uploaded_file is None:
    st.info("Upload an image to begin. A sample palette is available in the project's assets folder.")
    st.stop()

image_bytes = uploaded_file.getvalue()
try:
    image_rgb = decode_image(image_bytes)
except ValueError as error:
    st.error(f"Could not open this image: {error}")
    st.stop()

image_id = hashlib.sha256(image_bytes).hexdigest()[:12]
image_height, image_width = image_rgb.shape[:2]

st.subheader("Click the image to select a pixel")
max_display_width = 900
max_display_height = 650
resize_scale = min(
    1.0,
    max_display_width / image_width,
    max_display_height / image_height,
)
display_width = max(1, round(image_width * resize_scale))
display_height = max(1, round(image_height * resize_scale))

if (display_width, display_height) != (image_width, image_height):
    display_rgb = cv2.resize(
        image_rgb, (display_width, display_height), interpolation=cv2.INTER_AREA
    )
else:
    display_rgb = image_rgb

click = streamlit_image_coordinates(
    display_rgb,
    width=display_width,
    height=display_height,
    key=f"image-click-{image_id}",
    cursor="crosshair",
)

if "selected_pixel" not in st.session_state or st.session_state.get("image_id") != image_id:
    st.session_state["selected_pixel"] = (image_width // 2, image_height // 2)
    st.session_state["image_id"] = image_id

if isinstance(click, dict) and click.get("x") is not None and click.get("y") is not None:
    display_x = max(0, min(display_width - 1, int(click["x"])))
    display_y = max(0, min(display_height - 1, int(click["y"])))
    source_x = min(image_width - 1, round(display_x * image_width / display_width))
    source_y = min(image_height - 1, round(display_y * image_height / display_height))
    st.session_state["selected_pixel"] = (source_x, source_y)

selected_x, selected_y = st.session_state["selected_pixel"]
selected_rgb = tuple(int(value) for value in image_rgb[selected_y, selected_x])
selection_signature = (image_id, selected_x, selected_y)

if st.session_state.get("slider_selection_signature") != selection_signature:
    for channel, value in zip(("red", "green", "blue"), selected_rgb):
        st.session_state[f"adjust_{channel}"] = value
    st.session_state["slider_selection_signature"] = selection_signature

st.caption("If the image was resized to fit the page, click coordinates are mapped back to the original image pixels.")

st.divider()
st.subheader("Selected pixel")
result_columns = st.columns([1.1, 1, 1])
selected_hex = rgb_to_hex(selected_rgb)
selected_name = nearest_color_name(selected_rgb)

with result_columns[0]:
    st.markdown(
        f'<div class="color-swatch" style="background:{selected_hex};'
        f'color:{"#ffffff" if sum(selected_rgb) < 380 else "#111827"}">'
        f'{selected_name.title()} · {selected_hex}</div>',
        unsafe_allow_html=True,
    )
with result_columns[1]:
    st.metric("Pixel coordinates (x, y)", f"({selected_x}, {selected_y})")
    st.write(f"**Color name:** {selected_name.title()}")
with result_columns[2]:
    st.write(f"**RGB:** `{selected_rgb}`")
    st.write(f"**BGR:** `{rgb_to_bgr(selected_rgb)}`")
    st.write(f"**HSV:** `{rgb_to_hsv(selected_rgb)}`")
    st.write(f"**HEX:** `{selected_hex}`")

st.subheader("Adjust the RGB color")
st.caption("Move the sliders to preview a different color. The selected image pixel stays unchanged.")
slider_columns = st.columns(3)
slider_values: list[int] = []
for column, channel, label in zip(
    slider_columns, ("red", "green", "blue"), ("Red", "Green", "Blue")
):
    with column:
        slider_values.append(
            st.slider(
                label,
                min_value=0,
                max_value=255,
                key=f"adjust_{channel}",
            )
        )

adjusted_rgb = tuple(slider_values)
adjusted_hex = rgb_to_hex(adjusted_rgb)
preview_columns = st.columns([1, 2])
with preview_columns[0]:
    st.markdown(
        f'<div class="color-swatch" style="background:{adjusted_hex};'
        f'color:{"#ffffff" if sum(adjusted_rgb) < 380 else "#111827"}">'
        f'Preview · {adjusted_hex}</div>',
        unsafe_allow_html=True,
    )
with preview_columns[1]:
    st.write(f"**Adjusted RGB:** `{adjusted_rgb}`")
    st.write(f"**Adjusted color name:** {nearest_color_name(adjusted_rgb).title()}")

st.divider()
st.subheader("Top 5 dominant colors")
st.caption(
    "OpenCV groups similar image pixels into color clusters. The percentage is "
    "the estimated share of pixels assigned to each cluster."
)
try:
    dominant_colors: list[DominantColor] = get_dominant_colors(image_rgb, count=5)
except ValueError as error:
    st.error(f"Color analysis failed: {error}")
    st.stop()

table_data = [
    {
        "Color name": color.name.title(),
        "RGB": f"({color.rgb[0]}, {color.rgb[1]}, {color.rgb[2]})",
        "HEX": color.hex_code,
        "Image share": f"{color.percentage:.1f}%",
    }
    for color in dominant_colors
]
st.dataframe(pd.DataFrame(table_data), width="stretch", hide_index=True)

figure, axis = plt.subplots(figsize=(9, max(2.6, len(dominant_colors) * 0.62)))
labels = [f"{color.name.title()}  {color.hex_code}" for color in dominant_colors]
percentages = [color.percentage for color in dominant_colors]
axis.barh(
    labels,
    percentages,
    color=[color.hex_code for color in dominant_colors],
    edgecolor="#475569",
    linewidth=0.5,
)
axis.invert_yaxis()
axis.set_xlabel("Share of image (%)")
axis.set_title("Dominant color distribution")
axis.set_xlim(0, max(10, max(percentages, default=0) * 1.18))
axis.grid(axis="x", alpha=0.2)
figure.tight_layout()
st.pyplot(figure, width="stretch")
plt.close(figure)

with st.expander("How pixel color detection works"):
    st.markdown(
        """
        - OpenCV decodes the upload into a BGR image; the app converts it to RGB
          because web images and the color swatches use RGB ordering.
        - A click is mapped from the displayed image back to its original pixel
          coordinates. NumPy reads that pixel's three channel values.
        - RGB is converted to OpenCV HSV (hue is 0–179; saturation and value are
          0–255). HEX encodes the same RGB channels as `#RRGGBB`.
        - A nearest-color lookup compares the selected RGB value with standard
          CSS color names. It is an approximation, not a human perception model.
        - Dominant colors are estimated by OpenCV k-means clustering, so nearby
          shades can be grouped together.
        """
    )
