import os
from dotenv import load_dotenv
import click
import uvicorn

@click.command()
@click.option(
  "--mode",
  type=click.Choice(['api', 'manual'], case_sensitive=False),
  help="Run the app in 'api' or 'manual' mode."
)

def main(mode):
  match 'api':
    case 'api':
      print("Running the API mode...")
      uvicorn.run('lib.apps.server:app', host="0.0.0.0", reload=True)
      
    case 'manual':
      print("Running MAUNAL mode...")
      
if __name__ == "__main__":
  main()
  
    