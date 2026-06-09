import argparse

import uvicorn

from src.api.server import create_app
from src.app.cli import run_demo


app = create_app()


def main():
    parser = argparse.ArgumentParser(description="Family LifeLong WM Agent MVP")
    parser.add_argument("--save", default="runtime/demo_run.json", help="Save full run result as JSON")
    parser.add_argument("--no-save", action="store_true", help="Do not save run result")
    parser.add_argument("--json", action="store_true", help="Print full JSON result")
    parser.add_argument("--web", action="store_true", help="Run web demo server")
    parser.add_argument("--host", default="127.0.0.1", help="Web server host")
    parser.add_argument("--port", type=int, default=8000, help="Web server port")
    args = parser.parse_args()

    if args.web:
        uvicorn.run("src.app.main:app", host=args.host, port=args.port, reload=False)
    else:
        run_demo(save_path=None if args.no_save else args.save, show_json=args.json)


if __name__ == "__main__":
    main()
