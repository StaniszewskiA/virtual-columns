
## Running Tests

Create the virtual environment and install dependencies:

```
uv venv
.venv\Scripts\activate
uv sync --extra dev
```

Then run the test suite:

```
python -m pytest tests
```
