import time
from pathlib import Path

OUTS_DIR = Path("/app/data/outs")  # Chemin absolu dans le conteneur
MAX_AGE_SECONDS = 86400  # 24 heures


def cleanup_outs():
    now = time.time()
    if not OUTS_DIR.exists():
        print(f"Le dossier {OUTS_DIR} n'existe pas.")
        return

    deleted = 0
    for file in OUTS_DIR.iterdir():
        if file.is_file():
            age = now - file.stat().st_mtime
            if age > MAX_AGE_SECONDS:
                print(f"Suppression de {file} (âge : {age / 60:.1f} min)")
                try:
                    file.unlink()
                    deleted += 1
                except Exception as e:
                    print(f"Erreur suppression {file}: {e}")
    print(f"{deleted} fichiers supprimés.")


if __name__ == "__main__":
    cleanup_outs()
