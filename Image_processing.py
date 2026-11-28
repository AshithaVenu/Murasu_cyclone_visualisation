
from pathlib import Path
from PIL import Image
from datetime import datetime

# ==========================================
# 1. PROJECT DIRECTORIES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

input_dir = BASE_DIR /"Murasu_Project"/ "satellite_frames"
png_dir = BASE_DIR / "processed_frames"
output_dir = BASE_DIR / "outputs"

png_dir.mkdir(exist_ok=True)
output_dir.mkdir(exist_ok=True)

# Find all GIF files
gif_files = list(input_dir.glob("*.gif"))

# Sort chronologically using timestamps in filenames
gif_files.sort(
    key=lambda f: datetime.strptime(f.stem, "%Y%m%d%H%M")
)

print("Total GIF observations:", len(gif_files))


# ==========================================
# 2. CONVERT GIF TO RGB PNG
# ==========================================

print("\nStarting RGB conversion...")

for i, file in enumerate(gif_files, start=1):

    with Image.open(file) as img:

        # Extract first frame
        img.seek(0)

        # Convert palette image to RGB
        rgb_image = img.convert("RGB")

        # Save as PNG using original filename
        output_file = png_dir / f"{file.stem}.png"

        rgb_image.save(output_file, format="PNG")

    print(f"Processed {i}/{len(gif_files)}: {file.name}")

print("\nRGB conversion completed!")



# ==========================================
# 3. CREATE TIMESTAMPED ANIMATION
# ==========================================

from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio
import numpy as np

print("\nPreparing cyclone animation...")

# Read processed PNG files chronologically
png_files = sorted(
    png_dir.glob("*.png"),
    key=lambda f: datetime.strptime(f.stem, "%Y%m%d%H%M")
)

if not png_files:
    raise ValueError("No PNG frames found!")

# ==========================================
# 4. ANIMATION SETTINGS
# ==========================================

FPS = 10

# GIF duration is specified in milliseconds
frame_duration_ms = round(1000 / FPS)

# Load font
try:
    font = ImageFont.truetype("arial.ttf", 18)
except OSError:
    font = ImageFont.load_default()

frames = []

# ==========================================
# 5. ADD UTC TIMESTAMPS
# ==========================================

print("Adding UTC timestamps...")

for i, file in enumerate(png_files, start=1):

    with Image.open(file) as img:

        frame = img.convert("RGB")

    # Extract timestamp from filename
    timestamp = datetime.strptime(
        file.stem, "%Y%m%d%H%M"
    )

    timestamp_text = timestamp.strftime(
        "%Y-%m-%d %H:%M UTC"
    )

    # Create transparent overlay
    overlay = Image.new(
        "RGBA", frame.size, (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(overlay)

    # Calculate text dimensions
    bbox = draw.textbbox(
        (0, 0), timestamp_text, font=font
    )

    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Position at top-left
    x, y = 12, 12

    # Add semi-transparent background
    draw.rounded_rectangle(
        (x - 5, y - 5,
         x + text_width + 5,
         y + text_height + 10),
        radius=5,
        fill=(0, 0, 0, 170)
    )

    # Draw timestamp
    draw.text(
        (x, y),
        timestamp_text,
        font=font,
        fill=(255, 255, 255, 255)
    )

    # Combine overlay and original image
    frame = Image.alpha_composite(
        frame.convert("RGBA"), overlay
    ).convert("RGB")

    frames.append(frame)

    print(f"Timestamped {i}/{len(png_files)}")


# ==========================================
# 6. CHECK FRAME DIMENSIONS
# ==========================================

dimensions = {frame.size for frame in frames}

if len(dimensions) != 1:
    raise ValueError(
        f"Inconsistent image dimensions: {dimensions}"
    )

print("Frame dimensions:", frames[0].size)


# ==========================================
# 7. EXPORT ANIMATED GIF
# ==========================================

gif_output = output_dir / "Murasu_Cyclone_Animation.gif"

frames[0].save(
    gif_output,
    save_all=True,
    append_images=frames[1:],
    duration=frame_duration_ms,
    loop=0,
    disposal=2,
    optimize=False
)

print("\nGIF successfully created!")
print("GIF:", gif_output)


# ==========================================
# 8. EXPORT MP4 VIDEO
# ==========================================

mp4_output = output_dir / "Murasu_Cyclone_Animation.mp4"

print("\nCreating MP4 video...")

with imageio.get_writer(
    mp4_output,
    fps=FPS,
    codec="libx264",
    quality=8,
    pixelformat="yuv420p"
) as writer:

    for i, frame in enumerate(frames, start=1):

        writer.append_data(
            np.asarray(frame)
        )

        print(f"Video frame {i}/{len(frames)}")

print("\nMP4 successfully created!")
print("MP4:", mp4_output)


# ==========================================
# 9. FINAL SUMMARY
# ==========================================

total_duration = len(frames) / FPS

print("\n===================================")
print("CYCLONE ANIMATION COMPLETED")
print("===================================")

print("Total observations:", len(frames))
print("Image dimensions:", frames[0].size)
print("Playback speed:", FPS, "FPS")
print("GIF frame duration:", frame_duration_ms, "ms")
print("Total animation duration:", round(total_duration, 2), "seconds")

print("\nGenerated files:")
print("1.", gif_output)
print("2.", mp4_output)
