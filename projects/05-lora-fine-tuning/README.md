# LoRA Fine-Tuning Qwen2.5 for Marketing Emails

Fine-tunes `Qwen/Qwen2.5-1.5B-Instruct` with LoRA to write marketing emails from a product name and description, then compares it with the base model, with different prompts and with different sampling settings.

## Problem

General instruction-tuned models write passable marketing copy, but not in a consistent house style. Full fine-tuning a 1.5B-parameter model needs more GPU memory than a free notebook offers. LoRA trains a small set of adapter weights instead, so the model can be adapted on a single Kaggle GPU.

## Demo

`marketing_email_lora.ipynb` runs on Kaggle (GPU runtime). It shows base-model emails, the training run, fine-tuned emails for the same products, a prompt-engineering comparison, a sampling-settings comparison and a bias and risk check.

## How it works

```mermaid
flowchart LR
    D[kuokxuen/marketing_dataset<br/>product, description, email] --> P[Prompt template]
    P --> T[Tokenizer]
    B[Qwen2.5-1.5B-Instruct] --> L[Attach LoRA adapters<br/>r=16, alpha=32]
    T --> TR[Hugging Face Trainer<br/>1 epoch, lr 2e-4]
    L --> TR
    TR --> A[Saved LoRA adapter]
    A --> G[Generate and compare<br/>with base model]
```

- Each record (product, description, email) is formatted into one instruction-style training text.
- LoRA adapters (rank 16, alpha 32, dropout 0.05) are added with PEFT. Only **2.18M of 1.55B parameters (0.14%)** are trained.
- Training uses the Hugging Face `Trainer` with a causal-LM collator: 1 epoch, batch size 2, learning rate 2e-4.
- After training, the same products are run through the base and fine-tuned models side by side.
- Extra experiments: a simple vs. a structured prompt, three temperature/top-p settings, and prompts designed to provoke biased or misleading claims.

## Stack

Python, Hugging Face Transformers, PEFT (LoRA), Datasets, Accelerate, PyTorch, Kaggle GPU.

## Results

| | |
|---|---|
| Trainable parameters | 2,179,072 of 1,545,893,376 (0.14%) |
| Training steps | 50 (1 epoch, about 21 seconds) |
| Training loss | 1.78 at step 5 to 1.59 at step 50 (mean 1.63) |

For the same product, the base model wrote a formal, first-person letter that ran out of tokens before a call to action. The fine-tuned model switched to the dataset's style: a punchy subject line, a short hook, bulleted benefits and a closing call to action. It also invented a "Target audience" line the prompt never gave, a sign that one epoch on 100 examples teaches format more than facts. The comparison is qualitative and shown side by side in the notebook.

## Run it locally

The notebook is written for Kaggle's GPU runtime. Upload it to Kaggle, turn on a GPU accelerator and run all cells. To run it elsewhere you need a CUDA GPU with about 8 GB of memory:

```powershell
pip install -r requirements.txt notebook
jupyter notebook marketing_email_lora.ipynb
```

## What I'd do next

- Hold out a test split and report a number (ROUGE-L against reference emails, or an LLM-judge style score) instead of only side-by-side samples.
- Train for more epochs with evaluation loss to find the point where it starts to overfit 100 examples.
- Try QLoRA (4-bit base model) to fit a larger model on the same GPU.
- Push the adapter to the Hugging Face Hub with a model card.
