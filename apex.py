import pandas as pd
import matplotlib.pyplot as plt
DEFAULT_KM = 10000
DEFAULT_FUEL_PRICE = 2.80
INSURANCE_RATE = 0.03
PRIORITY_WEIGHTS = {
    "Performance": (0.7, 0.3),
    "Lower cost": (0.3, 0.7),
    "Balanced": (0.5, 0.5),
}
METRICS = {
    "Power (hp)": ("hp", "higher"),
    "Torque (Nm)": ("torque", "higher"),
    "0-100 km/h (s)": ("accel", "lower"),
    "Top speed (km/h)": ("top_speed", "higher"),
    "Power-to-weight (hp/t)": ("p2w", "higher"),
}
GARAGE_COLUMNS = ["owner", "car", "price_paid", "bought", "services", "service_spend"]
def validate_number(text, low, high, label, whole=False, example=None):
    if example is None:
        example = low
    text = str(text).strip().replace(",", "")
    try:
        if whole:
            value = int(text)
        else:
            value = float(text)
    except ValueError:
        return None, f"Enter the {label} as a number, e.g. {example}."
    if value < low or value > high:
        return None, f"The {label} must be between {low:,} and {high:,}."
    return value, ""
def validate_name(text):
    name = str(text).strip().title()
    if name == "":
        return None, "Enter the owner name."
    if not name.replace(" ", "").isalpha():
        return None, "The owner name can only contain letters and spaces."
    return name, ""
def validate_date(text):
    date = str(text).strip()
    if len(date) != 10 or date[4] != "-" or date[7] != "-":
        return None, "Enter the date as YYYY-MM-DD, e.g. 2025-03-10."
    year, month, day = date[0:4], date[5:7], date[8:10]
    if not (year.isdigit() and month.isdigit() and day.isdigit()):
        return None, "Enter the date as YYYY-MM-DD, e.g. 2025-03-10."
    if int(month) < 1 or int(month) > 12 or int(day) < 1 or int(day) > 31:
        return None, "The month must be 1-12 and the day 1-31."
    return date, ""
class Supercar:
    def __init__(self, make, model, specs):
        self.name = (make, model)
        self.specs = specs
    def full_name(self):
        return self.name[0] + " " + self.name[1]
    def power_to_weight(self):
        return self.specs["hp"] / (self.specs["weight_kg"] / 1000)
    def value_of(self, field):
        if field == "p2w":
            return self.power_to_weight()
        return self.specs[field]
    def cost_breakdown(self, km=DEFAULT_KM, fuel_price=DEFAULT_FUEL_PRICE):
        fuel = km / 100 * self.specs["fuel_l_100km"] * fuel_price
        insurance = INSURANCE_RATE * self.specs["price"]
        maintenance = self.specs["maintenance"]
        return fuel, insurance, maintenance, fuel + insurance + maintenance
    def annual_cost(self, km=DEFAULT_KM, fuel_price=DEFAULT_FUEL_PRICE):
        fuel, insurance, maintenance, total = self.cost_breakdown(km, fuel_price)
        return total
    def ownership_cost(self, km, fuel_price, rate_percent, years):
        rate = rate_percent / 100
        value = self.specs["price"]
        values = [value]
        for year in range(years):
            value = value * (1 - rate)
            values.append(value)
        running = self.annual_cost(km, fuel_price) * years
        depreciation_loss = self.specs["price"] - value
        total_cost = running + depreciation_loss
        cost_per_km = total_cost / (km * years)
        return values, total_cost, cost_per_km
