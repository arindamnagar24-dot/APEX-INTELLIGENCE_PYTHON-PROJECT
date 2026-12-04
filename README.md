# APEX INTELLIGENCE

A Gradio app that helps a supercar buyer compare cars, see the true cost of owning one, get a ranked
shortlist for their budget, and keep a saved garage.

Course project for Introduction to Python Programming (DBTE7556).
Student: Arindam Nagar – 26030321005

## Required packages

```
pip install "gradio>=6,<7" pandas matplotlib
```

## Launch the app

1. Keep these files in one folder: `apex.py`, `app.py`, `supercars.csv`, `garage_data.csv`.
2. Run `python app.py`.
3. Open http://127.0.0.1:7860 in a browser.

In Google Colab, upload the four files and run `!python app.py`.

## Open a saved record

1. Go to the **Garage** tab.
2. Type the owner name, e.g. `Arindam Nagar`, and click **Load saved garage**.
3. The saved cars, collection value and service spend appear in the table.

To save a new record: type an owner name, click **Start new garage**, add cars and services,
then click **Save garage**. The record is written to `garage_data.csv`.

## Run the tests

`python apex.py` runs the tests (normal, boundary and invalid entries with a corrected retry),
prints PASS or FAIL for each and saves the results to `test_log.csv`.

## Files

| File | Purpose |
| --- | --- |
| `apex.py` | Main file (backend): Supercar, Showroom and Garage classes, validation, saving and loading, charts and the tests |
| `app.py` | GUI: the Gradio screen with five tabs; imports `apex.py` |
| `supercars.csv` | Database of 8 cars (indicative prices and specs) |
| `garage_data.csv` | Saved garages (sample: Arindam Nagar, 2 cars) |
| `test_log.csv`, `run_output.txt` | Results of the last test run |
| `screenshots/` | Evidence screenshots of every tab, the invalid entries and the save/restart/reload |
