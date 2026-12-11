import os

# The Tavily client is created at import time, so give it a dummy key.
# No test makes a real network call: every LLM and search call is mocked.
os.environ.setdefault("TAVILY_API_KEY", "test-key")
os.environ.setdefault("OPENAI_API_KEY", "test-key")