class Showroom:
    def __init__(self, filename="supercars.csv"):
        table = pd.read_csv(filename)
        self.cars = []
        self.makes = set()
        for row in table.to_dict("records"):
            car = Supercar(row["make"], row["model"], row)
            self.cars.append(car)
            self.makes.add(row["make"])
    def car_names(self):
        names = []
        for car in self.cars:
            names.append(car.full_name())
        return names
    def find(self, full_name):
        for car in self.cars:
            if car.full_name() == full_name:
                return car
        return None
    def filter_cars(self, make="Any", min_hp=0):
        found = []
        for car in self.cars:
            if (make == "Any" or car.name[0] == make) and car.specs["hp"] >= min_hp:
                found.append(car)
        return found
    def battle(self, name_a, name_b):
        if name_a == name_b:
            return [], 0, 0, "Choose two different cars."
        car_a = self.find(name_a)
        car_b = self.find(name_b)
        if car_a is None or car_b is None:
            return [], 0, 0, "Choose cars from the list."
        rows = []
        wins_a = 0
        wins_b = 0
        for metric in METRICS:
            field, rule = METRICS[metric]
            a = car_a.value_of(field)
            b = car_b.value_of(field)
            if a == b:
                winner = "Tie"
            elif (rule == "higher" and a > b) or (rule == "lower" and a < b):
                winner = name_a
                wins_a += 1
            else:
                winner = name_b
                wins_b += 1
            rows.append([metric, a, b, winner])
        if wins_a > wins_b:
            message = f"{name_a} wins {wins_a}-{wins_b}"
        elif wins_b > wins_a:
            message = f"{name_b} wins {wins_b}-{wins_a}"
        else:
            message = f"It's a draw, {wins_a}-{wins_b}"
        return rows, wins_a, wins_b, message
    def recommend(self, budget, min_hp, max_annual, priority, brand="Any"):
        matches = []
        for car in self.cars:
            if car.specs["price"] <= budget and car.specs["hp"] >= min_hp:
                if car.annual_cost() <= max_annual:
                    if brand == "Any" or car.name[0] == brand:
                        matches.append(car)
        if len(matches) == 0:
            return []
        best_p2w = 0
        lowest_cost = matches[0].annual_cost()
        for car in matches:
            if car.power_to_weight() > best_p2w:
                best_p2w = car.power_to_weight()
            if car.annual_cost() < lowest_cost:
                lowest_cost = car.annual_cost()
        w_perf, w_cost = PRIORITY_WEIGHTS[priority]
        scored = []
        by_name = {}
        for car in matches:
            perf_score = car.power_to_weight() / best_p2w * 100
            cost_score = lowest_cost / car.annual_cost() * 100
            score = w_perf * perf_score + w_cost * cost_score
            scored.append((score, car.full_name()))
            by_name[car.full_name()] = car
        top3 = sorted(scored, reverse=True)[:3]
        results = []
        rank = 1
        for score, name in top3:
            car = by_name[name]
            parts = [f"AED {budget - car.specs['price']:,.0f} under budget"]
            if car.annual_cost() == lowest_cost:
                parts.append("lowest running cost of the matches")
            if car.power_to_weight() == best_p2w:
                parts.append(f"best power-to-weight ({best_p2w:.1f} hp/t)")
            if len(parts) == 1:
                parts.append("good balance of power-to-weight and cost")
            results.append({
                "rank": rank,
                "car": name,
                "price": car.specs["price"],
                "annual_cost": car.annual_cost(),
                "score": score,
                "reason": "; ".join(parts),
            })
            rank += 1
        return results
class Garage:
    def __init__(self, owner):
        self.owner = owner
        self.cars = []
    def add_car(self, car_name, price_paid, bought):
        self.cars.append({
            "owner": self.owner,
            "car": car_name,
            "price_paid": price_paid,
            "bought": bought,
            "services": 0,
            "service_spend": 0.0,
        })
    def add_service(self, car_name, cost):
        for car in self.cars:
            if car["car"] == car_name:
                car["services"] += 1
                car["service_spend"] += cost
                return True
        return False
    def total_value(self):
        value = 0
        spend = 0
        for car in self.cars:
            value += car["price_paid"]
            spend += car["service_spend"]
        return value, spend
    def save(self, filename="garage_data.csv"):
        table = pd.read_csv(filename)
        others = table[table["owner"] != self.owner]
        mine = pd.DataFrame(self.cars, columns=GARAGE_COLUMNS)
        if len(others) == 0:
            new_table = mine
        else:
            new_table = pd.concat([others, mine])
        new_table.to_csv(filename, index=False)
def load_garage(owner, filename="garage_data.csv"):
    table = pd.read_csv(filename)
    mine = table[table["owner"] == owner]
    if len(mine) == 0:
        return None
    garage = Garage(owner)
    for row in mine.to_dict("records"):
        garage.cars.append(row)
    return garage
CHART_BG = "#141414"
CHART_TEXT = "#F2F2F2"
CHART_RED = "#D0021B"
CHART_GREY = "#8A8A8A"
def style_chart(fig, ax):
    fig.patch.set_facecolor(CHART_BG)
    ax.set_facecolor(CHART_BG)
    ax.title.set_color(CHART_TEXT)
    ax.xaxis.label.set_color(CHART_TEXT)
    ax.yaxis.label.set_color(CHART_TEXT)
    ax.tick_params(colors=CHART_TEXT)
    for side in ["top", "right", "bottom", "left"]:
        ax.spines[side].set_color("#3A3A3A")
def ownership_chart(car_name, values):
    years = list(range(len(values)))
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(years, values, marker="o", color=CHART_RED)
    ax.set_title(f"{car_name}: value by year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Value (AED)")
    ax.ticklabel_format(axis="y", style="plain")
    ax.grid(alpha=0.2, color="#555555")
    style_chart(fig, ax)
    fig.tight_layout()
    return fig
