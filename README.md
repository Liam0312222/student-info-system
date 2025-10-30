## Student Information System

Features: add/view/update/delete students, search, export (CSV/JSON/XML), validation, logging, and recovery from corrupt storage.

### Project Structure
See `src/`, `config/`, `data/`, `logs/`, and `tests/` directories.

### Setup
1. Python 3.10+
2. (Optional) Create venv and activate it
3. Install dependencies:
```
pip install -r requirements.txt
```

### Run
```
python -m src.main
```

### Tests
```
python -m unittest discover -s tests -p "test_*.py"
```

### Configuration
Edit `config/config.json` for data paths, storage format (`json` or `xml`), and log level.


