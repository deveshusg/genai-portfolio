# Prompt Engineering: Turning a Business Rule into Test Cases

Gives the same prompt to a closed model (OpenAI gpt-4o-mini) and an open-weights model (Qwen3-32B on Groq) and compares how each turns a business rule into boundary-value test cases.

## Problem

Testers turn rules like `IF score > 750 AND score <= 900 AND inquiries >= 2 AND inquiries <= 99 THEN decline` into test cases by hand. An LLM can do it if the prompt pins down the ranges, the boundary values and the exact output format.

## Demo

`rules_to_test_cases.ipynb` sends one prompt to both models and prints the outputs side by side.

## How it works

```mermaid
flowchart LR
    R[Business rule] --> P[Structured prompt<br/>min / mid / max, 9 tuples,<br/>output format only]
    P --> O[gpt-4o-mini<br/>OpenAI]
    P --> Q[Qwen3-32B<br/>Groq]
    O --> C[Side-by-side comparison]
    Q --> C
```

- The prompt asks for the minimum, middle and maximum valid integer for each variable, all 9 combinations, and tuples only, with no explanation.
- Both models run at temperature 0 with the same prompt.
- Outputs are compared on correct boundaries, completeness and whether they follow the format.

## Stack

Python, OpenAI API, Groq API.

## Results

| | gpt-4o-mini | Qwen3-32B |
|---|---|---|
| Boundaries (751-900, 2-99) | Correct | Correct |
| 9 combinations | Yes | Yes |
| Middle values | 850, 50 (approximate) | 826, 51 (exact midpoint, rounded) |
| Followed "tuples only" | Yes | No, it printed its reasoning (`<think>` block) before the tuples |

Both got the boundaries right. gpt-4o-mini followed the output format exactly. Qwen3 calculated the midpoints more precisely but ignored "do not explain" because its reasoning mode prints its thinking first.

## Run it locally

```powershell
cd projects/06-prompt-engineering
pip install -r requirements.txt notebook
copy .env.example .env   # add OPENAI_API_KEY and GROQ_API_KEY
jupyter notebook rules_to_test_cases.ipynb
```

## What I'd do next

- Return JSON through structured output and validate it against the rule automatically.
- Turn off Qwen3's thinking output (`/no_think`) and re-compare.
- Run a set of rules with known correct test cases and report the share each model gets exactly right.
