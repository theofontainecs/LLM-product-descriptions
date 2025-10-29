# 🔧 README Technique - Plateforme AMI

## Sommaire

- [Stack technique & Structure du projet](#stack-technique--structure-du-projet)
- [Architecture du code](#architecture-du-code)
- [Configuration YAML](#configuration-yaml)
- [Installation & Déploiement](#installation--déploiement)
- [API](#api)
- [Sécurité](#sécurité)
- [Optimisations & Performance](#optimisations--performance)
- [Troubleshooting](#troubleshooting)

---

## Stack technique & Structure du projet

### Stack technique
- **Backend** : Python 3.12, FastAPI, Async/Await
- **Frontend** : React 18, TypeScript, Vite
- **LLM** : OpenAI GPT, OpenRouter (via LiteLLM)
- **Containerisation** : Docker, Docker Compose
- **Auth** : JWT tokens
- **Data** : Excel processing (pandas), JSON configs

### Structure du projet
```
s2025-p3-ami/
├── backend/
│   ├── api/                    # FastAPI routes et auth
│   ├── description/            # Génération descriptions + context management
│   ├── excel_handler/          # Processing Excel files
│   ├── llm_calls/             # LLM clients + retry logic
│   ├── metrics/               # LLM judge pour évaluation
│   ├── utils/                 # Utilities + config managers
│   ├── config/                # YAML prompts + templates
│   └── Dockerfile.backend
├── frontend/
│   ├── src/
│   │   ├── app/               # Pages React
│   │   ├── components/        # UI components
│   │   ├── contexts/          # React contexts (Auth, Jobs)
│   │   ├── hooks/             # Custom hooks
│   │   └── lib/               # API calls + utils
│   └── Dockerfile.frontend
├── docker-compose.yml
└── .env
```

---

## Architecture du code
- `backend/` : Code source backend (FastAPI)
- `frontend/` : Code source frontend (React)
- `docker-compose.yml` : Configuration des services Docker
- `.env` : Variables d'environnement

### Backend
- `api/` : Routes et logique d'authentification
- `description/` : Génération de descriptions de produits
- `excel_handler/` : Traitement des fichiers Excel
- `llm_calls/` : Appels aux modèles LLM
- `metrics/` : Évaluation des traductions
- `utils/` : Fonctions utilitaires
- `config/` : Fichiers de configuration YAML

### Frontend
- `app/` : Composants principaux de l'application
- `components/` : Composants réutilisables (UI)
- `contexts/` : Contextes React pour l'état global
- `hooks/` : Hooks personnalisés pour la logique réutilisable
- `lib/` : Bibliothèque de fonctions et appels API

---

## Configuration YAML

### Fichiers principaux

- `backend/config/run.yaml` : Paramètres du traitement de traduction
- `backend/config/description.yaml` : Paramètres de génération de description
- `backend/config/llm_api_settings.yaml` : Paramètres des requêtes API LLM
#### Exemple `run.yaml`
```yaml
files:
  input_file: "data/evaluation.xlsx"
  output_main: "data/outs/translations_main.xlsx"
  output_detailed: "data/outs/translations_detailed.xlsx"
processing:
  limit_products: 1  # Traite les n premières lignes produits du fichier, assigner à null pour tout traiter
  retranslate_existing: true  # Retraduit les cellules déjà traduites, dans la pratique, il est conseillé de laisser à false
batch_size: 100      # Taille des batchs pour les requêtes LLM
```

#### Exemple `description.yaml`
```yaml
input_excel: data/raw/evaluation.xlsx
images_dir: data/packshots
output_excel: data/processed/text_images4_1.xlsx
max_products: 10
max_concurrent_requests: 6
backend: openai  # ou "openrouter"
model: gpt-4.1
```

### Personnalisation
- Modifiez les chemins de fichiers pour adapter à vos données
- Ajustez `limit_products`, `batch_size`, `max_concurrent_requests` pour optimiser la performance
- Changez le modèle LLM (`model: gpt-4.1` ou autre) selon vos besoins
- Les fichiers YAML sont rechargés à chaque job, donc modifiables à chaud

---

## Installation et déploiement

### Prérequis
- Docker & Docker Compose
- Clés API : OpenAI, OpenRouter
- Node.js 18+ (pour dev local)
- Python 3.12+ (pour dev local)

### Architecture du projet
![Architeture du projet](./architecture.jpeg)

### Variables d'environnement critiques

```env
# Backend (.env)
OPENAI_API_KEY=sk-...
OPENROUTER_API_KEY=sk-or-...
JWT_SECRET=your-256-bit-secret
APP_PASSWORD=your-app-password
BACKEND_URL=http://backend:8000
FRONTEND_URL=http://localhost:3000

# Frontend (.env)
VITE_API_BASE_URL=http://localhost:8000
```

---

## Déploiement production

### Variables environnement
```env
# Production overrides
BACKEND_URL=https://your-domain.com
FRONTEND_URL=https://your-frontend.com
JWT_SECRET=production-secret-256-bits
APP_PASSWORD=production-password
```

### Docker optimizations
- Multi-stage builds pour réduction taille images
- Health checks configurés
- Restart policies : `unless-stopped`
- Volume persistence pour data

### Scaling considerations
- Backend : horizontal scaling possible (stateless)
- Frontend : CDN + nginx
- Database : ajouter PostgreSQL pour persistence
- Cache : Redis pour sessions et cache

---

## API & Déploiement


## APIs principales

### Diagramme de séquence
[![](https://mermaid.ink/img/pako:eNrdV81u20YQfpUFD0WCSJZtWbLFg4GIktUCSSNAPhUChBU5orZa7bK7y8SO4EODHgs0QIMWKFD0WOQNeugtD9Q-QmdJiqIoUkaBnuqDLHK--b752Z1dbRxfBuC4joZvYhA-DBgNFV1PBcG_iCrDfBZRYYhHqCYeZyDMofH5-AtrvqHa4NdDe39kzX3qr0IlYxGQW6pX-hB3M0loGAcyudcGKuIY9C1kQA2dUw0tj_pLmIoU96U0QORrUMRrDPou-fu3D-_J89gsMWi2YD41TGZQr3l9jaG6ZPxqcktaNGItLkOWWdHSRIDnEur7oPXMyBWIepkfvyUj0JadBKAJSi0ZKF0rFUdc0oA8Gd75wBHO4elO-Pr6ZuKSCX0NiaUc0ddyPmPBtJzHaJhxU86b1k-XGV8wbZBRUM7eQpBwa_LkxJfriIOB4GlZKUVwdKtXC-QbYXNpBkyBb1ob6yToGh7K8iMwlfnsanCgMhi-GN4OMyGwQSaZHREZJKiEjTwju9zKojpO-krW-EHDIwvo-_fkVtEg9o8uHaOo0JwaDC1tz15g_ZFLcsTMxjab51uhur0Nog01sXbtf5UnkH5yKSMylpwzEWa41FDdohRRimxfNFIyVFiKxh4diD3Z_igrsqcAE8lTsqu-sODKsF0TyJqqFagj2-hXMvr0UXz6qGi2l-x28hWL7GP9dgpBALpAs4Cu7cQWPCuA_xf9KOTzH_Xjw3c4i5NRRtBpzrAztT1IARBU1t3KvwQV7i-aZ8WQy_As2i3t41t6H8nEQh5ZaL_YXc2EbVhfytUjg7ppMnBzjuDWxsdeQzIRDrIc3iHWN2Q8uMGIhIE7U4RY-eTI2hqJv4zFSh_Mp5ReE0j54MjAz5hmfnoU7ovZqZsYgq3igdY2OWKTq5n3xUl8VM_jQBUpmf7lzP3pz7_--IGMcUvqpTT12z7aR5TOTrZGkYNkcx-iERTUB_HzOxuEJ8WChbGqujnkDeBUhPG-2K74udHWH7nKAe3sxw_akEssm7qv0tjaiAG1Pkg5twZ4aZrWH2J1Ckk1j0tkra2PXsW8ujzFeVACpdTJy8dCr6RP4n6UvxR6xRD8HW8V8zgkn5HPgXKzrMtxWbAW-JN7bD7Ha-9RVqLsm7xMRpnTcELFAsddUK6h4ayxC9Q-OxvrNHXwjruGqePi1wAWNOZm6kzFA_rhrfkrKdeOa1SMnnjIhcucJ46wsttLf_5W4UkDysPj0Dju2XmnnbA47sa5w-fu5cnFRa_bu-iddbrd7nnDuXfcZu_kqnt61et2Tjud3uXp5UPDeZvInp9cdNrt7ulZ--qqc3neRjwEzEj1Mv3lkfwAefgHH1H59g?type=png)](https://mermaid.live/edit#pako:eNrdV81u20YQfpUFD0WCSJZtWbLFg4GIktUCSSNAPhUChBU5orZa7bK7y8SO4EODHgs0QIMWKFD0WOQNeugtD9Q-QmdJiqIoUkaBnuqDLHK--b752Z1dbRxfBuC4joZvYhA-DBgNFV1PBcG_iCrDfBZRYYhHqCYeZyDMofH5-AtrvqHa4NdDe39kzX3qr0IlYxGQW6pX-hB3M0loGAcyudcGKuIY9C1kQA2dUw0tj_pLmIoU96U0QORrUMRrDPou-fu3D-_J89gsMWi2YD41TGZQr3l9jaG6ZPxqcktaNGItLkOWWdHSRIDnEur7oPXMyBWIepkfvyUj0JadBKAJSi0ZKF0rFUdc0oA8Gd75wBHO4elO-Pr6ZuKSCX0NiaUc0ddyPmPBtJzHaJhxU86b1k-XGV8wbZBRUM7eQpBwa_LkxJfriIOB4GlZKUVwdKtXC-QbYXNpBkyBb1ob6yToGh7K8iMwlfnsanCgMhi-GN4OMyGwQSaZHREZJKiEjTwju9zKojpO-krW-EHDIwvo-_fkVtEg9o8uHaOo0JwaDC1tz15g_ZFLcsTMxjab51uhur0Nog01sXbtf5UnkH5yKSMylpwzEWa41FDdohRRimxfNFIyVFiKxh4diD3Z_igrsqcAE8lTsqu-sODKsF0TyJqqFagj2-hXMvr0UXz6qGi2l-x28hWL7GP9dgpBALpAs4Cu7cQWPCuA_xf9KOTzH_Xjw3c4i5NRRtBpzrAztT1IARBU1t3KvwQV7i-aZ8WQy_As2i3t41t6H8nEQh5ZaL_YXc2EbVhfytUjg7ppMnBzjuDWxsdeQzIRDrIc3iHWN2Q8uMGIhIE7U4RY-eTI2hqJv4zFSh_Mp5ReE0j54MjAz5hmfnoU7ovZqZsYgq3igdY2OWKTq5n3xUl8VM_jQBUpmf7lzP3pz7_--IGMcUvqpTT12z7aR5TOTrZGkYNkcx-iERTUB_HzOxuEJ8WChbGqujnkDeBUhPG-2K74udHWH7nKAe3sxw_akEssm7qv0tjaiAG1Pkg5twZ4aZrWH2J1Ckk1j0tkra2PXsW8ujzFeVACpdTJy8dCr6RP4n6UvxR6xRD8HW8V8zgkn5HPgXKzrMtxWbAW-JN7bD7Ha-9RVqLsm7xMRpnTcELFAsddUK6h4ayxC9Q-OxvrNHXwjruGqePi1wAWNOZm6kzFA_rhrfkrKdeOa1SMnnjIhcucJ46wsttLf_5W4UkDysPj0Dju2XmnnbA47sa5w-fu5cnFRa_bu-iddbrd7nnDuXfcZu_kqnt61et2Tjud3uXp5UPDeZvInp9cdNrt7ulZ--qqc3neRjwEzEj1Mv3lkfwAefgHH1H59g)

### Endpoints principaux

| Route                                 | Méthode         | Description                                         |
|---------------------------------------|-----------------|-----------------------------------------------------|
| /api/login                            | POST            | Authentification, retourne un JWT                   |
| /api/verify-token                     | GET             | Vérifie la validité du token                        |
| /api/upload                           | POST            | Upload fichier Excel, retourne job_id               |
| /api/translate/{job_id}               | POST            | Lance la traduction en tâche de fond                |
| /api/generate-description/{job_id}    | POST            | Lance la génération de description                  |
| /api/combined/{job_id}                | POST            | Génère le fichier combiné (traduction+description)  |
| /api/status/{job_id}                  | GET             | Suivi de progression (barre de progression)         |
| /api/all-files                        | GET             | Liste tous les fichiers de sortie disponibles       |
| /api/download/{job_id}/{file_key}     | GET             | Téléchargement des résultats                        |
| /api/download-direct/{filename}       | GET             | Téléchargement direct par nom de fichier            |
| /api/delete-file/{filename}           | DELETE          | Supprime un fichier de sortie                       |
| /api/files/{job_id}                   | GET             | Liste les fichiers générés pour un job              |
| /api/upload-training-book/{collection_name} | POST      | Upload du training book PDF                         |
| /api/context_cache                    | GET/DELETE      | Gestion du cache contextuel                         |
| /api/packshots                        | POST            | Upload d'images produits                            |
| /api/glossary                         | GET/POST/PUT    | Gestion du glossaire                                |
| /api/rules                            | GET/POST        | Configuration des règles de traduction              |
| /api/languages                        | GET             | Liste des langues disponibles                       |
| /api/                                 | GET             | Endpoint racine (test API)                          |
| /api/health                           | GET             | Endpoint de santé                                   |
| /api/debug                            | GET             | Endpoint de debug                                   |

- Toutes les routes critiques sont sécurisées par JWT (header Authorization: Bearer <token>).
- Les jobs sont identifiés par un `job_id` unique (retourné à l'upload).
- Le frontend interroge `/api/status/{job_id}` pour mettre à jour la barre de progression.
- Les fichiers générés sont accessibles via `/api/download/{job_id}/{file_key}` ou `/api/download-direct/{filename}`.

### API Documentation

Swagger UI disponible : `http://localhost:8000/docs` (documentation interactive)

### Exemples d'appels API

```python
# Authentification
resp = requests.post('http://localhost:8000/api/login', json={'password': '...'}).json()
token = resp['access_token']

# Upload fichier
files = {'file': open('data.xlsx', 'rb')}
resp = requests.post('http://localhost:8000/api/upload', files=files, headers={'Authorization': f'Bearer {token}'}).json()
job_id = resp['job_id']

# Lancer traduction
resp = requests.post(f'http://localhost:8000/api/translate/{job_id}', headers={'Authorization': f'Bearer {token}'}).json()

# Suivi progression
status = requests.get(f'http://localhost:8000/api/status/{job_id}', headers={'Authorization': f'Bearer {token}'}).json()

# Télécharger résultat
file = requests.get(f'http://localhost:8000/api/download/{job_id}/translation_main', headers={'Authorization': f'Bearer {token}'})
with open('result.xlsx', 'wb') as f:
    f.write(file.content)
```


---

## Déploiement Docker Registry & Volumes

### Build & Push

```bash
# Build de l'image backend
cd backend
DOCKER_BUILDKIT=1 docker build -t registry.example.com/ami-backend:latest -f Dockerfile.backend .

# Push sur le registry
docker push registry.example.com/ami-backend:latest
```

### Utilisation dans docker-compose

```yaml
services:
  backend:
    image: registry.example.com/ami-backend:latest
    container_name: ami-backend
    ports:
      - "8000:8000"
    volumes:
      - config_vol:/app/config
      - data_vol:/app/data
    env_file:
      - .env
    networks:
      - ami-network
    restart: unless-stopped

volumes:
  config_vol:
  data_vol:
```

- Les volumes `config_vol` et `data_vol` assurent la persistance des fichiers de configuration et des données générées (Excel, logs, images, etc).
- Pour restaurer ou sauvegarder les données, il suffit de copier le contenu des volumes.
- Le frontend peut aussi être buildé et poussé sur le registry, puis utilisé dans le compose.
- Pensez à augmneter la taille maximales des fichiers déposables dans la config nginx

### Mise à jour des fichiers de configuration et données

Si une nouvelle image Docker est poussée sur le registry et que des fichiers dans `backend/data` ou `backend/config` ont été modifiés, vous devez mettre à jour manuellement ces fichiers dans le conteneur en production :

1. **Utilisation de VS Code Remote**
   - Ouvrez VS Code
   - Utilisez la fonctionnalité "Connect to Host" (Remote SSH)
   - Connectez-vous au serveur contenant les volumes Docker du backend (machine host du Docker)

2. **Mise à jour des fichiers**
   - Attention à réaliser des sauvegardes des fichiers existants afin de conserver les données renseignées depuis l'interface
   - Glissez-déposez (drag & drop) les nouveaux fichiers de configuration depuis votre machine locale
   - Déposez-les dans les dossiers correspondants pour les volumes (à la racine sur le repository ouvert correspond aux volumes Docker)
   - Les fichiers seront automatiquement synchronisés grâce aux volumes Docker

3. **Redémarrage du service si nécessaire**


⚠️ **Note importante** : Cette procédure est nécessaire car les volumes Docker persistent les données même lors des mises à jour d'images. Les nouveaux fichiers de l'image ne remplaceront pas automatiquement ceux présents dans les volumes.

---

## Sécurité

### Authentication
- JWT tokens avec expiration
- Password-based initial auth
- Headers sécurisés (Authorization: Bearer <token>)

### Validation
- Pydantic schemas pour toutes les inputs
- File type validation (Excel uniquement)
- Size limits configurables

### CORS
- Configured pour frontend/backend communication
- Origins whitelist en production

---

## Optimisations & Performance

### LLM API issues
- Vérifier les clés API dans `.env`
- Check rate limits (OpenAI/OpenRouter)
- Monitor retry logic logs

---

### LLM optimizations
- Batch processing quand possible
- Session reuse
- Intelligent retry avec backoff
- Context caching

---

## Troubleshooting

- Vérifiez les logs des conteneurs Docker
- Assurez-vous que les ports sont correctement exposés
- Testez les endpoints API avec des outils comme Postman ou curl
- Consultez la documentation Swagger pour les détails des API

---

**Ready to build! 🚀**
