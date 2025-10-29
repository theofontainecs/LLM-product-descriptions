# 🤖 Fine-tuning Methodology - AMI Translation Platform

## Overview

This document describes the fine-tuning methodology used in the AMI translation platform, which leverages **LoRA (Low-Rank Adaptation)** and **QLoRA (Quantized LoRA)** techniques to create efficient and specialized translation models based on BLOOMZ-7B1-MT.

## 📋 Table of Contents

- [Quick Setup](#quick-setup)
- [Hardware Requirements](#hardware-requirements)
- [Deployment](#deployment)
- [Model Architecture](#model-architecture)
- [Fine-tuning Methodology](#fine-tuning-methodology)
- [Results and Performance](#results-and-performance)
- [Code Integration](#code-integration)

---

## 🚀 Quick Setup

### How to switch from the current solution to fine-tuning

The fine-tuned model configuration is defined in the `backend/config/llm_api_settings.yaml` file. Here is the current configuration:

```yaml
# File: backend/config/llm_api_settings.yaml
finetuned_model:
  base_model: "bigscience/bloomz-7b1-mt"
  adapter_path: "finetuning/qlora_bloomz_r_16_other_products/checkpoint-50480" # Path to fine-tuned model
  torch_dtype: "bfloat16" 
  device: "auto" # Automatically assign available GPU
  use_4bit_quantization: true # Quantization enabled to reduce memory usage
  max_new_tokens: 200 # Maximum number of tokens to generate
  num_beams: 4 

  # Languages that should use the fine-tuned model
  supported_languages: ["korean", "japanese", "german"] # If empty, no language will use the fine-tuned model
```

To enable fine-tuning for specific languages, add them to `supported_languages`:

```yaml
# Example: Enable for German, Japanese, Korean
supported_languages: ["german", "japanese", "korean"]

# Example: Enable for all supported languages
supported_languages: ["german", "japanese", "korean", "italian", "spanish"]

# Example: Disable fine-tuning (use external API)
supported_languages: []
```

#### Step 3: Installation verification
Ensure required dependencies are installed:
```bash
# This package is needed for fine-tuning and inference with quantization
uv add bitsandbytes
```
The first time you run the code, it will automatically download the fine-tuned model from Hugging Face. Make sure to enter your Hugging Face token in the `finetuning/inference.py` file at line 11.

## 💻 Hardware Requirements

### Minimum for inference
- **GPU**: 1x A100 80GB (absolute minimum)
- **CPU**: 4+ cores (inference is mostly GPU-bound)
- **RAM**: 32GB+ system memory
- **Storage**: 10GB+ SSD for model weights

### Training options
- **Minimum**: 1x A100 80GB
- **Storage**: 20GB+ for training data and checkpoints

---

## 🚀 Deployment

### Cloud GPU Provider Options

#### 1. **OVHcloud (French Solution)**
- **Configuration**: 1x A100 80GB, 32 vCPUs, 192GB RAM
- **Cost**: ~€2.80/hour
- **Advantages**: European sovereignty, GDPR compliance

#### 2. **RunPod (Recommended for cost)**
- **Configuration**: 1x A100 80GB, 16 vCPUs, 64GB RAM
- **Cost**: ~€1.20-1.89/hour
- **Advantages**: Competitive pricing, spot instances available

#### 3. **Google Cloud Platform (Enterprise)**
- **Configuration**: a2-ultragpu-1g (1x A100 80GB)
- **Cost**: ~€3.67/hour
- **Advantages**: Global infrastructure, GCP integration

## 🏗️ Model Architecture

### Base Model Selection

#### BLOOMZ-7B1-MT (Selected Model)
- **Model**: `bigscience/bloomz-7b1-mt` (7.1 billion parameters)
- **Type**: Multilingual causal language model
- **Specialization**: Translation and multilingual tasks
- **Precision**: bfloat16 for optimal performance
- **License**: Apache 2.0 (commercial use allowed)
- **Developer**: BigScience - Collaborative research project involving 1,000+ researchers from 70+ countries
- **Key features**: 
  - Trained on 46 natural languages and 13 programming languages
  - Optimized for cross-lingual generalization
  - Strong performance on translation and multilingual understanding tasks
  - Stable behavior during LoRA/QLoRA fine-tuning
  - **Open source** with permissive license allowing commercial use and modification

#### About BigScience
BigScience is a collaborative research workshop focused on studying large language models. It is one of the largest collaborative research projects in AI, bringing together researchers from academia and industry. The project aims to democratize access to large language models and promote open science in AI research.

#### Initially tested model: Mistral 7B

We first experimented with **Mistral 7B** but encountered significant issues: **catastrophic forgetting** - a phenomenon where the model loses its ability to generate coherent text after fine-tuning:

**Observed problems:**
- **Complete generation failure**: The model produced no output
- **Character repetition**: The model repeated the same character indefinitely (e.g., "ckckckck...")

**Why BLOOMZ-7B1-MT succeeded:**
- **Multilingual foundation**: Pre-trained on diverse languages from the start
- **Stable fine-tuning**: Designed to maintain performance across all languages during adaptation
- **Translation optimization**: Specifically trained for cross-lingual tasks
- **Robust architecture**: More resistant to catastrophic forgetting during fine-tuning

### Fine-tuning Approach
The platform uses **Parameter-Efficient Fine-Tuning (PEFT)** with LoRA/QLoRA to adapt the base BLOOMZ model for specific translation tasks while maintaining efficiency and stability.

---

## 🔧 Fine-tuning Methodology

### LoRA (Low-Rank Adaptation)
LoRA reduces the number of trainable parameters by learning low-rank decomposition matrices for attention weights.

**Best hyperparameters found:**
- **Rank (r)**: 16 - Balance between model capacity and efficiency
- **Alpha**: 32 - Scaling factor for LoRA weights
- **Target modules**: All linear layers of the transformer (automatically detected)
- **Dropout**: 0.1 - Regularization to prevent overfitting
- **Bias**: "all" - Include bias terms in adaptation

### QLoRA (Quantized LoRA)
QLoRA combines LoRA with 4-bit quantization to further reduce memory requirements.

**Quantization configuration:**
- **Precision**: 4-bit NormalFloat (NF4)
- **Double quantization**: Enabled for additional memory savings
- **Compute type**: bfloat16 for stable training

### Training Configuration

```python
# LoRA configuration
peft_config = LoraConfig(
    r=16,                      # Rank
    lora_alpha=32,            # Scaling factor
    target_modules=["dense_h_to_4h", "query_key_value", "dense_4h_to_h", "dense"],  # All linear layers
    lora_dropout=0.1,         # Dropout rate
    bias="all",               # Include biases
    task_type="CAUSAL_LM"     # Task type
)

# Training arguments
training_args = TrainingArguments(
    output_dir="./qlora_bloomz_r_16",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    num_train_epochs=4,
    bf16=True,               
    weight_decay=0.1,
    logging_steps=50,
    save_strategy="epoch",
    report_to="wandb"         # Experiment tracking
)
```

### Training Approaches

We explored two main strategies for fine-tuning:

1. **Targeted 3-Language Fine-tuning**  
    - Focused on German, Japanese, and Korean, leveraging the largest available datasets
    - Aims to maximize translation quality where data is most abundant

2. **General All-Language Fine-tuning**  
    - Includes German, Japanese, Korean, Spanish, and Italian
    - Evaluates whether a broader multilingual model can achieve good performance across more languages

Training and evaluation datasets are located in the `backend/finetuning/datasets` directory.

---

## 📈 Results and Performance

### Model Performance

We evaluated our fine-tuned models against baseline API calls using two standard translation metrics: **ChrF** (character-level F-score) and **BLEU** (bilingual evaluation understudy). The results demonstrate significant improvements across most languages.

### Tested Model Configurations

1. **API Calls (baseline)**: External API service calls using large LLMs on remote servers
2. **LoRA 3 languages**: LoRA fine-tuning on German, Japanese, and Korean data only
3. **LoRA all languages**: LoRA fine-tuning on all 5 languages (German, Japanese, Korean, Italian, Spanish)
4. **QLoRA 3 languages 4-bit**: Quantized LoRA fine-tuning (4-bit) on German, Japanese, and Korean data only

#### ChrF Scores (Higher = Better)

| Model Configuration | KR | JP | DE | IT | SP | TOT |
|-------------------|----|----|----|----|----|----|
| API Calls (baseline) | 80.8 | 84.2 | 82.8 | 75.0 | 86.7 | 81.9 |
| LoRA 3 languages | **87.68** | **93.29** | 94.49 | 51.49* | 32.85* | **91.8** |
| LoRA all languages | 86.9 | 93.5 | **95.0** | **75.7** | **88.7** | 88.0 |
| QLoRA 3 languages 4-bit | 87.32 | 92.93 | 94.85 | 31.14 | 43.73 | 91.7 |

#### BLEU Scores (Higher = Better)

| Model Configuration | KR | JP | DE | IT | SP | TOT |
|-------------------|----|----|----|----|----|----|
| API Calls (baseline) | 70.4 | 39.3 | 68.9 | 64.0 | 72.5 | 63.0 |
| LoRA 3 languages | 80.4 | 53.4 | 81.5 | 14.68* | 27.51* | 71.38 |
| LoRA all languages | 80.4 | 53.4 | **90.0** | **65.3** | **78.7** | 73.6 |
| QLoRA 3 languages 4-bit | **80.96** | **54.47** | 89.98 | 10.73 | 18.10 | **75.1** |

*\*Note: Values marked with an asterisk indicate the model was not trained on these languages and results are not included in the total score calculation.*

### Conclusions

Based on the results, we can draw the following conclusions:

- **LoRA 3 languages** is the best model for Korean, Japanese, and German. A hybrid solution combining a 3-language fine-tuned model with baseline API calls for Italian and Spanish could be a viable current solution. If more data is available for Italian and Spanish, a full LoRA fine-tuning on all languages would be worth considering.

- **LoRA all languages** is slightly better on Spanish and Italian but may be more difficult to further improve as there is no glossary in place for fine-tuning. Nevertheless, if deployment for this model's inference can be achieved, having all translation processes go through this model would be the best solution.

### Training Results

Model evaluation results are stored in Excel files in the `backend/finetuning/results_on_eval_data` directory:
- `translation_results_all_lg.xlsx` - LoRA performance metrics on all languages
- `translation_results_q_lora_3lg.xlsx` - 3-language specific QLoRA performance metrics
- `translation_results_3lg.xlsx` - 3-language LoRA performance metrics

---

## 🔗 Code Integration

### Model Loading
The fine-tuned model is integrated via the `backend/finetuning/inference.py` file:

```python
# File: backend/finetuning/inference.py
class FTBloomInference:
    def __init__(self, adapter_path=None):
        # Load base model with quantization
        self.base_model = AutoModelForCausalLM.from_pretrained(
            base_model_name,
            quantization_config=quantization_config,
            torch_dtype=torch.bfloat16
        )
        
        # Load LoRA adapter
        self.model = PeftModel.from_pretrained(
            self.base_model, 
            adapter_path
        )
```

### Configuration Management
Model parameters are managed via the YAML configuration presented earlier in the [Quick Setup](#quick-setup) section.

### API Integration
The fine-tuned model is seamlessly integrated into the FastAPI backend and can be selected via the configuration interface.

---

### License and Commercial Use

The BLOOMZ-7B1-MT model is distributed under the **BigScience RAIL** license, available in this repository or on Hugging Face. This license allows commercial use but imposes restrictions on sensitive applications.

🔗 **More information**: Consult the [full license](https://huggingface.co/spaces/bigscience/license) on Hugging Face.

---

*For technical support or questions about fine-tuning, please refer to the technical documentation or contact the development team.*

