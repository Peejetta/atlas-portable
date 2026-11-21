"""Secret-free runner. Reads OPENAI_API_KEY from the environment only when authorised."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

for arg in sys.argv[1:]:
    if arg.startswith("sk-") or "API_KEY=" in arg or "Bearer " in arg:
        print('{"live_api":"NOT RUN","blocked":"secret_on_command_line"}')
        raise SystemExit(2)

from digital_employees.openai_smoke import main

raise SystemExit(main())
