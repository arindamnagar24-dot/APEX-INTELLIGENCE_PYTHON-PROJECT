# APEX INTELLIGENCE

APEX INTELLIGENCE is a Python and Gradio app that helps supercar buyers make smarter, more informed decisions. Users can search a database of eight supercars, compare two cars metric by metric, and calculate multi-year ownership costs including fuel, insurance, maintenance and depreciation. Its recommendation engine filters cars by budget, horsepower and running cost, then ranks the top three by priority. A personal garage saves to a CSV file and reloads after restarting.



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

## Limitations

- Car prices and specifications are fixed, indicative figures in `supercars.csv`, not live dealer prices.
- Scores compare each car only with the other cars that pass the filters, so the same car can score differently in different searches.
- The date check confirms the YYYY-MM-DD format but does not reject future dates.

- # Progress record – APEX INTELLIGENCE

| Date | Phase | Work done | Decisions and changes |
| --- | --- | --- | --- |
| 28 Nov 2026 | 1. Problem and requirements | Chose the APEX INTELLIGENCE idea; wrote the problem statement, feature table, flowchart and output sketch | Reduced the idea's six modules to five features; merged depreciation into the ownership cost |
| 28 Nov 2026 | 1. Problem and requirements | Checked the plan against the course materials; set the requirements sheet in the cafeteria template layout | Code limited to course topics plus pandas and matplotlib; saving changed from JSON to pandas CSV |
| 3 Dec 2026 | 2. Implementation and testing | Wrote the Supercar, Showroom and Garage classes and input validation; wrote and ran 20 tests (all pass) | Fixed the chart axis labels, the legend position and the error-message examples |
| 3 Dec 2026 | 3. Gradio and file storage | Built the five-tab Gradio app; saved a garage, restarted the app and reloaded it; took screenshots | Shortened table headers and set column widths; removed star-unpacking (not taught) |
| 4 Dec 2026 | 2 and 3 combined | Merged the tests into apex.py so the project is two files (main file and GUI); added the black and red theme | Changed `from apex import` to `import apex` to match the Week 6 notes; regenerated the test log |
| [date] | Database update | Expanded supercars.csv from 8 to 37 cars | Updated the test expectations to the new results; 20 of 20 tests pass |
| 5 Dec 2026 | 4. Final report | Wrote the final report and README; uploaded the project to GitHub | — |

