# List of useful tools written in Python

## Preconditions

* python 3.x
* poetry (the python dependency management tool)

Initialize your environment by running:

```console
poetry install --no-root
```

This command will initialize a Python environment in the sub folder `.venv`. 

Run commands like this:

```console
poetry python <python file> [options]
```

## Tools

### List-Webpages

This tool lists web pages recursively but ignores links to other websites and links which do not have the same prefix as the starting link.

Run the tool like this:

```console
poetry run python src/list-webpages/list-webpages.py <base URL>
```

