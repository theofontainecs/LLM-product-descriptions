import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer, TrainerCallback,BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import load_dataset
import evaluate
import wandb 
import os, psutil

# Configuration
model_name = "bigscience/bloomz-7b1-mt"  # Base model for translation
train_file = "path_to_your_dataset.json"  # Path to your training dataset in JSON format
device = "cuda" if torch.cuda.is_available() else "cpu"

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16)
model.to(device)
model.config.use_cache = False  # disable cache for LoRA training

# Function to find all linear modules
def find_all_linear_names(model):
    cls = torch.nn.Linear
    lora_module_names = set()
    for name, module in model.named_modules():
        if isinstance(module, cls):
            names = name.split('.')
            lora_module_names.add(names[0] if len(names) == 1 else names[-1])
    
    # Remove lm_head if present (often excluded from LoRA)
    if 'lm_head' in lora_module_names:
        lora_module_names.remove('lm_head')
    return list(lora_module_names)

# Get all linear module names
target_modules = find_all_linear_names(model)
print(f"Target modules: {target_modules}")

# Prepare model for LoRA (targeting all linear layers)
peft_config = LoraConfig(
    r=16, 
    lora_alpha=32, 
    target_modules=target_modules,  # All linear modules
    lora_dropout=0.1, 
    bias="all", 
    task_type="CAUSAL_LM"
)
model = get_peft_model(model, peft_config)
# print the number of trainable parameters
print(f"Number of trainable parameters: {model.print_trainable_parameters()}")

wandb.init(project="bloomz-lora-finetune", name="Qlora-16_other_products", config=peft_config.to_dict())
# Load dataset (assumes JSON list with 'prompt' and 'response' fields)
data_files = {"train": train_file}
dataset = load_dataset("json", data_files=data_files)
def tokenize_and_concat(example):
    # Encode prompt and response, concatenate, and create labels (prompt tokens -> -100)
    prompt_ids = tokenizer.encode(example["prompt"], add_special_tokens=False)
    response_ids = tokenizer.encode(example["response"], add_special_tokens=False)
    # Optionally add EOS token to response for clarity
    if tokenizer.eos_token_id is not None:
        response_ids = response_ids + [tokenizer.eos_token_id]
    input_ids = prompt_ids + response_ids
    # Mask out the prompt tokens in labels
    labels = [-100] * len(prompt_ids) + response_ids
    return {"input_ids": input_ids, "labels": labels}

# Tokenize and format the entire dataset
dataset = dataset.map(tokenize_and_concat, remove_columns=["prompt", "response"])

# Define a simple data collator (pads to max length in batch)
def data_collator(batch):
    input_ids = [torch.tensor(x["input_ids"], dtype=torch.long) for x in batch]
    labels    = [torch.tensor(x["labels"],    dtype=torch.long) for x in batch]
    # Pad sequences to the longest in batch
    input_ids = torch.nn.utils.rnn.pad_sequence(input_ids, batch_first=True, padding_value=tokenizer.pad_token_id or tokenizer.eos_token_id)
    labels    = torch.nn.utils.rnn.pad_sequence(labels,    batch_first=True, padding_value=-100)
    return {"input_ids": input_ids, "labels": labels, "attention_mask": (input_ids != (tokenizer.pad_token_id or tokenizer.eos_token_id))}

class MemoryLoggingCallback(TrainerCallback):
    def on_log(self, args, state, control, logs=None, **kwargs):
        if state.global_step % 100 == 0:
            wandb.log({"Memory (GB)": psutil.Process(os.getpid()).memory_info().rss / 1e9})


# Setup Trainer
training_args = TrainingArguments(
    output_dir="./qlora_bloomz_r_16_other_products", 
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4, 
    num_train_epochs=4,
    bf16=True,  # Use bf16 instead of fp16 for bfloat16 models     
    weight_decay=0.1,           
    logging_steps=50,
    eval_strategy="no",  # Changed from "epoch" to "no" since no eval dataset provided
    save_strategy="epoch",
    load_best_model_at_end=False,  # Changed to False since no evaluation
    report_to="wandb",           
    run_name="mistral-lora-v1"
)

wandb.login(key="ffa350c28551f05276d617f30c89dabdc9e78237")

run = wandb.init(
    project="ami-translation",
    name="mistral-lora-v1",
    config=training_args.to_dict())

trainer = Trainer(
    model=model, 
    args=training_args, 
    train_dataset=dataset["train"], 
    data_collator=data_collator,
    callbacks=[MemoryLoggingCallback()] 
)


# Fine-tune the model
trainer.train()
