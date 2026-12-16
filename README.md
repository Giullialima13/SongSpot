# SongSpot

**SongSpot** is an open-source, explainable music recommendation system and playlist generator built with Python and Streamlit. Instead of relying on collaborative filtering or popularity bias, it recommends tracks and artists using quantitative acoustic descriptors, unsupervised clustering, and cosine similarity.

---

## Features

* **Acoustic Content-Based Engine:** Uses 9 audio descriptors (*energy*, *liveness*, *tempo*, *speechiness*, *acousticness*, *instrumentalness*, *danceability*, *loudness*, and *valence*) standardized via `StandardScaler` and scaled by perceptual feature weights.
* **Unsupervised Sonic Clustering (`K-Means`):** Groups tracks into `K = 12` sonic clusters, with an optional filter to restrict results to the same cluster as the seed track.
* **Cosine Nearest Neighbors (`NearestNeighbors`):** Finds acoustically similar tracks and artists in a normalized multi-dimensional feature space.
* **Domain Heuristics:**
  * Penalizes large tempo (`BPM`) discrepancies (>35% difference) to avoid jarring rhythm jumps.
  * Applies lexical/domain checks (`is_classical`) to reduce mismatches between vocal pop/ballad artists and classical/orchestral composers.
* **Playlist Generation & Export:** Generates playlists from a seed track or artist and exports them directly in **JSON**, **CSV**, and **TXT** formats.
* **Interactive Web UI:** Single-page Streamlit interface with anchor navigation, light/dark theme support, hover animations, and responsive layout adjustments.

---

## Project Structure

```text
songspot/
├── app.py               # Interactive Streamlit web application
├── download_data.py     # Dataset acquisition script via kagglehub
├── src/
│   └── recommender.py   # Data preprocessing, clustering, similarity & playlist engine
├── requirements.txt     # Python dependencies
├── .gitignore
└── README.md
```

---

## Dataset

SongSpot uses the public **Spotify Dataset 1921–2020, 600k+ Tracks** available on Kaggle. The dataset itself is not committed to this repository; `download_data.py` automates downloading and placing it locally.

---

## Getting Started

### 1. Clone the repository

```bash
git clone [https://github.com/YOUR-USERNAME/songspot.git](https://github.com/YOUR-USERNAME/songspot.git)
cd songspot
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Download the dataset

```bash
python download_data.py
```

*(Make sure your Kaggle credentials/environment are configured as required by `kagglehub`.)*

### 4. Run the application

```bash
streamlit run app.py
```

---

## Academic Context

This project was developed as part of the **Artificial Intelligence** course at **ISLA-Gaia** (Instituto Politécnico de Gestão e Tecnologia), structured around the **CRISP-DM** methodology.

---

## License

This codebase is released under the **MIT License** (see the `LICENSE` file for details). Audio metadata and dataset terms remain subject to the original Kaggle dataset source.