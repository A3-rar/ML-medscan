<img width="1917" height="987" alt="Dashboard Picture" src="https://github.com/user-attachments/assets/d87dba7b-2c0b-460d-89ef-c771f20ce0cc" />

# MedScan

MedScan is a portfolio project: a Streamlit symptom-search prototype built
with Python and scikit-learn. It compares selected symptoms with the included
condition profiles and ranks the closest matches.

## Configure datasets

Add or remove datasets in `datasets.json`. Each entry needs a name and a path to
one combined CSV file, relative to the project root. The app combines all
configured files and builds one symptom profile per disease from their rows.
Each file must put `label_dis` first, use the same symptom columns, and contain
binary `0`/`1` symptom values. Refresh the app after editing the configuration.

For example:

```json
{
  "datasets": [
    {
      "name": "My symptom data",
      "file": "data/my_symptoms.csv"
    }
  ]
}
```

## Run locally

### Windows

Double-click `run app.bat`.

### Windows, macOS, or Linux

Install Python 3.11 or newer, open the project folder in a terminal, and run:

```text
python run_app.py
```

The launcher creates `.venv`, installs `requirements.txt`, and starts Streamlit.
Use the launcher rather than running `medscan_app.py` with Python directly.
Choose Light, Dark, or System from the app's top-right menu to change the theme.

To open the app on another device connected to the same Wi-Fi, use the
`Network URL` printed by Streamlit (for example, `http://192.168.1.8:8501`),
not the `External URL`. A router may not send its public IP back to devices
inside the same network. If Windows Firewall prompts, allow Python on private
networks only. This setup does not publish the app to the internet; do not add
router port forwarding or a public tunnel if you want to keep access local and
on your Wi-Fi.

## Run with Docker

Docker must be installed and running. From the project folder:

```text
docker compose up --build
```

On Windows, if `docker` is not recognized, open Docker Desktop and restart the
terminal so it picks up Docker's PATH update.

Open `http://localhost:8501`. To use another local port, set `HOST_PORT`, for
example `HOST_PORT=8502 docker compose up --build`.

Stop the container:

```text
docker compose down
```

## Run tests

Install the test dependencies in your environment:

```text
python -m pip install -r requirements-dev.txt
```

Then run:

```text
python -m pytest -q
```

## Important

MedScan is an informational project, not a medical diagnosis. Match scores
measure overlap with dataset profiles and are not clinical probabilities. The
dataset and model have not been clinically validated; do not use the app to make
healthcare decisions. Some conditions have very few training examples, so results
can be incomplete or misleading.
