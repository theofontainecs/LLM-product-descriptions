# 🌐 AMI Translation Platform

> An AI-powered multilingual translation and product description generation platform for fashion e-commerce

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![React](https://img.shields.io/badge/react-18-blue.svg)](https://reactjs.org/)
[![Docker](https://img.shields.io/badge/docker-compose-blue.svg)](https://www.docker.com/)

---

## 📖 Overview

The AMI Translation Platform is a comprehensive solution for automating product content translation and description generation in the fashion industry. Built with modern AI technologies, it leverages large language models (LLMs) and fine-tuned models to provide high-quality, context-aware translations across multiple languages.

### Key Features

✨ **Automatic Translation**
- Translate product data from French/English to German, Spanish, Italian, Japanese, and Korean
- Context-aware translations using custom glossaries
- Quality metrics and detailed reporting

🎨 **AI-Powered Description Generation**
- Generate compelling product descriptions using GPT-4 and fine-tuned models
- Training Book integration for collection-specific context
- Visual analysis with product image (packshots) support

📊 **Real-time Processing**
- Live progress tracking with detailed status updates
- Batch processing for large product catalogs
- Asynchronous job management

🔧 **Advanced Configuration**
- Language-specific translation rules
- Custom glossary management with approval workflow
- Context caching for improved performance
- Fine-tuned model support (LoRA/QLoRA)

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- API Keys: OpenAI and/or OpenRouter
- Node.js 18+ (for local development)
- Python 3.12+ (for local development)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd LLM-product-descriptions
```

2. **Configure environment variables**
```bash
# Create .env file with your credentials
cat > .env << EOF
# Backend
OPENAI_API_KEY=sk-...
OPENROUTER_API_KEY=sk-or-...
JWT_SECRET=your-256-bit-secret
APP_PASSWORD=your-app-password
BACKEND_URL=http://backend:8000
FRONTEND_URL=http://localhost:3000

# Frontend
VITE_API_BASE_URL=http://localhost:8000
EOF
```

3. **Launch with Docker Compose**
```bash
docker-compose up -d
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

---

## 📁 Project Structure

```
LLM-product-descriptions/
├── backend/                    # Python FastAPI backend
│   ├── api/                   # API routes and authentication
│   ├── description/           # Description generation engine
│   ├── excel_handler/         # Excel file processing
│   ├── llm_calls/            # LLM client integrations
│   ├── finetuning/           # Fine-tuned model management
│   ├── glossary/             # Glossary system
│   ├── metrics/              # Quality evaluation (LLM judge)
│   ├── utils/                # Utilities and helpers
│   └── config/               # YAML configuration files
├── frontend/                  # React TypeScript frontend
│   ├── src/
│   │   ├── app/             # Application pages
│   │   ├── components/      # Reusable UI components
│   │   ├── contexts/        # React contexts (Auth, Jobs)
│   │   └── hooks/           # Custom React hooks
├── docker-compose.yml         # Docker orchestration
├── README.md                  # This file
├── README-USER-EN.md         # User guide
├── README-TECH-EN.md         # Technical documentation
└── README-FINETUNING-EN.md   # Fine-tuning guide
```

---

## 🎯 Usage

### For End Users

Detailed user instructions are available in [README-USER-EN.md](./README-USER-EN.md)

**Quick workflow:**

1. **Upload** your Excel file with product data
2. **Choose action**: Translate or Generate descriptions
3. **Track progress** with real-time status updates
4. **Download results** when processing is complete

**Advanced features:**
- Upload Training Books (PDFs) for collection-specific context
- Add product images (packshots) for visual analysis
- Configure language-specific translation rules
- Manage custom glossaries with approval workflow

### For Developers

Technical details are available in [README-TECH-EN.md](./README-TECH-EN.md)

**Key technologies:**
- **Backend**: Python 3.12, FastAPI, Async/Await, LiteLLM
- **Frontend**: React 18, TypeScript, Vite, TailwindCSS
- **AI/ML**: OpenAI GPT, OpenRouter, BLOOMZ-7B1-MT (fine-tuned)
- **Infrastructure**: Docker, Docker Compose, JWT authentication

**API Documentation:**
- Interactive Swagger UI at `/docs`
- RESTful API with JWT authentication
- WebSocket support for real-time updates

---

## 🤖 Fine-tuning

The platform supports custom fine-tuned models using LoRA and QLoRA techniques based on BLOOMZ-7B1-MT. Fine-tuned models provide:

- **Better quality**: 10-20% improvement in BLEU/ChrF scores
- **Lower costs**: Self-hosted inference vs. API calls
- **More control**: Domain-specific adaptations

For complete fine-tuning documentation, see [README-FINETUNING-EN.md](./README-FINETUNING-EN.md)

**Quick configuration:**
```yaml
# backend/config/llm_api_settings.yaml
finetuned_model:
  base_model: "bigscience/bloomz-7b1-mt"
  adapter_path: "finetuning/qlora_bloomz_r_16_other_products/checkpoint-50480"
  use_4bit_quantization: true
  supported_languages: ["german", "japanese", "korean"]
```

**Hardware requirements:**
- Minimum: 1x A100 80GB GPU
- Recommended cloud providers: OVHcloud, RunPod, Google Cloud

---

## 🌍 Supported Languages

**Source languages:**
- French (FR)
- English (EN)

**Target languages:**
- German (DE)
- Spanish (ES)
- Italian (IT)
- Japanese (JP)
- Korean (KR)

---

## 📊 Architecture

### System Overview

```
┌─────────────┐
│   Frontend  │ React + TypeScript + Vite
│   (Port 3000)│
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│   Backend   │ FastAPI + Python 3.12
│   (Port 8000)│
└──────┬──────┘
       │
       ├─► OpenAI API / OpenRouter
       ├─► Fine-tuned Model (A100 GPU)
       ├─► Excel Processing (pandas)
       └─► Vector DB (Chroma) - Context caching
```

### Key Components

**Frontend:**
- Single-page application with React Router
- Real-time job status updates
- File upload/download management
- Configuration interface for glossaries and rules

**Backend:**
- Async FastAPI for high performance
- Job queue system for long-running tasks
- LLM integration with retry logic and rate limiting
- Excel processing with validation
- Metrics and quality scoring
- Context caching with semantic search

**AI/ML:**
- GPT-4 for description generation
- Fine-tuned BLOOMZ-7B1-MT for translation
- LLM judge for quality evaluation
- Semantic search for Training Book context retrieval

---

## 🔧 Configuration

### YAML Configuration Files

The platform uses YAML files for flexible configuration:

**`backend/config/run.yaml`** - Translation processing
```yaml
files:
  input_file: "data/evaluation.xlsx"
  output_main: "data/outs/translations_main.xlsx"
processing:
  limit_products: null  # Process all products
  retranslate_existing: false
batch_size: 100
```

**`backend/config/description.yaml`** - Description generation
```yaml
input_excel: data/evaluation.xlsx
images_dir: data/packshots
max_products: null
max_concurrent_requests: 6
backend: openai
model: gpt-4.1
```

**`backend/config/llm_api_settings.yaml`** - LLM settings
```yaml
openai:
  model: gpt-4o-mini
  temperature: 0
  max_tokens: 200

finetuned_model:
  base_model: "bigscience/bloomz-7b1-mt"
  supported_languages: ["german", "japanese", "korean"]
```

### Glossary System

- **Auto-extraction**: Terms automatically extracted from translations
- **Approval workflow**: Approve/reject suggested terms
- **Category organization**: Group terms by product category
- **Multi-language support**: Different translations per language

### Training Book

- Upload PDF documents for each collection
- Automatic context extraction and chunking
- Static context: General collection information
- Dynamic context: Product-specific details
- Semantic search for relevant context retrieval

---

## 📈 Performance

### Processing Speed

- **Translation**: ~3 minutes for 10 products × 5 languages (35 translations per product)
- **Description generation**: ~3 minutes for 10 products × 7 languages
- **Large collections**: ~6.5 hours for 1200 products

### Quality Metrics

Fine-tuned models show significant improvements:

| Metric | API Baseline | LoRA Fine-tuned | Improvement |
|--------|--------------|-----------------|-------------|
| BLEU Score (DE) | 68.9 | 90.0 | +30.6% |
| ChrF Score (DE) | 82.8 | 95.0 | +14.7% |
| BLEU Score (JP) | 39.3 | 53.4 | +35.9% |
| ChrF Score (JP) | 84.2 | 93.5 | +11.0% |

---

## 🔒 Security

- **Authentication**: JWT-based with configurable expiration
- **Input validation**: Pydantic schemas for all API inputs
- **File validation**: Type checking and size limits
- **CORS**: Configurable origin whitelist
- **Secrets management**: Environment variables for sensitive data

---

## 🐛 Troubleshooting

### Common Issues

**File upload fails**
- Verify file is .xlsx format
- Check file size limits in nginx config
- Ensure backend is running and accessible

**Translation takes too long**
- Large files require more processing time
- Check LLM API rate limits
- Monitor backend logs for errors

**Glossary terms not applied**
- Ensure terms are approved (not pending)
- Verify language rules are saved
- Relaunch translation after glossary updates

**Fine-tuned model issues**
- Check GPU availability and memory
- Verify Hugging Face token is configured
- Ensure bitsandbytes is installed

### Logs

```bash
# View backend logs
docker logs ami-backend -f

# View frontend logs
docker logs ami-frontend -f

# Check specific log files
tail -f logs/translation_*.log
```

---

## 📝 API Reference

Full API documentation is available at `http://localhost:8000/docs` (Swagger UI)

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/login` | POST | Authenticate and get JWT token |
| `/api/upload` | POST | Upload Excel file |
| `/api/translate/{job_id}` | POST | Start translation job |
| `/api/generate-description/{job_id}` | POST | Start description generation |
| `/api/status/{job_id}` | GET | Get job progress |
| `/api/download/{job_id}/{file_key}` | GET | Download results |
| `/api/glossary` | GET/POST/PUT | Manage glossary |
| `/api/rules` | GET/POST | Configure translation rules |

See [README-TECH-EN.md](./README-TECH-EN.md) for complete API documentation.

---

## 🚀 Deployment

### Docker Compose (Recommended)

```bash
# Production deployment
docker-compose -f docker-compose.prod.yml up -d
```

### Docker Registry

```bash
# Build and push to registry
docker build -t registry.example.com/ami-backend:latest -f backend/Dockerfile.backend backend/
docker push registry.example.com/ami-backend:latest
```

### Volume Management

Persistent volumes for:
- Configuration files: `config_vol:/app/config`
- Data and outputs: `data_vol:/app/data`
- Training books: Stored in context cache
- Packshots: Stored in `data/packshots`

### Environment Variables

```env
# Production overrides
BACKEND_URL=https://api.your-domain.com
FRONTEND_URL=https://your-domain.com
JWT_SECRET=production-secret-256-bits
APP_PASSWORD=production-strong-password
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
uvicorn api.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

---

## 📚 Documentation

- **[User Guide](./README-USER-EN.md)**: End-user instructions and features
- **[Technical Documentation](./README-TECH-EN.md)**: Architecture, API, deployment
- **[Fine-tuning Guide](./README-FINETUNING-EN.md)**: Model training and optimization

---

## 📄 License

This project uses the following licenses:

- **Platform code**: Custom license (see repository)
- **BLOOMZ-7B1-MT model**: BigScience RAIL License ([details](https://huggingface.co/spaces/bigscience/license))
- **Dependencies**: Various open-source licenses (see package files)

---

## 👥 Team

Developed by the AMI Paris technical team.

---

## 🔗 Links

- **Production**: https://origami-dev.amiparis.com/
- **API Docs**: http://localhost:8000/docs
- **Hugging Face Model**: [bigscience/bloomz-7b1-mt](https://huggingface.co/bigscience/bloomz-7b1-mt)

---

## 📞 Support

For technical support or questions:
1. Check the documentation files in this repository
2. Review API documentation at `/docs`
3. Check logs for error messages
4. Contact the development team

---

**Built with ❤️ for AMI Paris**

*Empowering fashion e-commerce with AI-driven multilingual content*

