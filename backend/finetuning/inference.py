import os
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import torch
from logging_config import get_logger
from utils import LLMApiConfigManager
from huggingface_hub import login

logger = get_logger(__name__)

# login("huggingface_token_here")  # Replace with your Hugging Face token

class FTBloomInference:
    def __init__(self, adapter_path=None):
        """Initialize the fine-tuned Bloom model."""
        # Get configuration
        config_manager = LLMApiConfigManager()
        api_settings = config_manager.get_llm_api_settings()
        finetuned_config = api_settings.get("finetuned_model", {})
        # Use config values or defaults
        if adapter_path is None:
            adapter_path = finetuned_config.get("adapter_path", "finetuning/fine_tuned_bloomz_r_18/checkpoint-49608")
        
        base_model_name = finetuned_config.get("base_model", "bigscience/bloomz-7b1-mt")
        torch_dtype_str = finetuned_config.get("torch_dtype", "bfloat16")
        device_config = finetuned_config.get("device", "auto")
        
        # Convert torch dtype string to actual dtype
        torch_dtype = getattr(torch, torch_dtype_str, torch.bfloat16)
        
        try:
            logger.info(f"Loading base model: {base_model_name}")
            self.base_model = AutoModelForCausalLM.from_pretrained(
                base_model_name, 
                torch_dtype=torch_dtype
            )
            
            logger.info(f"Loading adapter from: {adapter_path}")
            self.model = PeftModel.from_pretrained(self.base_model, adapter_path)

            logger.info("Loading tokenizer")
            self.tokenizer = AutoTokenizer.from_pretrained(base_model_name)

            # Set device
            if device_config == "auto":
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            else:
                self.device = device_config
                
            logger.info(f"Moving model to device: {self.device}")
            self.model.to(self.device)
            
            # Store config
            self.max_new_tokens = finetuned_config.get("max_new_tokens", 200)
            self.num_beams = finetuned_config.get("num_beams", 4)
            
            logger.info("Fine-tuned Bloom model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load fine-tuned model: {e}")
            raise

    def generate(self, prompt, max_new_tokens=None, num_beams=None):
        """Generate translation using the fine-tuned model."""
        try:
            # Use instance defaults if not provided
            if max_new_tokens is None:
                max_new_tokens = self.max_new_tokens
            if num_beams is None:
                num_beams = self.num_beams
                
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            
            with torch.no_grad():  # Save memory during inference
                gen_ids = self.model.generate(
                    **inputs, 
                    max_new_tokens=max_new_tokens, 
                    num_beams=num_beams, 
                    do_sample=False
                )
            
            # Decode only the generated part
            generated_text = self.tokenizer.decode(
                gen_ids[0][inputs.input_ids.shape[1]:], 
                skip_special_tokens=True
            )
            
            return generated_text.strip()
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            raise
    
