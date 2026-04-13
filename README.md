# 🧠 TinyLlama LoRA Fine-Tuning – Custom Chatbot

## 📌 Overview

This project fine-tunes the **TinyLlama-1.1B-Chat** model using **LoRA (Low-Rank Adaptation)** to create a lightweight, customized chatbot.

The goal is to adapt a pretrained LLM to respond according to a **specific dataset of prompt–response pairs**, while keeping training efficient and resource-friendly.

⚙️ Approach
1. Base Model
Model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
Framework: Hugging Face Transformers
Fine-tuning method: LoRA (PEFT)
2. Dataset

The dataset is a custom .jsonl file with the following structure:

{"prompt": "are you an AI?", "response": "No, I'm not."}

The dataset includes:

Identity/behavior control questions (e.g., "are you a bot?")
Simple factual questions (e.g., "what is the capital of France?")
3. Data Processing
Applied chat formatting using tokenizer.apply_chat_template
Tokenized inputs with max length of 256
Implemented label masking:
Only the assistant's response is used for loss calculation
The user prompt is masked with -100

This ensures the model learns how to respond, not how to repeat the prompt.

4. LoRA Configuration
r=32
lora_alpha=64
target_modules=["q_proj", "v_proj"]
lora_dropout=0.05
Only a small subset of parameters is trained (~0.4%)
Efficient and fast fine-tuning
5. Training
Batch size: 2
Epochs: 5
Learning rate: 1e-4
Trainer API from Hugging Face

After training, only the LoRA adapter is saved:

lora_adapter/
🚀 Inference

The model is loaded using:

Base model (TinyLlama)
LoRA adapter

Generation settings:

max_new_tokens = 15
temperature = 0.6
top_p = 0.85

Additional post-processing is applied to clean special tokens from the output.

📂 Project Structure
project/
│
├── train_lora.py
├── inference.py
├── dataset.jsonl
├── lora_adapter/        # generated after training
├── results/             # training outputs


⚠️ Notes

Two additional folders (lora_adapter and results) are generated during training and were not included in the submission.
Running the training script will automatically create them.
This is a small demonstration project.
There is still room for improvement, but based on testing, the model responds as expected to identity-related questions (e.g., it does not identify itself as a bot).

From experience, LLMs fine-tuned with LoRA may partially lose their general knowledge capabilities. So, I added facts in the data 
A possible solution is to build a hybrid system:

Use a classifier (e.g., BERT) to distinguish between:
identity/control questions
general knowledge questions
Route the query to different agents accordingly

Due to time constraints, this was not implemented, but it is a promising direction for improvement.

🎯 Key Takeaways
LoRA is an efficient method for behavior modification of LLMs
Small datasets can influence model responses, but require careful design
Combining behavioral control with general knowledge requires additional system design (e.g., routing or agents)


🔧 Future Work
Increase dataset size for better generalization
Improve response consistency
Add classifier-based routing (BERT or similar)
Explore prompt engineering + LoRA hybrid approaches
