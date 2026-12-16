import kagglehub
import shutil
from pathlib import Path

# Descarrega o dataset diretamente do Kaggle
print("A descarregar o dataset do Kaggle...")
path = kagglehub.dataset_download("yamaerenay/spotify-dataset-19212020-600k-tracks")

source_path = Path(path) / "tracks.csv"
target_path = Path("data/spotify_dataset_full.csv")

# Garante que a pasta data existe
target_path.parent.mkdir(parents=True, exist_ok=True)

# Copia o tracks.csv para o destino esperado pelo projeto com o nome correto
if source_path.exists():
    shutil.copy(source_path, target_path)
    print("Dataset configurado com sucesso em data/spotify_dataset_full.csv")
else:
    print("Ficheiro tracks.csv não encontrado no diretório descarregado.")