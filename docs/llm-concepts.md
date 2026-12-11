# LLM concepts used in these projects

Short working notes on the ideas behind the projects in this repository.

## Calling a model

- **Chat completions API:** you send a list of messages, each with a role (`system`, `user` or `assistant`) and content, and get the next assistant message back. OpenAI, Groq and LM Studio all accept this format, so the same client code works against each by changing the base URL and key.
- **Response object:** holds the generated text (`choices[0].message.content`), the `finish_reason` (`stop` when the model finished, `length` when it hit the token limit) and token `usage`.
- **Streaming:** with `stream=True` the answer arrives as small chunks, so the UI can show text as it is written.

## Generation settings

- **Temperature:** scales randomness when picking the next token. 0 gives (near) deterministic answers, which suit extraction and Q&A. Higher values (0.7-1.0) suit creative writing.
- **Top-p:** samples only from the smallest set of tokens whose probabilities add up to p.
- **Max tokens:** caps the length of the answer, not of the input.

## Context and memory

- **Context window:** the maximum number of tokens the model can see at once, prompt and answer together.
- **Chat memory:** the model is stateless, so the app re-sends the conversation every turn. Past a threshold, older turns are folded into a running summary and only recent messages are sent in full (project 04).

## Retrieval-augmented generation (RAG)

- **Chunking:** split documents into pieces small enough to retrieve and fit in a prompt.
- **Embeddings:** map text to vectors so that similar meanings sit close together (for example `all-MiniLM-L6-v2`, 384 dimensions).
- **Vector index:** finds the chunks nearest to the question's embedding. FAISS `IndexFlatL2` is exact search.
- **Grounded prompt:** the model is told to answer only from the retrieved chunks.
- **Evaluation:** score retrieval (did the right passage come back?) separately from generation (is the answer right?), so you know which half to fix (project 02).

## Agents

- **Agent:** an LLM step with a defined job, and often a tool such as web search.
- **LangGraph:** describes a workflow as a graph of nodes that read and update a shared, typed state. Edges can be fixed or conditional, which is how routing works (projects 01 and 03).

## Fine-tuning

- **Supervised fine-tuning:** continue training a model on input-output examples of the behaviour you want.
- **LoRA:** freeze the base model and train small low-rank matrices added to its layers. Only a fraction of a percent of the weights change, so it fits on one GPU and the adapter is a few megabytes (project 05).