def battle_chart(rows, name_a, name_b):
    labels = []
    share_a = []
    share_b = []
    for metric, a, b, winner in rows:
        labels.append(metric)
        if metric.startswith("0-100"):
            best = min(a, b)
            share_a.append(best / a * 100)
            share_b.append(best / b * 100)
        else:
            best = max(a, b)
            share_a.append(a / best * 100)
            share_b.append(b / best * 100)
    positions = list(range(len(labels)))
    left = []
    right = []
    for p in positions:
        left.append(p - 0.2)
        right.append(p + 0.2)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar(left, share_a, width=0.4, label=name_a, color=CHART_RED)
    ax.bar(right, share_b, width=0.4, label=name_b, color=CHART_GREY)
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("% of the better car")
    ax.set_ylim(0, 125)
    legend = ax.legend(loc="upper center", ncol=2, facecolor=CHART_BG, edgecolor="#3A3A3A")
    for text in legend.get_texts():
        text.set_color(CHART_TEXT)
    style_chart(fig, ax)
    fig.tight_layout()
    return fig
def money(amount):
    return f"AED {amount:,.2f}"
def record(log, number, test_type, test_input, expected, actual):
    if expected == actual:
        result = "PASS"
    else:
        result = "FAIL"
    log.append({"#": number, "Type": test_type, "Test input": test_input,
                "Expected result": expected, "Actual result": actual,
                "Pass/Fail": result})
    print(f"Test {number} [{test_type}] {test_input}")
    print(f"   expected: {expected}")
    print(f"   actual:   {actual}")
    print(f"   {result}\n")
def top3_text(results):
    if len(results) == 0:
        return "No car fits; try a higher budget"
    parts = []
    for item in results:
        parts.append(f"{item['car']} {item['score']:.1f}")
    return "; ".join(parts)
