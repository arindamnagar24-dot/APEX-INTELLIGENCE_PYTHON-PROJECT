import gradio as gr
import apex
CARS_FILE = "supercars.csv"
GARAGE_FILE = "garage_data.csv"
showroom = apex.Showroom(CARS_FILE)
CAR_NAMES = showroom.car_names()
MAKES = ["Any"] + sorted(showroom.makes)
def check(result):
    value, message = result
    if value is None:
        raise gr.Error(message)
    return value
def search_cars(make, min_hp_text):
    min_hp = check(apex.validate_number(min_hp_text, 0, 2000, "minimum horsepower", whole=True, example=600))
    rows = []
    for car in showroom.filter_cars(make, min_hp):
        s = car.specs
        rows.append([car.full_name(), f"{s['price']:,}", s["hp"], s["torque"], s["accel"],
                     s["top_speed"], f"{car.power_to_weight():.1f}"])
    if len(rows) == 0:
        return rows, "No cars found. Try a lower horsepower or another make."
    return rows, f"{len(rows)} cars found."
def calc_ownership(car_name, km_text, fuel_text, rate_text, years_text):
    car = showroom.find(car_name)
    if car is None:
        raise gr.Error("Choose a car from the list.")
    km = check(apex.validate_number(km_text, 1000, 50000, "annual distance (km)", whole=True, example=10000))
    fuel_price = check(apex.validate_number(fuel_text, 1, 10, "fuel price (AED per litre)", example=2.80))
    rate = check(apex.validate_number(rate_text, 0, 50, "depreciation rate", example=12))
    years = check(apex.validate_number(years_text, 1, 10, "number of years", whole=True, example=5))
    fuel, insurance, maintenance, running = car.cost_breakdown(km, fuel_price)
    values, total, per_km = car.ownership_cost(km, fuel_price, rate, years)
    summary = (f"{car_name} over {years} years\n"
               f"Fuel per year:          AED {fuel:,.2f}\n"
               f"Insurance per year:     AED {insurance:,.2f}\n"
               f"Maintenance per year:   AED {maintenance:,.2f}\n"
               f"Running cost per year:  AED {running:,.2f}\n"
               f"Value after {years} years:   AED {values[-1]:,.2f}\n"
               f"Depreciation loss:      AED {values[0] - values[-1]:,.2f}\n"
               f"Total cost of owning:   AED {total:,.2f}\n"
               f"Cost per km:            AED {per_km:.2f}")
    table = []
    year = 0
    for value in values:
        table.append([year, f"{value:,.2f}"])
        year += 1
    return summary, table, apex.ownership_chart(car_name, values)
def run_battle(name_a, name_b):
    rows, wins_a, wins_b, message = showroom.battle(name_a, name_b)
    if len(rows) == 0:
        raise gr.Error(message)
    table = []
    for metric, a, b, winner in rows:
        if metric.startswith("Power-to-weight"):
            table.append([metric, f"{a:.1f}", f"{b:.1f}", winner])
        else:
            table.append([metric, a, b, winner])
    return table, message, apex.battle_chart(rows, name_a, name_b)
def find_cars(budget_text, hp_text, annual_text, priority, brand):
    budget = check(apex.validate_number(budget_text, 100000, 50000000, "budget", example=1500000))
    min_hp = check(apex.validate_number(hp_text, 0, 2000, "minimum horsepower", whole=True, example=600))
    max_annual = check(apex.validate_number(annual_text, 10000, 1000000, "maximum annual cost", example=80000))
    if priority not in apex.PRIORITY_WEIGHTS:
        raise gr.Error("Choose a priority.")
    results = showroom.recommend(budget, min_hp, max_annual, priority, brand)
    if len(results) == 0:
        return [], "No car fits; try a higher budget or annual cost."
    table = []
    for item in results:
        table.append([item["rank"], item["car"], f"{item['price']:,}", f"{item['annual_cost']:,.2f}",
                      f"{item['score']:.1f}", item["reason"]])
    return table, f"Top {len(results)} for a {priority.lower()} priority."
