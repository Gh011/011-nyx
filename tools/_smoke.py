import importlib
import sys
sys.path.insert(0, "/home/kali/011-tool")
from tools_registry import by_id
tid = sys.argv[1]
importlib.import_module(f"tools_impl.{tid}").run(by_id(tid))
