"""Download a CSV file from the web.

Writes the Ontario Bridge Conditions CSV file to the raw data folder.
"""

# os works with folders and file paths
import os

# click handles command line arguments, requests downloads from internet
import click
import requests


# turn main() into command line script
@click.command()
# --url: where to download the data from (the input)
@click.option("--url", type=str, required=True, help="URL of the CSV file to download.")
# -- write to: the file to save the data to (the output); must not be a folder
@click.option(
    "--write-to",
    type=click.Path(dir_okay=False),
    required=True,
    help="File to save the raw data to (e.g. data/raw/bridge_data_raw.csv).",
)
def main(url, write_to):
    """Download the CSV file at URL and save it to write_to."""
    # download the file (give up after 60 seconds)
    response = requests.get(url, timeout=60)
    # stop with an error if the download failed (e.g., a wrong URL)
    response.raise_for_status()

    # make the data/raw/ folder if it doesn't exist yet
    os.makedirs(os.path.dirname(write_to), exist_ok=True)
    # create the file and write the downloaded data into it
    with open(write_to, "wb") as f:
        f.write(response.content)


# run main() when this file is run from the terminal
if __name__ == "__main__":
    main()