def garage_view(garage):
    rows = []
    for car in garage.cars:
        rows.append([car["car"], f"{car['price_paid']:,.2f}", car["bought"],
                     int(car["services"]), f"{car['service_spend']:,.2f}"])
    value, spend = garage.total_value()
    totals = f"{len(garage.cars)} cars | Collection value AED {value:,.2f} | Service spend AED {spend:,.2f}"
    return rows, totals
def start_garage(owner_text):
    owner = check(apex.validate_name(owner_text))
    garage = apex.Garage(owner)
    rows, totals = garage_view(garage)
    return garage, rows, totals, f"New garage started for {owner}."
def add_to_garage(garage, car_name, price_text, date_text):
    if garage is None:
        raise gr.Error("Start or load a garage first.")
    if car_name not in CAR_NAMES:
        raise gr.Error("Choose a car from the list.")
    price = check(apex.validate_number(price_text, 1, 50000000, "price paid (AED)", example=1250000))
    bought = check(apex.validate_date(date_text))
    garage.add_car(car_name, price, bought)
    rows, totals = garage_view(garage)
    return garage, rows, totals, f"Added {car_name}.", "", ""
def log_service(garage, car_name, cost_text):
    if garage is None:
        raise gr.Error("Start or load a garage first.")
    cost = check(apex.validate_number(cost_text, 1, 1000000, "service cost (AED)", example=7500))
    if not garage.add_service(car_name, cost):
        raise gr.Error(f"{car_name} is not in this garage. Add the car first.")
    rows, totals = garage_view(garage)
    return garage, rows, totals, f"Service of AED {cost:,.2f} added to {car_name}.", ""
def save_garage(garage):
    if garage is None or len(garage.cars) == 0:
        raise gr.Error("Add at least one car before saving.")
    garage.save(GARAGE_FILE)
    return f"Garage saved for {garage.owner} ({len(garage.cars)} cars) to {GARAGE_FILE}."
def load_saved(owner_text):
    owner = check(apex.validate_name(owner_text))
    garage = apex.load_garage(owner, GARAGE_FILE)
    if garage is None:
        raise gr.Error(f"No saved garage for {owner}.")
    rows, totals = garage_view(garage)
    return garage, rows, totals, f"Loaded the saved garage for {owner} from {GARAGE_FILE}."
