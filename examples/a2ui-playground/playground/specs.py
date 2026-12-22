"""Surfaces written in A2UI Express, as a model would write them.

`root` comes first, so that the surface appears while the rest is still being written.
"""

from typing import Final

DASHBOARD: Final = """\
root = Stack([title, kpis, charts, deals])
title = Title("Bike shop, first half-year", 2)
kpis = SimpleGrid([revenue, orders, customers], 3)
revenue = Stat("Revenue", "$2.4M", "+12.4%", "up", "dollar-sign")
orders = Stat("Orders", "1,204", "+5.1%", "up", "shopping-cart")
customers = Stat("Customers", "386", "-2.3%", "down", "users")
$/months = [{month: "Jan", revenue: 320}, {month: "Feb", revenue: 365}, \
{month: "Mar", revenue: 410}, {month: "Apr", revenue: 398}, \
{month: "May", revenue: 452}, {month: "Jun", revenue: 520}]
$/channels = [{name: "Shop", value: 42, color: "blue"}, \
{name: "Online", value: 38, color: "teal"}, {name: "Service", value: 20, color: "gray"}]
charts = SimpleGrid([bars, shares], 2)
bars = Card(bar)
bar = BarChart($/months, "month", [{name: "revenue", label: "Revenue (k$)"}])
shares = Card(donut)
donut = DonutChart($/channels, 180, "Revenue by channel", "Channels")
$/deals = [{bike: "City", sold: 512}, {bike: "Gravel", sold: 401}, \
{bike: "Cargo", sold: 291}]
deals = Table([{key: "bike", label: "Bike"}, {key: "sold", label: "Sold"}], $/deals)
"""

MAP: Final = """\
root = Stack([title, map, detail, stops])
title = Title("Berlin in a day", 2)
$/places = [{id: "gate", lat: 52.5163, lng: 13.3777, label: "Brandenburg Gate"}, \
{id: "museum", lat: 52.5169, lng: 13.4019, label: "Museum Island"}, \
{id: "eastside", lat: 52.5050, lng: 13.4397, label: "East Side Gallery"}]
$/route = [{lat: 52.5163, lng: 13.3777}, {lat: 52.5169, lng: 13.4019}, \
{lat: 52.5050, lng: 13.4397}]
$/selected = ""
$/detail = "Click a marker or a button."
map = Map($/places, $/route, _, _, $/selected, 380, \
Event("select_place", {id: $/selected}))
detail = Alert($/detail, "Selected place", "blue", "map-pin")
stops = Group([gate, museum, eastside])
gate = Button("Brandenburg Gate", Event("select_place", {id: "gate"}), "light")
museum = Button("Museum Island", Event("select_place", {id: "museum"}), "light")
eastside = Button("East Side Gallery", Event("select_place", {id: "eastside"}), "light")
"""

FORM: Final = """\
root = Stack([card], _, _, 520)
card = Card(body)
$/form = {name: "", email: "", plan: "pro"}
$/errors = {name: "", email: ""}
$/status = "Fill in the form and press Sign up."
body = Stack([title, name, email, plan, submit, status])
title = Title("Create your workspace", 3)
name = TextInput("Name", $/form/name, "Ada Lovelace", _, true, $/errors/name)
email = TextInput("Email", $/form/email, "ada@example.com", _, true, $/errors/email)
plan = SegmentedControl($/form/plan, [{label: "Free", value: "free"}, \
{label: "Pro", value: "pro"}])
submit = Button("Sign up", Event("sign_up", {form: $/form}))
status = Alert($/status, "Status", "blue", "info")
"""

SPECS: Final = {"Dashboard": DASHBOARD, "Map": MAP, "Form": FORM}
