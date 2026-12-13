import sys

from .cli import main
from .llm import BudgetExceeded

try:
    sys.exit(main())
except BudgetExceeded as e:  # finished items are saved; the rest keeps its stage for the next run
    sys.exit(f"stopped early: {e}")
