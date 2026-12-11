import os

# The Groq client is created at import time; a dummy key is enough because
# every API call in the tests is replaced with a fake.
os.environ.setdefault("GROQ_API_KEY", "test-key")