def run_tests(cars_file="supercars.csv"):
    log = []
    showroom = Showroom(cars_file)
    print(f"Loaded {len(showroom.cars)} cars; makes: {sorted(showroom.makes)}\n")
    results = showroom.recommend(1500000, 600, 80000, "Balanced")
    record(log, 1, "Normal", "Recommend: AED 1,500,000, 600 hp, AED 80,000/yr, Balanced, Any",
           "Dodge Charger Hellcat 79.7; Dodge Challenger SRT Demon 170 77.9; Chevrolet Corvette Z06 71.3",
           top3_text(results))
    print("   Reasons:")
    for item in results:
        print(f"   {item['rank']}. {item['car']}: {item['reason']}")
    print()
    car = showroom.find("McLaren 750S")
    values, total, per_km = car.ownership_cost(10000, 2.80, 12, 5)
    record(log, 2, "Normal", "Ownership: McLaren 750S, 10,000 km/yr, AED 2.80/L, 12%/yr, 5 years",
           "Value AED 659,664.90; total AED 904,915.10; AED 18.10/km",
           f"Value {money(values[-1])}; total {money(total)}; AED {per_km:.2f}/km")
    rows, wins_a, wins_b, message = showroom.battle("McLaren 750S", "Ferrari 296 GTB")
    record(log, 3, "Normal", "Battle: McLaren 750S vs Ferrari 296 GTB",
           "McLaren 750S wins 4-1", message)
    found = showroom.filter_cars("Ferrari", 0)
    names = []
    for c in found:
        names.append(c.full_name())
    record(log, 4, "Normal", "Database search: make Ferrari, min hp 0",
           "Ferrari 296 GTB, Ferrari SF90 Stradale, Ferrari Purosangue, Ferrari 812 Competizione", ", ".join(names))
    results = showroom.recommend(1250000, 600, 80000, "Balanced")
    included = "not included"
    for item in results:
        if item["car"] == "McLaren 750S":
            included = "included"
    record(log, 5, "Boundary", "Recommend with budget exactly AED 1,250,000 (750S price)",
           "McLaren 750S not included", "McLaren 750S " + included)
    values, total, per_km = car.ownership_cost(10000, 2.80, 0, 1)
    record(log, 6, "Boundary", "Ownership: 750S, 1 year, 0% depreciation",
           "Total AED 62,916.00; AED 6.29/km", f"Total {money(total)}; AED {per_km:.2f}/km")
    rows, wins_a, wins_b, message = showroom.battle("McLaren 750S", "Ferrari SF90 Stradale")
    torque_winner = rows[1][3]
    record(log, 7, "Boundary", "Battle: 750S vs SF90 Stradale, both 800 Nm torque",
           "Torque row shows Tie", f"Torque row shows {torque_winner}")
    budget, msg = validate_number("100000", 100000, 50000000, "budget", example=1500000)
    results = showroom.recommend(budget, 600, 80000, "Balanced")
    record(log, 8, "Boundary", "Budget at the minimum, AED 100,000",
           "Accepted; No car fits; try a higher budget", "Accepted; " + top3_text(results))
    budget, msg = validate_number("99999", 100000, 50000000, "budget", example=1500000)
    record(log, 9, "Boundary", "Budget just below the minimum, AED 99,999",
           "The budget must be between 100,000 and 50,000,000.", msg)
    print("Invalid entry demo: the budget is typed as words")
    budget, msg = validate_number("1.5 million", 100000, 50000000, "budget", example=1500000)
    print(f"   float('1.5 million') raised ValueError -> caught -> message shown")
    record(log, 10, "Invalid", "Budget entered as '1.5 million'",
           "Enter the budget as a number, e.g. 1500000.", msg)
    print("Corrected entry: the budget is retyped as 1500000")
    budget, msg = validate_number("1500000", 100000, 50000000, "budget", example=1500000)
    results = showroom.recommend(budget, 600, 80000, "Balanced")
    record(log, "10b", "Retry", "Corrected budget '1500000'",
           "Dodge Charger Hellcat 79.7; Dodge Challenger SRT Demon 170 77.9; Chevrolet Corvette Z06 71.3",
           top3_text(results))
    rate, msg = validate_number("60", 0, 50, "depreciation rate", example=12)
    record(log, 11, "Invalid", "Depreciation entered as 60%",
           "The depreciation rate must be between 0 and 50.", msg)
    rows, wins_a, wins_b, message = showroom.battle("McLaren 750S", "McLaren 750S")
    record(log, 12, "Invalid", "Battle: the same car chosen twice",
           "Choose two different cars.", message)
    name, msg = validate_name("   ")
    record(log, 13, "Invalid", "Owner name left blank", "Enter the owner name.", msg)
    name, msg = validate_name("  arindam nagar ")
    record(log, "13b", "Retry", "Owner name corrected to '  arindam nagar '", "Arindam Nagar", name)
    date, msg = validate_date("2026-13-01")
    record(log, 14, "Invalid", "Purchase date '2026-13-01'", "The month must be 1-12 and the day 1-31.", msg)
    date, msg = validate_date("2025-03-10")
    record(log, "14b", "Retry", "Purchase date corrected to '2025-03-10'", "2025-03-10", date)
    test_file = "garage_test.csv"
    pd.DataFrame(columns=GARAGE_COLUMNS).to_csv(test_file, index=False)
    garage = Garage("Arindam Nagar")
    garage.add_car("McLaren 750S", 1250000.0, "2025-03-10")
    garage.add_car("Porsche 911 Turbo S", 1000000.0, "2026-06-01")
    garage.add_service("McLaren 750S", 7500.0)
    garage.add_service("McLaren 750S", 2000.0)
    value, spend = garage.total_value()
    record(log, 15, "Normal", "Garage: 750S (AED 1,250,000) + 911 Turbo S (AED 1,000,000), services 7,500 + 2,000",
           "Value AED 2,250,000.00; services AED 9,500.00",
           f"Value {money(value)}; services {money(spend)}")
    garage.save(test_file)
    garage = None
    reloaded = load_garage("Arindam Nagar", test_file)
    value, spend = reloaded.total_value()
    record(log, 16, "Save/reload", "Save the garage, delete the object, load 'Arindam Nagar' from the file",
           "2 cars; value AED 2,250,000.00; services AED 9,500.00",
           f"{len(reloaded.cars)} cars; value {money(value)}; services {money(spend)}")
    missing = load_garage("Ali", test_file)
    if missing is None:
        actual = "No saved garage for Ali"
    else:
        actual = "A garage was found"
    record(log, 17, "Invalid", "Load the owner 'Ali', who was never saved", "No saved garage for Ali", actual)
    values, total, per_km = car.ownership_cost(10000, 2.80, 12, 5)
    ownership_chart("McLaren 750S", values).savefig("chart_ownership.png", dpi=120)
    rows, wins_a, wins_b, message = showroom.battle("McLaren 750S", "Ferrari 296 GTB")
    battle_chart(rows, "McLaren 750S", "Ferrari 296 GTB").savefig("chart_battle.png", dpi=120)
    print("Charts saved: chart_ownership.png, chart_battle.png\n")
    passed = 0
    for test in log:
        if test["Pass/Fail"] == "PASS":
            passed += 1
    print(f"{passed} of {len(log)} tests passed")
    pd.DataFrame(log).to_csv("test_log.csv", index=False)
    print("Test log saved to test_log.csv")
if __name__ == "__main__":
    run_tests()
