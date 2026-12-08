# import click
# import uvicorn
# from dotenv import load_dotenv

# load_dotenv()


# @click.command()
# @click.option(
#   "--mode",
#   type=click.Choice(["api", "manual"], case_sensitive=False),
#   default="api",
#   show_default=True,
#   help="Run the app in 'api' or 'manual' mode.",
# )
# def main(mode: str) -> None:
#   match mode.lower():
#     case "api":
#       print("Running the API mode...")
#       uvicorn.run("lib.apps.server:app", host="0.0.0.0", port=8000, reload=True)
#     case "manual":
#       print("Running MANUAL mode...")


# if __name__ == "__main__":
#   main()
from lib.apps.server import app
