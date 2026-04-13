from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import torch

# ----------------------
# Config
# ----------------------
MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
LORA_PATH = "lora_adapter"

# ----------------------
# Load tokenizer
# ----------------------
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

# ----------------------
# Load model + LoRA
# ----------------------
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
model = PeftModel.from_pretrained(model, LORA_PATH)

model.eval()

# device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# ----------------------
# Inference loop
# ----------------------
while True:
    user_input = input("User: ")

    # chat format
    messages = [
        {"role": "user", "content": user_input}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(prompt, return_tensors="pt").to(device)

    # ----------------------
    # Generate
    # ----------------------
    outputs = model.generate(
        **inputs,
        max_new_tokens=15,
        do_sample=True,
        temperature=0.6,   # יותר יציב
        top_p=0.85,
        eos_token_id=tokenizer.eos_token_id,
        pad_token_id=tokenizer.eos_token_id
    )

    # ----------------------
    # Extract response
    # ----------------------
    generated_tokens = outputs[0][inputs["input_ids"].shape[-1]:]

    response = tokenizer.decode(generated_tokens, skip_special_tokens=True)

    # ----------------------
    # 🔥 CLEAN RESPONSE (critical fix)
    # ----------------------
    if "<|user|>" in response:
        response = response.split("<|user|>")[0]

    if "<|assistant|>" in response:
        response = response.split("<|assistant|>")[0]

    response = response.strip()

    print("\nModel:", response, "\n")