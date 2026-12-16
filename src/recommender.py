import ast
import json
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "energy", "liveness", "tempo", "speechiness",
    "acousticness", "instrumentalness", "danceability",
    "loudness", "valence"
]

FEATURE_WEIGHTS = {
    "energy": 1.6,
    "danceability": 1.5,
    "valence": 1.4,
    "acousticness": 1.4,
    "instrumentalness": 2.2,
    "loudness": 1.0,
    "tempo": 1.0,
    "speechiness": 0.8,
    "liveness": 0.5
}

DISPLAY_NAMES = {
    "energy": "Energia",
    "liveness": "Ao vivo",
    "tempo": "Tempo",
    "speechiness": "Fala",
    "acousticness": "Acústica",
    "instrumentalness": "Instrumental",
    "danceability": "Dançabilidade",
    "loudness": "Volume",
    "valence": "Positividade",
}

CLASSICAL_KEYWORDS = [
    "orchestra", "philharmonic", "symphony", "ensemble", "choir",
    "chopin", "mozart", "beethoven", "bach", "vivaldi", "tchaikovsky",
    "brahms", "schubert", "liszt", "handel", "haydn", "debussy",
    "verdi", "puccini", "wagner", "strauss", "prokofiev", "stravinsky",
    "orchestre", "kammerorchester", "quartet"
]


def is_classical(name):
    name_lower = str(name).lower()
    return any(kw in name_lower for kw in CLASSICAL_KEYWORDS)


def clean_artist_name(val):
    if pd.isna(val):
        return "Artista Desconhecido"
    s = str(val).strip()
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list) and len(parsed) > 0:
                return ", ".join([str(x) for x in parsed])
        except Exception:
            pass
        s = s.replace("[", "").replace("]", "").replace("'", "").replace('"', "")
    return s


def load_data(path="data/spotify_dataset_full.csv"):
    df = pd.read_csv(path)
    required = ["name", "artists", *FEATURES]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"As seguintes colunas obrigatórias estão em falta no dataset: {missing}")

    df = df.copy()
    df["artists"] = df["artists"].apply(clean_artist_name)

    for c in FEATURES:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df = df.dropna(subset=FEATURES + ["name", "artists"])
    df["name"] = df["name"].astype(str)
    return df.drop_duplicates(subset=["name", "artists"]).reset_index(drop=True)


