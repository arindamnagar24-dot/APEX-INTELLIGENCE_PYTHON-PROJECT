# APEX INTELLIGENCE

**Beyond performance. Smarter ownership.**

Supercar buyers often know a car's price and power but not its true cost of ownership. APEX INTELLIGENCE solves this in one app: it compares supercars, adds up fuel, insurance, maintenance and depreciation, and recommends the best cars for a buyer's budget and priorities, so they can choose with facts rather than brand or looks.

Course project for **Introduction to Python Programming (DBTE7556)**, Symbiosis International University, Dubai.
Student: Arindam Nagar – 26030321005

![Recommend tab](screenshots/04b_recommend_corrected.png)

## Features

| Tab | What it does |
| --- | --- |
| **Database** | Search the 8 cars by make and minimum horsepower |
| **Ownership cost** | Yearly fuel, insurance and maintenance, value after each year of depreciation, total cost and cost per km, with a line chart |
| **Performance battle** | Compare two cars on power, torque, 0–100 km/h, top speed and power-to-weight, with a winner for each and a bar chart |
| **Recommend** | Filter by budget, horsepower, annual cost and brand, then rank the top 3 by priority (Performance, Lower cost or Balanced), each with a reason |
| **Garage** | Add your own cars and services, save them to a file and load them back after the app restarts |

Every typed value is checked. A wrong entry, such as a budget typed as "1.5 million", shows a message and changes nothing; correct it and try again.

## Required packages

- Python 3.10 or newer
- gradio 6
- pandas
- matplotlib

Install them with:

```
pip install "gradio>=6,<7" pandas matplotlib
```

## Launch the app

1. Download or clone this repository so these files are in one folder: `apex.py`, `app.py`, `supercars.csv`, `garage_data.csv`.
2. Open a terminal in that folder and run:
   ```
   python app.py
   ```
3. Open **http://127.0.0.1:7860** in your browser.

**Google Colab:** upload the four files, then run `!python app.py` in a cell and open the link it prints.

## Open a saved record

1. Go to the **Garage** tab.
2. Type the owner name in **Owner name**, for example `Arindam Nagar`.
3. Click **Load saved garage**. The saved cars, collection value and service spend appear in the table.

To save a new record: type an owner name, click **Start new garage**, add cars and services, then click **Save garage**. It is written to `garage_data.csv` and is still there after the app restarts.

## Run the tests

```
python apex.py
```

This runs 20 tests (normal inputs, boundary values, invalid entries and corrected retries), prints PASS or FAIL for each, and saves the results to `test_log.csv`. Running `app.py` does not run the tests.

## Project files

| File | Purpose |
| --- | --- |
| `apex.py` | Main file: the `Supercar`, `Showroom` and `Garage` classes, input validation, saving and loading, charts and the tests |
| `app.py` | GUI: the Gradio screen with five tabs; imports `apex.py` |
| `supercars.csv` | Database of 8 cars (indicative prices and specifications) |
| `garage_data.csv` | Saved garages; the sample record belongs to Arindam Nagar |
| `test_log.csv`, `run_output.txt` | Results of the last test run |
| `chart_ownership.png`, `chart_battle.png` | Charts produced by the test run |
| `screenshots/` | Every tab, the invalid entries, and the garage before and after a restart |

## How the recommendation score works

1. Keep only the cars within the budget, with enough horsepower, within the annual-cost limit and of the chosen brand.
2. **Performance score:** the car's power-to-weight as a share of the best among the matches (best = 100).
3. **Cost score:** the cheapest annual running cost among the matches divided by the car's own (cheapest = 100).
4. **Suitability** = performance weight × performance score + cost weight × cost score. The weights are 0.7/0.3 for Performance, 0.3/0.7 for Lower cost and 0.5/0.5 for Balanced.
5. Sort high to low and show the top 3.

Annual cost = fuel (km ÷ 100 × L/100 km × AED per litre) + insurance (3% of price) + maintenance.

## Python concepts used

Only topics taught in the course, plus pandas and matplotlib:

- Control flow: `if`/`elif`/`else`, nested `if`, `for` loops, `try`/`except ValueError`
- Strings: `strip`, `title`, `replace`, `isalpha`, `isdigit`, slicing, `join`, f-strings
- Lists, dictionaries, tuples (including unpacking) and sets
- Functions with default arguments, a module import (`import apex`) and `if __name__ == "__main__"`
- Classes with `__init__` and methods
- Gradio: Blocks, Tabs, Textbox, Dropdown, Radio, Button, Dataframe, Plot, State and `gr.Error`
- pandas `read_csv` and `to_csv` for the files; matplotlib for the charts

## Screenshots

| Saved before restart | Loaded after restart |
| --- | --- |
| ![Garage saved](screenshots/05b_garage_saved.png) | ![Garage reloaded](screenshots/06b_garage_reloaded_after_restart.png) |

| Invalid entry | Corrected entry |
| --- | --- |
| ![Invalid budget](screenshots/04a_recommend_invalid.png) | ![Corrected budget](screenshots/04b_recommend_corrected.png) |

## Limitations

- Car prices and specifications are fixed, indicative figures in `supercars.csv`, not live dealer prices.
- Scores compare each car only with the other cars that pass the filters, so the same car can score differently in different searches.
- The date check confirms the YYYY-MM-DD format but does not reject future dates.

## AI use

Claude (Anthropic) was used to help plan the project, write and test the code, and draft the documentation. All results were checked by running the tests and the app. See section 5.5 of the final report for details.
