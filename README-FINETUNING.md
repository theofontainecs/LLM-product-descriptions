# 🤖 Méthodologie de Fine-tuning - Plateforme de Traduction AMI

## Vue d'ensemble

Ce document décrit la méthodologie de fine-tuning utilisée dans la plateforme de traduction AMI, qui exploite les techniques **LoRA (Low-Rank Adaptation)** et **QLoRA (Quantized LoRA)** pour créer des modèles de traduction efficaces et spécialisés basés sur BLOOMZ-7B1-MT.

## 📋 Table des Matières

- [Mise en Place Rapide](#mise-en-place-rapide)
- [Exigences Matérielles](#exigences-matérielles)
- [Déploiement](#déploiement)
- [Architecture du Modèle](#architecture-du-modèle)
- [Méthodologie de Fine-tuning](#méthodologie-de-fine-tuning)
- [Résultats et Performance](#résultats-et-performance)
- [Intégration dans le Code](#intégration-dans-le-code)

---

## 🚀 Mise en Place Rapide

### Comment passer de la solution actuelle au fine-tuning

La configuration du modèle fine-tuné est définie dans le fichier `backend/config/llm_api_settings.yaml`. Voici la configuration actuelle:

```yaml
# Fichier: backend/config/llm_api_settings.yaml
finetuned_model:
  base_model: "bigscience/bloomz-7b1-mt"
  adapter_path: "finetuning/qlora_bloomz_r_16_other_products/checkpoint-50480" # Chemin vers le modèle fine-tuné
  torch_dtype: "bfloat16" 
  device: "auto" # Assigner automatiquement le GPU disponible
  use_4bit_quantization: true # Quantification activée pour réduire l'usage mémoire
  max_new_tokens: 200 # Nombre maximum de tokens à générer
  num_beams: 4 

  # Langues qui doivent utiliser le modèle fine-tuné
  supported_languages: ["korean", "japanese", "german"] # Si vide, aucune langue n'utilisera le modèle fine-tuné
```

Pour activer le fine-tuning pour des langues spécifiques, ajoutez-les dans `supported_languages`:

```yaml
# Exemple : Activer pour allemand, japonais, coréen
supported_languages: ["german", "japanese", "korean"]

# Exemple : Activer pour toutes les langues supportées
supported_languages: ["german", "japanese", "korean", "italian", "spanish"]

# Exemple : Désactiver le fine-tuning (utiliser l'API externe)
supported_languages: []
```

#### Étape 3: Vérification de l'installation
Assurez-vous que les dépendances requises sont installées:
```bash
# Ce package est nécessaire pour le fine-tuning et l'inférence avec quantification
uv add bitsandbytes
```
La première fois que vous exécutez le code, il téléchargera automatiquement le modèle fine-tuné depuis Hugging Face. Assurez-vous d'avoir renseigné votre token Hugging Face dans le fichier `finetuning/inference.py` ligne 11.

## 💻 Exigences Matérielles

### Minimum requis pour l'inférence
- **GPU**: 1x A100 80GB (minimum absolu)
- **CPU**: 4+ cœurs (l'inférence est principalement GPU-bound)
- **RAM**: 32GB+ mémoire système
- **Stockage**: 10GB+ SSD pour les poids du modèle

### Options d'entraînement
- **Minimum**: 1x A100 80GB
- **Stockage**: 20GB+ pour les données d'entraînement et checkpoints

---

## 🚀 Déploiement

### Options de Fournisseurs GPU Cloud

#### 1. **OVHcloud (Solution Française)**
- **Configuration**: 1x A100 80GB, 32 vCPUs, 192GB RAM
- **Coût**: ~2.80€/heure
- **Avantages**: Souveraineté européenne, conformité RGPD

#### 2. **RunPod (Recommandé pour le coût)**
- **Configuration**: 1x A100 80GB, 16 vCPUs, 64GB RAM
- **Coût**: ~1.20-1.89€/heure
- **Avantages**: Prix compétitifs, instances spot disponibles

#### 3. **Google Cloud Platform (Entreprise)**
- **Configuration**: a2-ultragpu-1g (1x A100 80GB)
- **Coût**: ~3.67€/heure
- **Avantages**: Infrastructure globale, intégration GCP


## 🏗️ Architecture du Modèle

### Sélection du Modèle de Base

#### BLOOMZ-7B1-MT (Modèle Sélectionné)
- **Modèle**: `bigscience/bloomz-7b1-mt` (7.1 milliards de paramètres)
- **Type**: Modèle de langage causal multilingue
- **Spécialisation**: Traduction et tâches multilingues
- **Précision**: bfloat16 pour des performances optimales
- **Licence**: Apache 2.0 (usage commercial autorisé)
- **Développeur**: BigScience - Projet de recherche collaboratif impliquant plus de 1 000 chercheurs de 70+ pays
- **Caractéristiques clés**: 
  - Entraîné sur 46 langues naturelles et 13 langages de programmation
  - Optimisé pour la généralisation inter-linguistique
  - Performances solides sur les tâches de traduction et compréhension multilingue
  - Comportement stable lors du fine-tuning avec LoRA/QLoRA
  - **Open source** avec licence permissive permettant l'usage commercial et la modification

#### À propos de BigScience
BigScience est un atelier de recherche collaboratif axé sur l'étude des grands modèles de langage. C'est l'un des plus grands projets de recherche collaboratifs en IA, rassemblant des chercheurs du monde académique et industriel. Le projet vise à démocratiser l'accès aux grands modèles de langage et promouvoir la science ouverte en recherche IA.

#### Modèle initialement testé : Mistral 7B

Nous avons d'abord expérimenté avec **Mistral 7B** mais avons rencontré des problèmes significatifs : **l'oubli catastrophique** - un phénomène où le modèle perd sa capacité à générer du texte cohérent après fine-tuning :

**Problèmes observés :**
- **Échec complet de génération** : Le modèle ne produisait aucune sortie
- **Répétition de caractères** : Le modèle répétait le même caractère indéfiniment (ex: "ckckckck...")

**Pourquoi BLOOMZ-7B1-MT a réussi :**
- **Fondation multilingue** : Pré-entraîné sur diverses langues dès le départ
- **Fine-tuning stable** : Conçu pour maintenir les performances dans toutes les langues lors de l'adaptation
- **Optimisation pour la traduction** : Spécifiquement entraîné pour les tâches inter-linguistiques
- **Architecture robuste** : Plus résistant à l'oubli catastrophique lors du fine-tuning

### Approche de Fine-tuning
La plateforme utilise le **Fine-tuning Efficace en Paramètres (PEFT)** avec LoRA/QLoRA pour adapter le modèle de base BLOOMZ pour des tâches de traduction spécifiques tout en maintenant l'efficacité et la stabilité.

---

## 🔧 Méthodologie de Fine-tuning

### LoRA (Low-Rank Adaptation)
LoRA réduit le nombre de paramètres entraînables en apprenant des matrices de décomposition de rang faible pour les poids d'attention.

**Meilleurs hyperparamètres trouvés :**
- **Rang (r)** : 16 - Équilibre entre capacité du modèle et efficacité
- **Alpha** : 32 - Facteur d'échelle pour les poids LoRA
- **Modules cibles** : Toutes les couches linéaires du transformateur (détectées automatiquement)
- **Dropout** : 0.1 - Régularisation pour éviter le surapprentissage
- **Biais** : "all" - Inclure les termes de biais dans l'adaptation

### QLoRA (Quantized LoRA)
QLoRA combine LoRA avec une quantification 4-bit pour réduire davantage les exigences mémoire.

**Configuration de quantification :**
- **Précision** : 4-bit NormalFloat (NF4)
- **Double quantification** : Activée pour des économies mémoire supplémentaires
- **Type de calcul** : bfloat16 pour un entraînement stable

### Configuration d'Entraînement

```python
# Configuration LoRA
peft_config = LoraConfig(
    r=16,                      # Rang
    lora_alpha=32,            # Facteur d'échelle
    target_modules=["dense_h_to_4h", "query_key_value", "dense_4h_to_h", "dense"],  # Toutes les couches linéaires
    lora_dropout=0.1,         # Taux de dropout
    bias="all",               # Inclure les biais
    task_type="CAUSAL_LM"     # Type de tâche
)

# Arguments d'entraînement
training_args = TrainingArguments(
    output_dir="./qlora_bloomz_r_16",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    num_train_epochs=4,
    bf16=True,               
    weight_decay=0.1,
    logging_steps=50,
    save_strategy="epoch",
    report_to="wandb"         # Suivi d'expériences
)
```

### Approches d'Entraînement

Nous avons exploré deux stratégies principales pour le fine-tuning :

1. **Fine-tuning Ciblé sur 3 Langues**  
    - Ciblé sur l'allemand, le japonais et le coréen, exploitant les plus grands jeux de données disponibles
    - Vise à maximiser la qualité de traduction là où les données sont les plus abondantes

2. **Fine-tuning Général sur Toutes les Langues**  
    - Inclut l'allemand, le japonais, le coréen, l'espagnol et l'italien
    - Évalue si un modèle multilingue plus large peut atteindre de bonnes performances sur plus de langues

Les jeux de données d'entraînement et d'évaluation se trouvent dans le répertoire `backend/finetuning/datasets`.

---

## 📈 Résultats et Performance

### Performance des Modèles

Nous avons évalué nos modèles fine-tunés par rapport aux appels API de référence en utilisant deux métriques de traduction standard : **ChrF** (F-score au niveau des caractères) et **BLEU** (évaluation bilingue sous-étude). Les résultats démontrent des améliorations significatives sur la plupart des langues.

### Configurations de Modèles Testées

1. **Appels API (référence)** : Appels de service API externe utilisant de gros LLM sur serveurs distants
2. **LoRA 3 langues** : Fine-tuning LoRA sur les données allemand, japonais et coréen uniquement
3. **LoRA toutes langues** : Fine-tuning LoRA sur les 5 langues (allemand, japonais, coréen, italien, espagnol)
4. **QLoRA 3 langues 4-bit** : Fine-tuning LoRA quantifié (4-bit) sur les données allemand, japonais et coréen uniquement

#### Scores ChrF (Plus élevé = Meilleur)

| Configuration du Modèle | KR | JP | DE | IT | SP | TOT |
|-------------------|----|----|----|----|----|----|
| Appels API (référence) | 80.8 | 84.2 | 82.8 | 75.0 | 86.7 | 81.9 |
| LoRA 3 langues | **87.68** | **93.29** | 94.49 | 51.49* | 32.85* | **91.8** |
| LoRA toutes langues | 86.9 | 93.5 | **95.0** | **75.7** | **88.7** | 88.0 |
| QLoRA 3 langues 4-bit | 87.32 | 92.93 | 94.85 | 31.14 | 43.73 | 91.7 |

#### Scores BLEU (Plus élevé = Meilleur)

| Configuration du Modèle | KR | JP | DE | IT | SP | TOT |
|-------------------|----|----|----|----|----|----|
| Appels API (référence) | 70.4 | 39.3 | 68.9 | 64.0 | 72.5 | 63.0 |
| LoRA 3 langues | 80.4 | 53.4 | 81.5 | 14.68* | 27.51* | 71.38 |
| LoRA toutes langues | 80.4 | 53.4 | **90.0** | **65.3** | **78.7** | 73.6 |
| QLoRA 3 langues 4-bit | **80.96** | **54.47** | 89.98 | 10.73 | 18.10 | **75.1** |

*\*Note : Les valeurs marquées d'un astérisque indiquent que le modèle n'a pas été entraîné sur ces langues et les résultats ne sont pas inclus dans le calcul du score total.*

### Conclusions

Compte tenu des résultats, nous pouvons tirer les conclusions suivantes :

- **LoRA 3 langues** est le meilleur modèle pour le coréen, le japonais et l'allemand. Une solution hybride qui combine un modèle fine-tuné sur 3 langues avec des appels API de référence pour l'italien et l'espagnol pourrait être une solution viable actuellement. Si plus de données sont disponibles pour l'italien et l'espagnol, il vaudrait la peine d'envisager un fine-tuning LoRA complet sur toutes les langues.

- **LoRA toutes langues** est un peu meilleur sur l'espagnol et l'italien mais pourrait être plus difficile à améliorer davantage car il n'y a pas de glossaire en place pour le fine-tuning. Néanmoins, si le déploiement pour l'inférence de ce modèle peut être réalisé, avoir tous les processus de traduction passer par ce modèle serait la meilleure solution.

### Résultats d'Entraînement

Les résultats d'évaluation des modèles sont stockés dans des fichiers Excel dans le répertoire `backend/finetuning/results_on_eval_data` :
- `translation_results_all_lg.xlsx` - Métriques de performance LoRA sur toutes les langues
- `translation_results_q_lora_3lg.xlsx` - Métriques de performance QLoRA spécifiques sur 3 langues
- `translation_results_3lg.xlsx` - Métriques de performance LoRA sur 3 langues

---

## 🔗 Intégration dans le Code

### Chargement du Modèle
Le modèle fine-tuné est intégré via le fichier `backend/finetuning/inference.py` :

```python
# Fichier: backend/finetuning/inference.py
class FTBloomInference:
    def __init__(self, adapter_path=None):
        # Charger le modèle de base avec quantification
        self.base_model = AutoModelForCausalLM.from_pretrained(
            base_model_name,
            quantization_config=quantization_config,
            torch_dtype=torch.bfloat16
        )
        
        # Charger l'adaptateur LoRA
        self.model = PeftModel.from_pretrained(
            self.base_model, 
            adapter_path
        )
```

### Gestion de Configuration
Les paramètres du modèle sont gérés via la configuration YAML présentée plus haut dans la section [Mise en Place Rapide](#mise-en-place-rapide).

### Intégration API
Le modèle fine-tuné est intégré de manière transparente dans le backend FastAPI et peut être sélectionné via l'interface de configuration.

---

### Licence et Usage Commercial

Le modèle BLOOMZ-7B1-MT est distribué sous  la license. **BigScience RAIL**, disponible dans ce repository ou sur Hugging Face. Cette licence permet un usage commercial, mais impose des restrictions sur les applications sensibles.

🔗 **Plus d'informations** : Consultez la [licence complète](https://huggingface.co/spaces/bigscience/license) sur Hugging Face.

---

*Pour le support technique ou des questions sur le fine-tuning, veuillez vous référer à la documentation technique ou contacter l'équipe de développement.*