class MusicRecommender:
    def __init__(self, df, n_clusters=12):
        self.df = df.copy()
        self.scaler = StandardScaler()

        X_scaled = self.scaler.fit_transform(self.df[FEATURES])
        weights = np.array([FEATURE_WEIGHTS.get(f, 1.0) for f in FEATURES])
        self.X_tracks = X_scaled * weights

        self.nn_tracks = NearestNeighbors(n_neighbors=150, metric="cosine", algorithm="brute")
        self.nn_tracks.fit(self.X_tracks)

        self.artist_df = self.df.groupby("artists", as_index=False)[FEATURES].mean()
        artist_counts = self.df.groupby("artists")["name"].count().reset_index(name="track_count")
        self.artist_df = self.artist_df.merge(artist_counts, on="artists", how="left")

        X_artists_scaled = self.scaler.transform(self.artist_df[FEATURES])
        self.X_artists = X_artists_scaled * weights

        self.nn_artists = NearestNeighbors(n_neighbors=120, metric="cosine", algorithm="brute")
        self.nn_artists.fit(self.X_artists)

        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.df["cluster"] = self.kmeans.fit_predict(self.X_tracks)

    def get_artist_genre_label(self, row):
        energy = row["energy"]
        acoustic = row["acousticness"]
        instrumental = row["instrumentalness"]
        dance = row["danceability"]

        if instrumental > 0.5:
            return "Instrumental & Orquestral"
        elif acoustic > 0.65 and energy < 0.4:
            return "Balada & Acústico Tradicional"
        elif dance > 0.65 and energy > 0.6:
            return "Dance & Club Electronic"
        elif energy > 0.7:
            return "High Energy & Upbeat"
        elif acoustic > 0.4:
            return "Pop Clássico & Vocal"
        else:
            return "Contemporary & Mainstream"

    def recommend_tracks(self, index, n=8, same_cluster=False):
        k_search = min(len(self.df), 600) if same_cluster else max(n * 5, 40)
        distances, indices = self.nn_tracks.kneighbors([self.X_tracks[index]], n_neighbors=k_search)

        neigh_indices = indices[0]
        neigh_distances = distances[0]

        valid_mask = neigh_indices != index
        neigh_indices = neigh_indices[valid_mask]
        neigh_distances = neigh_distances[valid_mask]

        if same_cluster and "cluster" in self.df.columns:
            target_cluster = self.df.loc[index, "cluster"]
            cluster_mask = self.df.iloc[neigh_indices]["cluster"].to_numpy() == target_cluster
            neigh_indices = neigh_indices[cluster_mask]
            neigh_distances = neigh_distances[cluster_mask]

        ref_tempo = self.df.loc[index, "tempo"]
        scored = []
        for idx, dist in zip(neigh_indices, neigh_distances):
            cand_tempo = self.df.loc[idx, "tempo"]
            tempo_diff = abs(cand_tempo - ref_tempo)
            tempo_penalty = (
                0.05 * (tempo_diff / ref_tempo)
                if ref_tempo > 0 and tempo_diff > (ref_tempo * 0.35)
                else 0.0
            )
            final_score = max(0.0, (1.0 - dist) - tempo_penalty)
            scored.append((idx, float(dist), float(final_score)))

        scored.sort(key=lambda x: x[2], reverse=True)
        top = scored[:n]

        result = self.df.iloc[[item[0] for item in top]].copy()
        result["cosine_distance"] = [round(item[1], 2) for item in top]
        result["similarity"] = [item[2] for item in top]
        result["similarity_percent"] = (result["similarity"] * 100).clip(40.0, 99.5).round(1)
        return result

    def recommend_artists(self, index, n=8):
        distances, indices = self.nn_artists.kneighbors([self.X_artists[index]], n_neighbors=60)
        neigh_indices = indices[0][1:]
        neigh_distances = distances[0][1:]

        ref_name = self.artist_df.loc[index, "artists"]
        ref_is_class = is_classical(ref_name)

        scored = []
        for idx, dist in zip(neigh_indices, neigh_distances):
            cand_name = self.artist_df.loc[idx, "artists"]
            cand_is_class = is_classical(cand_name)

            penalty = 0.4 if ref_is_class != cand_is_class else 0.0
            raw_similarity = max(0.0, 1.0 - dist)
            final_score = max(0.1, raw_similarity - penalty)
            scored.append((idx, float(dist), float(final_score)))

        scored.sort(key=lambda x: x[2], reverse=True)
        top = scored[:n]

        best_indices = [item[0] for item in top]
        best_distances = [item[1] for item in top]
        best_scores = [item[2] for item in top]

        result = self.artist_df.iloc[best_indices].copy()
        result["cosine_distance"] = [round(d, 2) for d in best_distances]

        scores_arr = np.array(best_scores)
        if len(scores_arr) > 0 and scores_arr.max() > scores_arr.min():
            normalized = 0.70 + (0.28 * (scores_arr - scores_arr.min()) / (scores_arr.max() - scores_arr.min()))
        else:
            normalized = np.full_like(scores_arr, 0.85)

        result["similarity_percent"] = (normalized * 100).round(1)
        return result

    def generate_playlist(self, mode, ref_index, n_tracks=12, same_cluster=False):
        if mode == "Música":
            recs = self.recommend_tracks(ref_index, n=n_tracks, same_cluster=same_cluster)
            seed_row = self.df.loc[ref_index]
            playlist_title = f"SongSpot — {seed_row['name']} ({seed_row['artists']})"
            seed_info = {
                "tipo": "Música",
                "referencia": seed_row["name"],
                "artista": seed_row["artists"],
                "cluster": int(seed_row["cluster"]) if "cluster" in self.df.columns else None,
            }
            tracks_df = recs.copy()
        else:
            artist_row = self.artist_df.loc[ref_index]
            artist_name = artist_row["artists"]
            playlist_title = f"SongSpot — Sessão {artist_name}"
            seed_info = {
                "tipo": "Artista",
                "referencia": artist_name,
                "perfil_sonoro": self.get_artist_genre_label(artist_row),
            }

            artist_tracks = self.df[self.df["artists"].str.contains(artist_name, case=False, na=False)].copy()
            similar_artists = self.recommend_artists(ref_index, n=5)

            collected_indices = []
            for idx, _ in artist_tracks.head(max(2, n_tracks // 3)).iterrows():
                collected_indices.append((idx, 0.05, 0.96))

            for _, s_art in similar_artists.iterrows():
                art_matches = self.df[self.df["artists"] == s_art["artists"]]
                for idx, _ in art_matches.head(3).iterrows():
                    if idx not in [x[0] for x in collected_indices]:
                        collected_indices.append((
                            idx,
                            float(s_art["cosine_distance"]),
                            float(s_art["similarity_percent"]) / 100.0,
                        ))

            artist_vec = self.X_artists[ref_index]
            distances, indices = self.nn_tracks.kneighbors([artist_vec], n_neighbors=max(n_tracks * 4, 40))
            for idx, dist in zip(indices[0], distances[0]):
                if len(collected_indices) >= n_tracks:
                    break
                if idx not in [x[0] for x in collected_indices]:
                    sim_val = max(0.4, 1.0 - float(dist))
                    collected_indices.append((idx, float(dist), sim_val))

            collected_indices = collected_indices[:n_tracks]
            tracks_df = self.df.iloc[[x[0] for x in collected_indices]].copy()
            tracks_df["cosine_distance"] = [round(x[1], 2) for x in collected_indices]
            tracks_df["similarity_percent"] = [round(max(40.0, min(99.5, x[2] * 100)), 1) for x in collected_indices]

        tracks_df = tracks_df.reset_index(drop=True)
        tracks_df.insert(0, "posicao", range(1, len(tracks_df) + 1))

        txt_lines = [
            playlist_title,
            f"Base: {seed_info['referencia']} ({seed_info['tipo']})",
            "-" * 45,
        ]
        for _, row in tracks_df.iterrows():
            txt_lines.append(
                f"{int(row['posicao']):02d}. {row['name']} — {row['artists']} "
                f"(Match: {row['similarity_percent']}% | Distância: {row['cosine_distance']})"
            )
        txt_content = "\n".join(txt_lines)

        export_cols = [
            c for c in [
                "posicao", "name", "artists", "similarity_percent",
                "cosine_distance", "cluster", "energy", "danceability", "valence", "tempo"
            ] if c in tracks_df.columns
        ]
        csv_content = tracks_df[export_cols].to_csv(index=False)

        json_payload = {
            "playlist_nome": playlist_title,
            "origem": seed_info,
            "total_faixas": int(len(tracks_df)),
            "faixas": [
                {
                    "posicao": int(r["posicao"]),
                    "musica": r["name"],
                    "artista": r["artists"],
                    "similaridade_percent": float(r["similarity_percent"]),
                    "distancia_cosseno": float(r["cosine_distance"]),
                    "cluster": int(r["cluster"]) if "cluster" in tracks_df.columns and pd.notna(r["cluster"]) else None,
                    "atributos": {
                        "energy": round(float(r["energy"]), 3),
                        "danceability": round(float(r["danceability"]), 3),
                        "valence": round(float(r["valence"]), 3),
                        "tempo": round(float(r["tempo"]), 1),
                    },
                }
                for _, r in tracks_df.iterrows()
            ],
        }
        json_content = json.dumps(json_payload, ensure_ascii=False, indent=2)

        return {
            "title": playlist_title,
            "df": tracks_df,
            "txt": txt_content,
            "csv": csv_content,
            "json": json_content,
        }

    def search_tracks(self, query, limit=30):
        q = query.strip().lower()
        if not q:
            return self.df.head(limit)
        mask = (
            self.df["name"].str.lower().str.contains(q, na=False)
            | self.df["artists"].str.lower().str.contains(q, na=False)
        )
        return self.df[mask].head(limit)

    def search_artists(self, query, limit=30):
        q = query.strip().lower()
        if not q:
            return self.artist_df.head(limit)
        mask = self.artist_df["artists"].str.lower().str.contains(q, na=False)
        return self.artist_df[mask].head(limit)

    def search(self, query, limit=30):
        return self.search_tracks(query, limit)

    def cluster_summary(self):
        return self.df.groupby("cluster")[FEATURES].mean().round(3)

    def cluster_names(self):
        summary = self.cluster_summary()
        names = {}
        for cluster, row in summary.iterrows():
            if row["energy"] > 0.75 and row["danceability"] > 0.60:
                label = "High Energy & Club Groove"
            elif row["acousticness"] > 0.50:
                label = "Acoustic & Organic Space"
            elif row["instrumentalness"] > 0.40:
                label = "Instrumental Soundscape"
            elif row["valence"] < 0.30:
                label = "Moody & Melancholic"
            elif row["valence"] > 0.72:
                label = "Uplifting & Bright"
            else:
                label = "Balanced & Mellow"
            names[cluster] = label
        return names