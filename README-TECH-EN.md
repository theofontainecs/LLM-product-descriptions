# 🔧 Technical README - AMI Platform

## Table of Contents

- [Tech Stack & Project Structure](#tech-stack--project-structure)
- [Code Architecture](#code-architecture)
- [YAML Configuration](#yaml-configuration)
- [Installation & Deployment](#installation--deployment)
- [API](#api)
- [Security](#security)
- [Optimizations & Performance](#optimizations--performance)
- [Troubleshooting](#troubleshooting)

---

## Tech Stack & Project Structure

### Tech Stack
- **Backend**: Python 3.12, FastAPI, Async/Await
- **Frontend**: React 18, TypeScript, Vite
- **LLM**: OpenAI GPT, OpenRouter (via LiteLLM)
- **Containerization**: Docker, Docker Compose
- **Auth**: JWT tokens
- **Data**: Excel processing (pandas), JSON configs

### Project Structure
```
s2025-p3-ami/
├── backend/
│   ├── api/                    # FastAPI routes and auth
│   ├── description/            # Description generation + context management
│   ├── excel_handler/          # Excel file processing
│   ├── llm_calls/             # LLM clients + retry logic
│   ├── metrics/               # LLM judge for evaluation
│   ├── utils/                 # Utilities + config managers
│   ├── config/                # YAML prompts + templates
│   └── Dockerfile.backend
├── frontend/
│   ├── src/
│   │   ├── app/               # React pages
│   │   ├── components/        # UI components
│   │   ├── contexts/          # React contexts (Auth, Jobs)
│   │   ├── hooks/             # Custom hooks
│   │   └── lib/               # API calls + utils
│   └── Dockerfile.frontend
├── docker-compose.yml
└── .env
```

---

## Code Architecture
- `backend/`: Backend source code (FastAPI)
- `frontend/`: Frontend source code (React)
- `docker-compose.yml`: Docker services configuration
- `.env`: Environment variables

### Backend
- `api/`: Routes and authentication logic
- `description/`: Product description generation
- `excel_handler/`: Excel file processing
- `llm_calls/`: LLM model calls
- `metrics/`: Translation evaluation
- `utils/`: Utility functions
- `config/`: YAML configuration files

### Frontend
- `app/`: Main application components
- `components/`: Reusable UI components
- `contexts/`: React contexts for global state
- `hooks/`: Custom hooks for reusable logic
- `lib/`: Function library and API calls

---

## YAML Configuration

### Main files

- `backend/config/run.yaml`: Translation processing parameters
- `backend/config/description.yaml`: Description generation parameters
- `backend/config/llm_api_settings.yaml`: LLM API request parameters

#### Example `run.yaml`
```yaml
files:
  input_file: "data/evaluation.xlsx"
  output_main: "data/outs/translations_main.xlsx"
  output_detailed: "data/outs/translations_detailed.xlsx"
processing:
  limit_products: 1  # Process first n product rows, set to null to process all
  retranslate_existing: true  # Retranslate already translated cells, recommended to keep false
batch_size: 100      # Batch size for LLM requests
```

#### Example `description.yaml`
```yaml
input_excel: data/raw/evaluation.xlsx
images_dir: data/packshots
output_excel: data/processed/text_images4_1.xlsx
max_products: 10
max_concurrent_requests: 6
backend: openai  # or "openrouter"
model: gpt-4.1
```

### Customization
- Modify file paths to adapt to your data
- Adjust `limit_products`, `batch_size`, `max_concurrent_requests` to optimize performance
- Change LLM model (`model: gpt-4.1` or other) according to your needs
- YAML files are reloaded for each job, so they can be modified on the fly

---

## Installation and Deployment

### Prerequisites
- Docker & Docker Compose
- API Keys: OpenAI, OpenRouter
- Node.js 18+ (for local dev)
- Python 3.12+ (for local dev)

### Project Architecture
![Project Architecture](./architecture.jpeg)

### Critical environment variables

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

## Production Deployment

### Environment variables
```env
# Production overrides
BACKEND_URL=https://your-domain.com
FRONTEND_URL=https://your-frontend.com
JWT_SECRET=production-secret-256-bits
APP_PASSWORD=production-password
```

### Docker optimizations
- Multi-stage builds to reduce image size
- Configured health checks
- Restart policies: `unless-stopped`
- Volume persistence for data

### Scaling considerations
- Backend: horizontal scaling possible (stateless)
- Frontend: CDN + nginx
- Database: add PostgreSQL for persistence
- Cache: Redis for sessions and caching

---

## API & Deployment

## Main APIs

### Sequence Diagram
[![](https://mermaid.ink/img/pako:eNrdV81u20YQfpUFD0WCSJZtWbLFg4GIktUCSSNAPhUChBU5orZa7bK7y8SO4EODHgs0QIMWKFD0WOQNeugtD9Q-QmdJiqIoUkaBnuqDLHK--b752Z1dbRxfBuC4joZvYhA-DBgNFV1PBcG_iCrDfBZRYYhHqCYeZyDMofH5-AtrvqHa4NdDe39kzX3qr0IlYxGQW6pX-hB3M0loGAcyudcGKuIY9C1kQA2dUw0tj_pLmIoU96U0QORrUMRrDPou-fu3D-_J89gsMWi2YD41TGZQr3l9jaG6ZPxqcktaNGItLkOWWdHSRIDnEur7oPXMyBWIepkfvyUj0JadBKAJSi0ZKF0rFUdc0oA8Gd75wBHO4elO-Pr6ZuKSCX0NiaUc0ddyPmPBtJzHaJhxU86b1k-XGV8wbZBRUM7eQpBwa_LkxJfriIOB4GlZKUVwdKtXC-QbYXNpBkyBb1ob6yToGh7K8iMwlfnsanCgMhi-GN4OMyGwQSaZHREZJKiEjTwju9zKojpO-krW-EHDIwvo-_fkVtEg9o8uHaOo0JwaDC1tz15g_ZFLcsTMxjab51uhur0Nog01sXbtf5UnkH5yKSMylpwzEWa41FDdohRRimxfNFIyVFiKxh4diD3Z_igrsqcAE8lTsqu-sODKsF0TyJqqFagj2-hXMvr0UXz6qGi2l-x28hWL7GP9dgpBALpAs4Cu7cQWPCuA_xf9KOTzH_Xjw3c4i5NRRtBpzrAztT1IARBU1t3KvwQV7i-aZ8WQy_As2i3t41t6H8nEQh5ZaL_YXc2EbVhfytUjg7ppMnBzjuDWxsdeQzIRDrIc3iHWN2Q8uMGIhIE7U4RY-eTI2hqJv4zFSh_Mp5ReE0j54MjAz5hmfnoU7ovZqZsYgq3igdY2OWKTq5n3xUl8VM_jQBUpmf7lzP3pz7_--IGMcUvqpTT12z7aR5TOTrZGkYNkcx-iERTUB_HzOxuEJ8WChbGqujnkDeBUhPG-2K74udHWH7nKAe3sxw_akEssm7qv0tjaiAG1Pkg5twZ4aZrWH2J1Ckk1j0tkra2PXsW8ujzFeVACpdTJy8dCr6RP4n6UvxR6xRD8HW8V8zgkn5HPgXKzrMtxWbAW-JN7bD7Ha-9RVqLsm7xMRpnTcELFAsddUK6h4ayxC9Q-OxvrNHXwjruGqePi1wAWNOZm6kzFA_rhrfkrKdeOa1SMnnjIhcucJ46wsttLf_5W4UkDysPj0Dju2XmnnbA47sa5w-fu5cnFRa_bu-iddbrd7nnDuXfcZu_kqnt61et2Tjud3uXp5UPDeZvInp9cdNrt7ulZ--qqc3neRjwEzEj1Mv3lkfwAefgHH1H59g?type=png)](https://mermaid.live/edit#pako:eNrdV81u20YQfpUFD0WCSJZtWbLFg4GIktUCSSNAPhUChBU5orZa7bK7y8SO4EODHgs0QIMWKFD0WOQNeugtD9Q-QmdJiqIoUkaBnuqDLHK--b752Z1dbRxfBuC4joZvYhA-DBgNFV1PBcG_iCrDfBZRYYhHqCYeZyDMofH5-AtrvqHa4NdDe39kzX3qr0IlYxGQW6pX-hB3M0loGAcyudcGKuIY9C1kQA2dUw0tj_pLmIoU96U0QORrUMRrDPou-fu3D-_J89gsMWi2YD41TGZQr3l9jaG6ZPxqcktaNGItLkOWWdHSRIDnEur7oPXMyBWIepkfvyUj0JadBKAJSi0ZKF0rFUdc0oA8Gd75wBHO4elO-Pr6ZuKSCX0NiaUc0ddyPmPBtJzHaJhxU86b1k-XGV8wbZBRUM7eQpBwa_LkxJfriIOB4GlZKUVwdKtXC-QbYXNpBkyBb1ob6yToGh7K8iMwlfnsanCgMhi-GN4OMyGwQSaZHREZJKiEjTwju9zKojpO-krW-EHDIwvo-_fkVtEg9o8uHaOo0JwaDC1tz15g_ZFLcsTMxjab51uhur0Nog01sXbtf5UnkH5yKSMylpwzEWa41FDdohRRimxfNFIyVFiKxh4diD3Z_igrsqcAE8lTsqu-sODKsF0TyJqqFagj2-hXMvr0UXz6qGi2l-x28hWL7GP9dgpBALpAs4Cu7cQWPCuA_xf9KOTzH_Xjw3c4i5NRRtBpzrAztT1IARBU1t3KvwQV7i-aZ8WQy_As2i3t41t6H8nEQh5ZaL_YXc2EbVhfytUjg7ppMnBzjuDWxsdeQzIRDrIc3iHWN2Q8uMGIhIE7U4RY-eTI2hqJv4zFSh_Mp5ReE0j54MjAz5hmfnoU7ovZqZsYgq3igdY2OWKTq5n3xUl8VM_jQBUpmf7lzP3pz7_--IGMcUvqpTT12z7aR5TOTrZGkYNkcx-iERTUB_HzOxuEJ8WChbGqujnkDeBUhPG-2K74udHWH7nKAe3sxw_akEssm7qv0tjaiAG1Pkg5twZ4aZrWH2J1Ckk1j0tkra2PXsW8ujzFeVACpdTJy8dCr6RP4n6UvxR6xRD8HW8V8zgkn5HPgXKzrMtxWbAW-JN7bD7Ha-9RVqLsm7xMRpnTcELFAsddUK6h4ayxC9Q-OxvrNHXwjruGqePi1wAWNOZm6kzFA_rhrfkrKdeOa1SMnnjIhcucJ46wsttLf_5W4UkDysPj0Dju2XmnnbA47sa5w-fu5cnFRa_bu-iddbrd7nnDuXfcZu_kqnt61et2Tjud3uXp5UPDeZvInp9cdNrt7ulZ--qqc3neRjwEzEj1Mv3lkfwAefgHH1H59g)

### Main endpoints

| Route                                 | Method          | Description                                         |
|---------------------------------------|-----------------|-----------------------------------------------------|
| /api/login                            | POST            | Authentication, returns JWT                         |
| /api/verify-token                     | GET             | Verify token validity                               |
| /api/upload                           | POST            | Upload Excel file, returns job_id                   |
| /api/translate/{job_id}               | POST            | Launch translation as background task               |
| /api/generate-description/{job_id}    | POST            | Launch description generation                       |
| /api/combined/{job_id}                | POST            | Generate combined file (translation+description)    |
| /api/status/{job_id}                  | GET             | Progress tracking (progress bar)                    |
| /api/all-files                        | GET             | List all available output files                     |
| /api/download/{job_id}/{file_key}     | GET             | Download results                                    |
| /api/download-direct/{filename}       | GET             | Direct download by filename                         |
| /api/delete-file/{filename}           | DELETE          | Delete output file                                  |
| /api/files/{job_id}                   | GET             | List generated files for a job                      |
| /api/upload-training-book/{collection_name} | POST      | Upload training book PDF                            |
| /api/context_cache                    | GET/DELETE      | Context cache management                            |
| /api/packshots                        | POST            | Upload product images                               |
| /api/glossary                         | GET/POST/PUT    | Glossary management                                 |
| /api/rules                            | GET/POST        | Translation rules configuration                     |
| /api/languages                        | GET             | List available languages                            |
| /api/                                 | GET             | Root endpoint (API test)                            |
| /api/health                           | GET             | Health endpoint                                     |
| /api/debug                            | GET             | Debug endpoint                                      |

- All critical routes are secured by JWT (Authorization: Bearer <token> header)
- Jobs are identified by a unique `job_id` (returned on upload)
- Frontend queries `/api/status/{job_id}` to update the progress bar
- Generated files are accessible via `/api/download/{job_id}/{file_key}` or `/api/download-direct/{filename}`

### API Documentation

Swagger UI available: `http://localhost:8000/docs` (interactive documentation)

### API call examples

```python
# Authentication
resp = requests.post('http://localhost:8000/api/login', json={'password': '...'}).json()
token = resp['access_token']

# Upload file
files = {'file': open('data.xlsx', 'rb')}
resp = requests.post('http://localhost:8000/api/upload', files=files, headers={'Authorization': f'Bearer {token}'}).json()
job_id = resp['job_id']

# Launch translation
resp = requests.post(f'http://localhost:8000/api/translate/{job_id}', headers={'Authorization': f'Bearer {token}'}).json()

# Track progress
status = requests.get(f'http://localhost:8000/api/status/{job_id}', headers={'Authorization': f'Bearer {token}'}).json()

# Download result
file = requests.get(f'http://localhost:8000/api/download/{job_id}/translation_main', headers={'Authorization': f'Bearer {token}'})
with open('result.xlsx', 'wb') as f:
    f.write(file.content)
```

---

## Docker Registry & Volumes Deployment

### Build & Push

```bash
# Build backend image
cd backend
DOCKER_BUILDKIT=1 docker build -t registry.example.com/ami-backend:latest -f Dockerfile.backend .

# Push to registry
docker push registry.example.com/ami-backend:latest
```

### Use in docker-compose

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

- Volumes `config_vol` and `data_vol` ensure persistence of configuration files and generated data (Excel, logs, images, etc.)
- To restore or backup data, simply copy the contents of the volumes
- Frontend can also be built and pushed to the registry, then used in compose
- Remember to increase the maximum file upload size in nginx config

### Updating configuration files and data

If a new Docker image is pushed to the registry and files in `backend/data` or `backend/config` have been modified, you must manually update these files in the production container:

1. **Using VS Code Remote**
   - Open VS Code
   - Use the "Connect to Host" feature (Remote SSH)
   - Connect to the server containing the backend Docker volumes (Docker host machine)

2. **Update files**
   - Be careful to back up existing files to preserve data entered from the interface
   - Drag and drop the new configuration files from your local machine
   - Place them in the corresponding folders for the volumes (at the root of the open repository corresponds to Docker volumes)
   - Files will be automatically synchronized thanks to Docker volumes

3. **Restart service if necessary**

⚠️ **Important note**: This procedure is necessary because Docker volumes persist data even during image updates. New files from the image will not automatically replace those present in volumes.

---

## Security

### Authentication
- JWT tokens with expiration
- Password-based initial auth
- Secure headers (Authorization: Bearer <token>)

### Validation
- Pydantic schemas for all inputs
- File type validation (Excel only)
- Configurable size limits

### CORS
- Configured for frontend/backend communication
- Origins whitelist in production

---

## Optimizations & Performance

### LLM API issues
- Check API keys in `.env`
- Check rate limits (OpenAI/OpenRouter)
- Monitor retry logic logs

---

### LLM optimizations
- Batch processing when possible
- Session reuse
- Intelligent retry with backoff
- Context caching

---

## Troubleshooting

- Check Docker container logs
- Ensure ports are correctly exposed
- Test API endpoints with tools like Postman or curl
- Consult Swagger documentation for API details

---

**Ready to build! 🚀**