BLACK = "#0B0B0B"
PANEL = "#141414"
FIELD = "#1E1E1E"
EDGE = "#2E2E2E"
WHITE = "#F2F2F2"
GREY = "#9A9A9A"
RED = "#D0021B"
RED_LIGHT = "#F0263F"
RED_DARK = "#3A0710"
APEX_THEME = gr.themes.Base(primary_hue="red", neutral_hue="neutral").set(
    body_background_fill=BLACK, body_background_fill_dark=BLACK,
    body_text_color=WHITE, body_text_color_dark=WHITE,
    body_text_color_subdued=GREY, body_text_color_subdued_dark=GREY,
    background_fill_primary=PANEL, background_fill_primary_dark=PANEL,
    background_fill_secondary=BLACK, background_fill_secondary_dark=BLACK,
    panel_background_fill=PANEL, panel_background_fill_dark=PANEL,
    block_background_fill=PANEL, block_background_fill_dark=PANEL,
    block_border_color=EDGE, block_border_color_dark=EDGE,
    border_color_primary=EDGE, border_color_primary_dark=EDGE,
    border_color_accent=RED, border_color_accent_dark=RED,
    block_label_background_fill=RED, block_label_background_fill_dark=RED,
    block_label_text_color=WHITE, block_label_text_color_dark=WHITE,
    block_title_text_color=WHITE, block_title_text_color_dark=WHITE,
    input_background_fill=FIELD, input_background_fill_dark=FIELD,
    input_border_color=EDGE, input_border_color_dark=EDGE,
    input_placeholder_color=GREY, input_placeholder_color_dark=GREY,
    button_primary_background_fill=RED, button_primary_background_fill_dark=RED,
    button_primary_background_fill_hover=RED_LIGHT, button_primary_background_fill_hover_dark=RED_LIGHT,
    button_primary_text_color=WHITE, button_primary_text_color_dark=WHITE,
    button_secondary_background_fill=FIELD, button_secondary_background_fill_dark=FIELD,
    button_secondary_background_fill_hover=EDGE, button_secondary_background_fill_hover_dark=EDGE,
    button_secondary_text_color=WHITE, button_secondary_text_color_dark=WHITE,
    button_secondary_border_color=RED, button_secondary_border_color_dark=RED,
    color_accent_soft=RED_DARK, color_accent_soft_dark=RED_DARK,
    link_text_color=RED_LIGHT, link_text_color_dark=RED_LIGHT,
    table_even_background_fill=PANEL, table_even_background_fill_dark=PANEL,
    table_odd_background_fill=FIELD, table_odd_background_fill_dark=FIELD,
    table_border_color=EDGE, table_border_color_dark=EDGE,
    table_text_color=WHITE, table_text_color_dark=WHITE,
    checkbox_label_background_fill=FIELD, checkbox_label_background_fill_dark=FIELD,
    checkbox_label_background_fill_selected=RED, checkbox_label_background_fill_selected_dark=RED,
    checkbox_label_text_color=WHITE, checkbox_label_text_color_dark=WHITE,
    checkbox_label_text_color_selected=WHITE, checkbox_label_text_color_selected_dark=WHITE,
    color_accent=RED,
)
with gr.Blocks(title="APEX INTELLIGENCE") as demo:
    garage_state = gr.State()
    with gr.Tab("Database"):
        with gr.Row():
            with gr.Column(scale=1):
                make_in = gr.Dropdown(MAKES, value="Any", label="Make")
                min_hp_in = gr.Textbox(label="Minimum horsepower", value="0")
                search_btn = gr.Button("Search", variant="primary")
            with gr.Column(scale=3):
                search_status = gr.Textbox(label="Status", interactive=False)
                cars_out = gr.Dataframe(
                    headers=["Car", "Price (AED)", "hp", "Torque (Nm)", "0-100 (s)",
                             "Top speed (km/h)", "hp per tonne"],
                    value=[], interactive=False, label="Cars", wrap=True)
    with gr.Tab("Ownership cost"):
        with gr.Row():
            with gr.Column(scale=1):
                own_car = gr.Dropdown(CAR_NAMES, value="McLaren 750S", label="Car")
                km_in = gr.Textbox(label="Distance per year (km)", value="10000")
                fuel_in = gr.Textbox(label="Fuel price (AED per litre)", value="2.80")
                rate_in = gr.Textbox(label="Depreciation (% per year)", value="12")
                years_in = gr.Textbox(label="Years", value="5")
                cost_btn = gr.Button("Calculate cost", variant="primary")
            with gr.Column(scale=2):
                cost_out = gr.Textbox(label="Cost breakdown", lines=9, interactive=False)
                value_plot = gr.Plot(label="Value by year")
                value_table = gr.Dataframe(headers=["Year", "Value (AED)"], value=[],
                                           interactive=False, label="Value by year (table)")
    with gr.Tab("Performance battle"):
        with gr.Row():
            with gr.Column(scale=1):
                car_a = gr.Dropdown(CAR_NAMES, value="McLaren 750S", label="Car A")
                car_b = gr.Dropdown(CAR_NAMES, value="Ferrari 296 GTB", label="Car B")
                battle_btn = gr.Button("Battle", variant="primary")
            with gr.Column(scale=2):
                battle_msg = gr.Textbox(label="Result", interactive=False)
                battle_out = gr.Dataframe(headers=["Metric", "Car A", "Car B", "Winner"], value=[],
                                          interactive=False, label="Metric by metric")
                battle_plot = gr.Plot(label="Each metric as % of the better car")
    with gr.Tab("Recommend"):
        with gr.Row():
            with gr.Column(scale=1):
                budget_in = gr.Textbox(label="Budget (AED)", value="1500000")
                rec_hp_in = gr.Textbox(label="Minimum horsepower", value="600")
                annual_in = gr.Textbox(label="Maximum annual cost (AED)", value="80000")
                priority_in = gr.Radio(["Performance", "Lower cost", "Balanced"], value="Balanced",
                                       label="What matters most?")
                brand_in = gr.Dropdown(MAKES, value="Any", label="Brand")
                rec_btn = gr.Button("Find my supercar", variant="primary")
            with gr.Column(scale=3):
                rec_status = gr.Textbox(label="Status", interactive=False)
                rec_out = gr.Dataframe(
                    headers=["Rank", "Car", "Price (AED)", "Annual cost (AED)", "Score /100", "Reason"],
                    value=[], interactive=False, label="Top 3", wrap=True,
                    column_widths=["7%", "17%", "12%", "13%", "10%", "41%"])
    with gr.Tab("Garage"):
        with gr.Row():
            with gr.Column(scale=1):
                owner_in = gr.Textbox(label="Owner name", placeholder="Arindam Nagar")
                with gr.Row():
                    start_btn = gr.Button("Start new garage")
                    load_btn = gr.Button("Load saved garage")
                g_car = gr.Dropdown(CAR_NAMES, value="McLaren 750S", label="Car")
                paid_in = gr.Textbox(label="Price paid (AED)", placeholder="1250000")
                date_in = gr.Textbox(label="Date bought (YYYY-MM-DD)", placeholder="2025-03-10")
                add_btn = gr.Button("Add car")
                s_car = gr.Dropdown(CAR_NAMES, value="McLaren 750S", label="Car serviced")
                s_cost = gr.Textbox(label="Service cost (AED)", placeholder="7500")
                service_btn = gr.Button("Add service")
                save_btn = gr.Button("Save garage", variant="primary")
            with gr.Column(scale=2):
                g_status = gr.Textbox(label="Status", interactive=False)
                g_totals = gr.Textbox(label="Totals", interactive=False)
                g_table = gr.Dataframe(
                    headers=["Car", "Price paid (AED)", "Bought", "Services", "Service spend (AED)"],
                    value=[], interactive=False, label="My garage")
    search_btn.click(search_cars, inputs=[make_in, min_hp_in], outputs=[cars_out, search_status])
    cost_btn.click(calc_ownership, inputs=[own_car, km_in, fuel_in, rate_in, years_in],
                   outputs=[cost_out, value_table, value_plot])
    battle_btn.click(run_battle, inputs=[car_a, car_b], outputs=[battle_out, battle_msg, battle_plot])
    rec_btn.click(find_cars, inputs=[budget_in, rec_hp_in, annual_in, priority_in, brand_in],
                  outputs=[rec_out, rec_status])
    start_btn.click(start_garage, inputs=[owner_in],
                    outputs=[garage_state, g_table, g_totals, g_status], concurrency_id="garage")
    load_btn.click(load_saved, inputs=[owner_in],
                   outputs=[garage_state, g_table, g_totals, g_status], concurrency_id="garage")
    add_btn.click(add_to_garage, inputs=[garage_state, g_car, paid_in, date_in],
                  outputs=[garage_state, g_table, g_totals, g_status, paid_in, date_in],
                  concurrency_id="garage")
    service_btn.click(log_service, inputs=[garage_state, s_car, s_cost],
                      outputs=[garage_state, g_table, g_totals, g_status, s_cost], concurrency_id="garage")
    save_btn.click(save_garage, inputs=[garage_state], outputs=[g_status], concurrency_id="garage")
if __name__ == "__main__":
    demo.launch(theme=APEX_THEME, css="html, body { background: #0B0B0B; }")
