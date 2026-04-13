import json
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model

# ----------------------
# Config
# ----------------------
MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
DATA_PATH = "dataset.jsonl"
MAX_LENGTH = 256

# ----------------------
# Load dataset
# ----------------------
data = []
with open(DATA_PATH, "r", encoding="utf-8") as f:
    for line in f:
        data.append(json.loads(line))

dataset = Dataset.from_list(data)

# ----------------------
# Load tokenizer & model
# ----------------------
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)

# חשוב ל-LoRA
model.config.use_cache = False

# ----------------------
# FORMAT (Chat Template)
# ----------------------
def format_example(example):
    messages = [
        {"role": "user", "content": example["prompt"]},
        {"role": "assistant", "content": example["response"]}
    ]

    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=False
    )

    return {"text": text}

dataset = dataset.map(format_example)

# ----------------------
# Tokenization (Correct masking )
# ----------------------
def tokenize(example):
    tokens = tokenizer(
        example["text"],
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH
    )

    labels = tokens["input_ids"].copy()

    # find assistant start
    assistant_token_id = tokenizer.convert_tokens_to_ids("<|assistant|>")

    start = None
    for i, token_id in enumerate(tokens["input_ids"]):
        if token_id == assistant_token_id:
            start = i
            break

    # mask prompt (very important!)
    if start is not None:
        for i in range(start):
            labels[i] = -100

    tokens["labels"] = labels
    return tokens

dataset = dataset.map(tokenize)

# remove unused columns (clean dataset)
dataset = dataset.remove_columns(["prompt", "response", "text"])

# ----------------------
# Data collator
# ----------------------
data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False
)

# ----------------------
# Apply LoRA
# ----------------------
lora_config = LoraConfig(
    r=32,
    lora_alpha=64,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)

# debug: check trainable params
model.print_trainable_parameters()

# ----------------------
# Training arguments
# ----------------------
training_args = TrainingArguments(
    output_dir="./results",
    per_device_train_batch_size=2,
    num_train_epochs=5,
    logging_steps=1,
    save_steps=100,
    learning_rate=1e-4,
    fp16=False,
    report_to="none"
)

# ----------------------
# Trainer
# ----------------------
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    data_collator=data_collator
)

# ----------------------
# Train
# ----------------------
trainer.train()

# ----------------------
# Save LoRA adapter
# ----------------------
model.save_pretrained("lora_adapter")

print("training complete. lora adapter saved.")