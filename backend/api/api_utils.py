"""API utilities for file processing and background tasks."""

import os
from pathlib import Path
import re
import subprocess

from backend_run import main_async
from utils.run_path import RunPath
from utils.status_utils import job_status, update_job_status, update_status
from description.main_description import main_async as description_main_async
import yaml

uploaded_files = {}


async def run_main_script_with_progress(job_id: str, temp_config_path: str):
    """Run the main translation script with progress tracking and error handling"""

    update_job_status(job_id, "processing", 0, "Démarrage du traitement...")

    try:
        temp_config_abs = Path(temp_config_path).absolute()

        if not temp_config_abs.exists():
            raise FileNotFoundError(f"Config temporaire non trouvée: {temp_config_abs}")

        # Appeler directement la fonction async au lieu de subprocess
        success = await main_async(job_id, str(temp_config_abs))

        if success:
            update_job_status(
                job_id, "completed", 100, "Traitement terminé avec succès"
            )
            print(f"✅ Statut du job {job_id} = completed, fichiers prêts.")
            return True, "Traitement terminé avec succès"
        else:
            update_job_status(job_id, "error", 0, "Erreur durant le traitement")
            return False, "Erreur durant le traitement"

    except subprocess.TimeoutExpired:
        error_msg = "Timeout: Le traitement a pris trop de temps (>5min)"
        update_job_status(job_id, "error", 0, error_msg)
        return False, error_msg
    except Exception as e:
        error_msg = f"Erreur subprocess: {str(e)}"
        update_job_status(job_id, "error", 0, error_msg)
        return False, error_msg


