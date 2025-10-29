from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import pandas as pd
from pathlib import Path
import json
import os
import re
from logging_config import get_logger
from ..api_utils import uploaded_files, update_job_status

logger = get_logger(__name__)

router = APIRouter()

class CombinedRequest(BaseModel):
    custom_name: Optional[str] = None

@router.post("/generate-combined/{job_id}")
async def generate_combined_file(job_id: str, request: CombinedRequest = None):
    """Generate a combined file with product descriptions and translations."""
    try:
        logger.info(f"Starting combined file generation for job_id: {job_id}")
        
        if job_id not in uploaded_files:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job_data = uploaded_files[job_id]
        processed_files = job_data.get('processed_files', {})
        
        logger.info(f"Available processed files: {list(processed_files.keys())}")
        
        # Vérifier que les fichiers nécessaires existent
        if 'translation_main' not in processed_files:
            raise HTTPException(status_code=400, detail="Translation file not found. Please translate first.")
        
        if 'description_main' not in processed_files:
            raise HTTPException(status_code=400, detail="Description file not found. Please generate descriptions first.")
        
        translation_file = processed_files['translation_main']['path']
        description_file = processed_files['description_main']['path']
        
        logger.info(f"Loading translation file: {translation_file}")
        logger.info(f"Loading description file: {description_file}")
        
        # Vérifier que les fichiers existent physiquement
        if not os.path.exists(translation_file):
            raise HTTPException(status_code=404, detail=f"Translation file not found at {translation_file}")
        
        if not os.path.exists(description_file):
            raise HTTPException(status_code=404, detail=f"Description file not found at {description_file}")
        
        # Charger les DataFrames
        df_translation = pd.read_excel(translation_file)
        df_description = pd.read_excel(description_file)
        
        logger.info(f"Translation file columns: {list(df_translation.columns)}")
        logger.info(f"Description file columns: {list(df_description.columns)}")
        
        # Vérifier les colonnes nécessaires
        if 'code' not in df_translation.columns:
            raise HTTPException(status_code=400, detail="Translation file missing 'code' column")
        
        if 'sku' not in df_description.columns:
            raise HTTPException(status_code=400, detail="Description file missing 'sku' column")
        
        df_combined = df_translation.copy()
        
        # Identifier les colonnes ecommerce_description
        ecommerce_desc_columns = [col for col in df_combined.columns 
                                 if col.startswith('ecommerce_description-') and col.endswith('-ecommerce')]
        
        if not ecommerce_desc_columns:
            logger.warning("No ecommerce_description columns found, searching for alternatives...")
            # Chercher des colonnes similaires
            desc_columns = [col for col in df_combined.columns if 'description' in col.lower()]
            logger.info(f"Found description-related columns: {desc_columns}")
            raise HTTPException(status_code=400, detail=f"No ecommerce_description columns found. Available columns: {desc_columns}")

        logger.info(f"Found ecommerce description columns: {ecommerce_desc_columns}")
        
        # Compter les matches trouvés
        matches_found = 0
        
        # Pour chaque ligne de traduction
        for idx, row in df_combined.iterrows():
            sku = row['code']
            
            # Chercher la ligne correspondante dans le fichier de description
            desc_row = df_description[df_description['sku'] == sku]
            
            if desc_row.empty:
                logger.debug(f"No description found for SKU: {sku}")
                continue
            
            desc_row = desc_row.iloc[0]
            matches_found += 1
            
            # Pour chaque colonne ecommerce_description
            for col in ecommerce_desc_columns:
                # Extraire le code langue
                lang_code = col.replace('ecommerce_description-', '').replace('-ecommerce', '')
                
                # Chercher la colonne de description correspondante
                # Essayer plusieurs formats possibles
                possible_desc_cols = [
                    f'description_{lang_code}',
                    f'description-{lang_code}',
                    f'Description_{lang_code}',
                    f'Description-{lang_code}',
                ]
                
                desc_col = None
                for possible_col in possible_desc_cols:
                    if possible_col in desc_row.index:
                        desc_col = possible_col
                        break
                
                if desc_col and pd.notna(desc_row[desc_col]):
                    # Récupérer le contenu actuel
                    current_content = df_combined.at[idx, col]
                    if pd.isna(current_content):
                        current_content = ""
                    else:
                        current_content = str(current_content)
                    
                    # Ajouter la description générée
                    generated_desc = str(desc_row[desc_col])
                    
                    # Combiner
                    if current_content.strip():
                        combined_content = f"{generated_desc}\n\n{current_content}"
                    else:
                        combined_content = generated_desc
                    
                    df_combined.at[idx, col] = combined_content
                    logger.debug(f"Combined description for SKU {sku}, column {col}")
        
        logger.info(f"Found {matches_found} matching SKUs out of {len(df_combined)} translation rows")
        
        # Sauvegarder le fichier combiné
        output_dir = Path("data/outs")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Récupérer le nom personnalisé s'il existe
        custom_name = ""
        if request and request.custom_name:
            custom_name = request.custom_name.strip()
        elif job_data.get("custom_name"):
            custom_name = job_data.get("custom_name", "").strip()
        
        if custom_name:
            # Nettoyer le nom personnalisé
            clean_name = re.sub(r'[^\w\s-]', '', custom_name).strip()
            clean_name = re.sub(r'[-\s]+', '-', clean_name)
            combined_filename = f"combined-main-{clean_name}.xlsx"
        else:
            combined_filename = f"combined_main_{job_id}.xlsx"
            
        combined_file = output_dir / combined_filename
        
        df_combined.to_excel(combined_file, index=False)
        
        # Ajouter le fichier à la liste des fichiers traités avec la bonne structure
        processed_files['combined_main'] = {
            "path": str(combined_file),
            "filename": combined_filename,
            "type": "combined",
            "finalized": True,  # Marquer comme finalisé
        }
        
        # Créer le fichier .completed pour marquer la finalisation
        try:
            (output_dir / f"{combined_filename}.completed").touch()
            logger.info(f"Fichier .completed créé pour {combined_filename}")
        except Exception as e:
            logger.warning(f"Erreur création fichier .completed: {e}")
        
        logger.info(f"Combined file generated successfully: {combined_file}")
        
        return {
            "status": "success",
            "message": "Combined file generated successfully", 
            "file_key": "combined_main",
            "filename": combined_filename,
            "matches_found": matches_found
        }
        
    except HTTPException:
        raise
    except FileNotFoundError as e:
        logger.error(f"File not found error: {e}")
        raise HTTPException(status_code=404, detail=f"File not found: {str(e)}")
    except pd.errors.EmptyDataError as e:
        logger.error(f"Empty data error: {e}")
        raise HTTPException(status_code=400, detail="One of the Excel files is empty or corrupted")
    except Exception as e:
        logger.error(f"Unexpected error generating combined file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error generating combined file: {str(e)}")