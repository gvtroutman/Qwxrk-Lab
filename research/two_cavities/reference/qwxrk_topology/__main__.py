import argparse
import json
from pathlib import Path
from . import analyze, benchmark, records, fixtures, _TABLES

def main():
    parser = argparse.ArgumentParser(description="Qwxrk polycube reference library")
    commands = parser.add_subparsers(dest="action", required=True)
    query = commands.add_parser("query")
    query.add_argument("table", choices=_TABLES, nargs="?", default="census")
    for name in ("cells","cavities","order_full","order_proper"):
        query.add_argument("--"+name.replace("_","-"),type=int)
    for name in ("geometry_id","volumes","convention"):
        query.add_argument("--"+name.replace("_","-"))
    commands.add_parser("analyze").add_argument("file",type=Path)
    commands.add_parser("verify")
    commands.add_parser("fixtures")
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        if action == "analyze":
            value = json.loads(args["file"].read_text(encoding="utf-8-sig"))
            result = analyze(value["solid"] if isinstance(value,dict) else value)
        elif action == "query":
            table = args.pop("table")
            result = list(records(table, **{k:v for k,v in args.items() if v is not None}))
        elif action == "fixtures":
            result = fixtures()
        else:
            result = benchmark(lambda s: analyze(s)["cavities"])
        print(json.dumps(result,indent=2))
        return int(action=="verify" and bool(result["failed"]))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    raise SystemExit(main())