async def translate_file_background(job_id: str):
    """Traitement en arrière-plan avec progress tracking."""
    file_info = uploaded_files[job_id]

    try:
        # Configuration
        update_job_status(job_id, "configuring", 0, "Configuration...")

        # Charger la config de base
        config_path = RunPath.get_path()
        print(f"📂 Chargement config de base: {config_path.absolute()}")

        with open(config_path, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        input_file_path = os.path.abspath(file_info["path"])

        outs_dir = Path("data/outs").absolute()
        outs_dir.mkdir(exist_ok=True)

        log_file_path = outs_dir / f"translation_log_{job_id}.xlsx"

        print(f"📁 Input file: {input_file_path}")
        print(f"📁 Input file exists: {Path(input_file_path).exists()}")

        # Récupérer le nom personnalisé s'il existe
        custom_name = file_info.get("custom_name", "")
        if custom_name:
            # Nettoyer le nom personnalisé (remplacer espaces par tirets, etc.)
            clean_name = re.sub(r'[^\w\s-]', '', custom_name).strip()
            clean_name = re.sub(r'[-\s]+', '-', clean_name)
            
            main_output_filename = f"translation-main-{clean_name}.xlsx"
            detailed_output_filename = f"translation-main-{clean_name}_detailed_results.xlsx"
        else:
            # Définir les chemins de sortie avec job_id
            main_output_filename = f"translation-main-{job_id}.xlsx"
            detailed_output_filename = f"translation-main-{job_id}_detailed_results.xlsx"

        main_output_path = outs_dir / main_output_filename
        detailed_output_path = outs_dir / detailed_output_filename

        config["files"]["input_file"] = str(input_file_path)
        config["files"]["log_file_suffix"] = str(log_file_path)

        config["files"]["output_main"] = str(main_output_path)
        config["files"]["output_detailed"] = str(detailed_output_path)


        temp_config_path = outs_dir / f"temp_run_{job_id}.yaml"
        temp_config_path = temp_config_path.absolute()

        with open(temp_config_path, "w", encoding="utf-8") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

        if not temp_config_path.exists():
            raise FileNotFoundError(
                f"Impossible de créer le fichier config: {temp_config_path}"
            )

        print(f"✅ Config temporaire créée avec succès")

        if not Path(input_file_path).exists():
            raise FileNotFoundError(f"Fichier d'entrée non trouvé: {input_file_path}")

        print("✅ Tous les fichiers sont prêts, lancement du traitement...")

        success, result = await run_main_script_with_progress(
            job_id, str(temp_config_path)
        )
        print(success, result)
        if success:
            # Récupérer le nom personnalisé pour les noms de fichiers de sortie
            custom_name = file_info.get("custom_name", "")
            if custom_name:
                clean_name = re.sub(r'[^\w\s-]', '', custom_name).strip()
                clean_name = re.sub(r'[-\s]+', '-', clean_name)
                
                main_output_filename = f"translation-main-{clean_name}.xlsx"
                detailed_output_filename = f"translation-main-{clean_name}_detailed_results.xlsx"
            else:
                main_output_filename = f"translation-main-{job_id}.xlsx"
                detailed_output_filename = (
                    f"translation-main-{job_id}_detailed_results.xlsx"
                )

            main_output_path = outs_dir / main_output_filename
            detailed_output_path = outs_dir / detailed_output_filename

            # Utilise des clés fixes
            if "processed_files" not in uploaded_files[job_id]:
                uploaded_files[job_id]["processed_files"] = {}

            uploaded_files[job_id]["processed_files"].update(
                {
                    "translation_main": {
                        "path": str(main_output_path),
                        "filename": main_output_filename,
                        "type": "translation",
                        "finalized": True,  # Marquer comme finalisé
                    },
                    "translation_detailed": {
                        "path": str(detailed_output_path),
                        "filename": detailed_output_filename,
                        "type": "translation",
                        "finalized": True,  # Marquer comme finalisé
                    },
                }
            )

            # Créer les fichiers .completed pour marquer la finalisation
            try:
                (outs_dir / f"{main_output_filename}.completed").touch()
                (outs_dir / f"{detailed_output_filename}.completed").touch()
                print(f"✅ Fichiers .completed créés pour {main_output_filename} et {detailed_output_filename}")
            except Exception as e:
                print(f"⚠️ Erreur création fichiers .completed: {e}")

            uploaded_files[job_id]["status"] = "processed"
            uploaded_files[job_id]["processing_log"] = result

            print(f"✅ Traduction terminée pour job {job_id}.")
            print(f"✅ Statut du job {job_id} mis à jour: completed")

        try:
            temp_config_path.unlink()
            print(f"🗑️ Config temporaire supprimée: {temp_config_path}")
        except Exception as cleanup_error:
            print(f"⚠️ Impossible de supprimer {temp_config_path}: {cleanup_error}")

    except Exception as e:
        error_msg = f"Erreur configuration: {str(e)}"
        print(f"❌ {error_msg}")
        import traceback

        traceback.print_exc()
        update_job_status(job_id, "error", 0, error_msg)


async def run_description_script_with_progress(
    job_id: str, temp_config_path: str, output_file_path: str
):
    """Run the description generation script with progress tracking and error handling"""

    update_job_status(job_id, "processing", 0, "Démarrage de la génération...")

    try:
        temp_config_abs = Path(temp_config_path).absolute()

        if not temp_config_abs.exists():
            raise FileNotFoundError(f"Config temporaire non trouvée: {temp_config_abs}")

        # Appeler directement la fonction async au lieu de subprocess
        success = await description_main_async(
            job_id=job_id,
            config_path=str(temp_config_abs),
            output_file_path=str(output_file_path),
        )

        # Vérifier le fichier de sortie
        if not Path(output_file_path).exists():
            error_msg = f"Fichier de sortie non généré: {output_file_path}"
            update_job_status(job_id, "error", 0, error_msg)
            return False, error_msg

        if success:
            update_job_status(
                job_id,
                "completed",
                100,
                "Génération de description terminée avec succès",
            )
            print(f"✅ Statut du job {job_id} = completed, fichiers prêts.")
            return True, "Génération de description terminée avec succès"
        else:
            update_job_status(job_id, "error", 0, "Erreur durant la génération")
            return False, "Erreur durant la génération"

    except Exception as e:
        error_msg = f"Erreur generation: {str(e)}"
        update_job_status(job_id, "error", 0, error_msg)
        return False, error_msg


async def process_generate_description_background(job_id: str):
    """Generate a description in the background with YAML configuration"""
    file_info = uploaded_files[job_id]
    try:
        update_job_status(job_id, "configuring", 0, "Configuration description...")

        config_path = Path(__file__).parent.parent / "config" / "description.yaml"

        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        input_file_path = os.path.abspath(file_info["path"])
        
        # Récupérer le nom personnalisé s'il existe
        custom_name = file_info.get("custom_name", "")
        if custom_name:
            # Nettoyer le nom personnalisé
            clean_name = re.sub(r'[^\w\s-]', '', custom_name).strip()
            clean_name = re.sub(r'[-\s]+', '-', clean_name)
            output_filename = f"description-main-{clean_name}.xlsx"
        else:
            output_filename = f"description-main-{job_id}.xlsx"

        outs_dir = Path("data/outs").absolute()
        outs_dir.mkdir(exist_ok=True)

        output_file_path = outs_dir / output_filename

        if not Path(input_file_path).exists():
            raise FileNotFoundError(f"Fichier d'entrée non trouvé: {input_file_path}")

        # Mettre à jour la config avec les chemins spécifiques au job
        config["input_excel"] = str(input_file_path)
        config["output_excel"] = str(output_file_path)

        # Ajouter des paramètres par défaut si pas présents
        if "images_dir" not in config:
            config["images_dir"] = "data/packshots"
        if "model" not in config:
            config["model"] = "gpt-4.1"
        if "backend" not in config:
            config["backend"] = "openai"

        # Créer un fichier YAML temporaire pour ce job
        outs_dir = Path("data/outs").absolute()
        outs_dir.mkdir(exist_ok=True)
        temp_config_path = outs_dir / f"temp_description_{job_id}.yaml"

        with open(temp_config_path, "w", encoding="utf-8") as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

        if not temp_config_path.exists():
            raise FileNotFoundError(
                f"Impossible de créer le fichier config: {temp_config_path}"
            )

        print(f"✅ Config temporaire description créée avec succès")

        print(
            "✅ Tous les fichiers sont prêts, lancement de la génération de description..."
        )

        # Appeler le script principal de génération de description avec le YAML
        success, result = await run_description_script_with_progress(
            job_id, str(temp_config_path), str(output_file_path)
        )

        print(success, result)
        if success:
            if "processed_files" not in uploaded_files[job_id]:
                uploaded_files[job_id]["processed_files"] = {}

            uploaded_files[job_id]["processed_files"].update(
                {
                    "description_main": {
                        "path": str(output_file_path),
                        "filename": output_filename,
                        "type": "description",
                        "finalized": True,  # Marquer comme finalisé
                    },
                }
            )

            # Créer le fichier .completed pour marquer la finalisation
            try:
                (outs_dir / f"{output_filename}.completed").touch()
                print(f"✅ Fichier .completed créé pour {output_filename}")
            except Exception as e:
                print(f"⚠️ Erreur création fichier .completed: {e}")

            uploaded_files[job_id]["status"] = "processed"
            uploaded_files[job_id]["processing_log"] = result
            print(f"✅ Génération de description terminée pour job {job_id}.")
            print(
                f"✅ Fichier principal existe: {Path(output_file_path).exists()} ({output_file_path})"
            )
            print(f"✅ Statut du job {job_id} mis à jour: completed")

        try:
            temp_config_path.unlink()
            print(f"🗑️ Config temporaire supprimée: {temp_config_path}")
        except Exception as cleanup_error:
            print(f"⚠️ Impossible de supprimer {temp_config_path}: {cleanup_error}")

    except Exception as e:
        error_msg = f"Erreur configuration description: {str(e)}"
        print(f"❌ {error_msg}")
        import traceback

        traceback.print_exc()
        update_job_status(job_id, "error", 0, error_msg)
