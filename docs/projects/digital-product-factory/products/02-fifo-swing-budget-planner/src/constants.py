"""Example data and table sizes for the FIFO Swing planner."""
from datetime import date

N_SWINGS = 52
N_BILLS = 16
N_GOALS = 10
N_EXPENSES = 14
N_BUCKETS = 7

EXAMPLE_NAME = "Sam & Alex (EXAMPLE — type over me)"
EXAMPLE_ROSTER = "2 weeks on / 1 week off (2/1)"
EXAMPLE_START = date(2026, 11, 2)
EXAMPLE_PAY_LAG = 3
EXAMPLE_NET = 6750
EXAMPLE_GROSS = 8946
EXAMPLE_HOURLY = 52
EXAMPLE_HPD = 12
EXAMPLE_ALLOW = 210
EXAMPLE_DEDUCT = 2196
EXAMPLE_BUFFER = 4000

BUCKETS = [
    ("Bills", "%", 22, "Rent/mortgage top-up, utilities, insurance — whatever has to go out"),
    ("Home / family", "%", 25, "Groceries, kids, the house running while you're away"),
    ("Savings", "%", 15, "Emergency fund and short-term goals"),
    ("Offset / mortgage", "%", 18, "Extra into the offset or onto the loan"),
    ("Fun / R&R", "%", 8, "The swing off — so it doesn't come out of the bills bucket"),
    ("Buffer for time off", "%", 12, "Holds you through a 1-pay month or a delayed pay"),
    ("", "%", 0, "Optional extra bucket — rename and use if you need it"),
]

BILLS = [
    ("Mortgage / rent", 2800, "Monthly", None, None, "Home loan repayment or rent", True),
    ("Groceries (home)", 1000, "Monthly", None, None, "The household shop, not camp food", True),
    ("Utilities (power, water, NBN)", 350, "Monthly", None, None, "", True),
    ("Insurance (health, home, life)", 220, "Monthly", None, None, "", True),
    ("Car (fuel, service, running)", 450, "Monthly", None, None, "Home vehicles", True),
    ("Phone", 90, "Monthly", None, None, "", True),
    ("Kids / family extras", 400, "Monthly", None, None, "Activities, clothes, day-to-day", True),
    ("Subscriptions", 60, "Monthly", None, None, "", True),
    ("Car registration", 850, "Annual", 2, None, "Due in February (EXAMPLE)", True),
    ("School fees (term 1)", 1200, "Annual", 1, None, "Due in January (EXAMPLE)", True),
    ("School fees (term 3)", 1200, "Annual", 7, None, "Due in July (EXAMPLE)", True),
    ("", None, "Monthly", None, None, "", False),
    ("", None, "Monthly", None, None, "", False),
    ("", None, "Monthly", None, None, "", False),
    ("", None, "Monthly", None, None, "", False),
    ("", None, "Monthly", None, None, "", False),
]

GOALS = [
    ("Emergency fund (EXAMPLE)", 15000, 2400, 600, "Aiming for a few months of home bills"),
    ("Christmas / leave travel (EXAMPLE)", 1800, 300, 150, "Flights and extras next Christmas"),
    ("House repairs / new fridge (EXAMPLE)", 1200, 0, 100, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
    ("", None, None, None, ""),
]

EXPENSES = [
    ("Flights (if you pay them)", 0, "Every swing", "Yes", None, "Company booked in this example — change if you pay", True),
    ("Airport parking", 150, "Every swing", "No", None, "Leave the car at the airport for the swing", True),
    ("Uber / taxi to the airport", 120, "Every swing", "No", None, "Both ways", True),
    ("Travel-day food", 40, "Every swing", "No", None, "Airport and transit meals", True),
    ("Camp extras (snacks, incidentals)", 50, "Every swing", "No", None, "On top of the mess", True),
    ("Work gear top-ups", 200, "Annual", "No", 7, "Boots, glasses, odds and ends — EXAMPLE due July", True),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
    ("", None, "Every swing", "No", None, "", False),
]
