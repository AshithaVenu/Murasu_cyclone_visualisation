
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin
from datetime import datetime
import re
import time

# RAMMB Murasu archive
archive_url = (
    "https://tc.cira.colostate.edu/tc_realtime/"
    "archive.asp?product=4kmirimg&storm_identifier=io042026"
)

# Output folder
output_dir = Path("Murasu_Project/satellite_frames")
output_dir.mkdir(parents=True, exist_ok=True)

# Request archive page
response = requests.get(
    archive_url,
    timeout=30,
    headers={"User-Agent": "Mozilla/5.0"}
)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

# Extract GIF links
image_links = []

for link in soup.find_all("a", href=True):

    href = link["href"]

    if (
        "2026io04_4kmirimg_" in href
        and href.endswith(".gif")
    ):
        image_links.append(urljoin(archive_url, href))

# Remove duplicates
image_links = sorted(set(image_links))

print("Total GIF links found:", len(image_links))

# Extract timestamps
pattern = re.compile(
    r"2026io04_4kmirimg_(\d{12})\.gif"
)

# Select one image per 30-minute interval
selected = {}
for url in image_links:

    match = pattern.search(url)

    if not match:
        continue

    timestamp = datetime.strptime(
        match.group(1), "%Y%m%d%H%M"
    )

    if not (
        datetime(2026, 11, 1)
        <= timestamp
        < datetime(2026, 11, 4)
    ):
        continue

    # One observation per 30-minute time slot
    slot = timestamp.replace(
        minute=(timestamp.minute // 30) * 30,
        second=0
    )

    if slot not in selected:
        selected[slot] = (timestamp, url)

frames = sorted(
    selected.values(),
    key=lambda item: item[0]
)

print("Selected observations:", len(frames))

# Download images
for timestamp, url in frames:

    filename = timestamp.strftime(
        "%Y%m%d%H%M"
    ) + ".gif"

    filepath = output_dir / filename

    if filepath.exists():
        continue

    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()

        if not r.content.startswith(b"GIF8"):
            print("Invalid GIF:", filename)
            continue

        filepath.write_bytes(r.content)

        print("Downloaded:", filename)

        time.sleep(0.3)

    except requests.RequestException as error:
        print("Download failed:", filename, error)

print("\nDownload process completed!")
print("Saved to:", output_dir)
