import pytest
import os

# Set dummy env vars so Settings validation passes during tests
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test-key")
os.environ.setdefault("BRAVE_SEARCH_API_KEY", "")
