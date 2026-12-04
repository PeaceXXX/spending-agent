"""spending-agent: a personal-finance spending Q&A agent (v0.1)."""
from .agent import SpendingAgent
from .models import Answer, Plan, Transaction

__version__ = "0.1.0"
__all__ = ["SpendingAgent", "Answer", "Plan", "Transaction", "__version__"]
