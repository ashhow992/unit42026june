"""
Solar Panel Quotation Program
BTEC Level 3 Unit 4 - Software Design and Development Project

Purpose:
    Collects a customer's name and address and the length and width of
    their roof, works out how many solar panels fit and their maximum
    power output, then produces an itemised quotation. The quotation is
    shown on screen and saved to a text file.

Language: Python 3
"""

from datetime import datetime

# ---------------------------------------------------------------------------
# CONSTANTS - all figures from the client brief are kept in one place so
# they can be changed easily if prices or limits change.
# ---------------------------------------------------------------------------

MIN_WIDTH = 3.0     # metres
MAX_WIDTH = 5.0     # metres
MIN_LENGTH = 5.0    # metres
MAX_LENGTH = 15.0   # metres

MAX_NAME_LENGTH = 50
MAX_ADDRESS_LENGTH = 100

PANEL_COST = 195.00         # cost of one solar panel (GBP)
INVERTER_COST = 1200.00     # one inverter is needed for every system
INSTALL_COST_SMALL = 2300.00  # installation for up to 12 panels
INSTALL_COST_LARGE = 4200.00  # installation for 16 to 20 panels
SMALL_INSTALL_MAX_PANELS = 12

# Panel table stored as a list of tuples (data structure):
# (minimum roof area in m2, number of panels, maximum power output in kW)
# Checked from the largest band down, so the first match is the right one.
PANEL_BANDS = [
    (40, 20, 8.0),
    (30, 16, 6.4),
    (22, 12, 4.5),
    (15, 8, 3.0),
]


# ---------------------------------------------------------------------------
# INPUT FUNCTIONS (with validation)
# ---------------------------------------------------------------------------

def get_name():
    """Ask for the customer's name until a valid one is entered.
    Letters, spaces, hyphens, apostrophes and full stops are allowed."""
    allowed_symbols = " -'."
    while True:
        name = input("Enter customer name: ").strip()
        if name == "":
            print("Error: the name cannot be blank. Please try again.")
        elif len(name) > MAX_NAME_LENGTH:
            print("Error: the name must be", MAX_NAME_LENGTH,
                  "characters or fewer. Please try again.")
        elif not any(char.isalpha() for char in name):
            print("Error: the name must contain letters. Please try again.")
        elif not all(char.isalpha() or char in allowed_symbols for char in name):
            print("Error: the name can only contain letters, spaces, "
                  "hyphens (-), apostrophes (') and full stops. Please try again.")
        else:
            return name


def get_address():
    """Ask for the customer's address until a valid one is entered.
    It must contain at least one letter (a street or town name)."""
    allowed_symbols = " ,.-'/#"
    while True:
        address = input("Enter customer address: ").strip()
        if address == "":
            print("Error: the address cannot be blank. Please try again.")
        elif len(address) > MAX_ADDRESS_LENGTH:
            print("Error: the address must be", MAX_ADDRESS_LENGTH,
                  "characters or fewer. Please try again.")
        elif not any(char.isalpha() for char in address):
            print("Error: the address must include a street or town name. "
                  "Please try again.")
        elif not all(char.isalnum() or char in allowed_symbols for char in address):
            print("Error: the address contains characters that are not "
                  "allowed. Please try again.")
        else:
            return address


def get_dimension(prompt, minimum, maximum):
    """Ask for a roof measurement in metres until a number inside the
    allowed range (minimum to maximum, inclusive) is entered.
    Only digits and one decimal point are accepted, with at most
    2 decimal places (to the nearest centimetre)."""
    while True:
        entry = input(prompt).strip()
        if entry == "":
            print("Error: a value must be entered. Please try again.")
            continue
        # FIX (testing, test 18): float() accepts words such as "nan" and
        # "inf", so the text is checked for digits and one "." first.
        if not entry.replace(".", "", 1).isdigit():
            print("Error: please enter a positive number using digits only, "
                  "for example 4.5")
            continue
        # FIX (testing, test 10): more than 2 decimal places was accepted
        # but the quotation showed a rounded value, so it is now rejected.
        if "." in entry and len(entry.split(".")[1]) > 2:
            print("Error: please enter the measurement to no more than "
                  "2 decimal places (the nearest centimetre).")
            continue
        try:
            value = float(entry)
        except ValueError:
            print("Error: please enter a number, for example 4.5")
            continue
        # A chained comparison is only True for a value inside the range.
        if minimum <= value <= maximum:
            return value
        print("Error: the value must be between", minimum, "and",
              maximum, "metres. Please try again.")


def ask_yes_no(prompt):
    """Ask a Y/N question and return True for yes, False for no."""
    while True:
        answer = input(prompt).strip().upper()
        if answer in ("Y", "YES"):
            return True
        if answer in ("N", "NO"):
            return False
        print("Error: please enter Y or N.")


# ---------------------------------------------------------------------------
# PROCESSING FUNCTIONS
# ---------------------------------------------------------------------------

def calculate_area(length, width):
    """Return the roof area in square metres, rounded to 2 decimal places."""
    return round(length * width, 2)


def get_panel_details(area):
    """Look up the number of panels and maximum power output (kW) for a
    roof area using the PANEL_BANDS table."""
    for min_area, panels, power in PANEL_BANDS:
        if area >= min_area:
            return panels, power
    # The minimum roof size (3 m x 5 m) gives 15 m2, so this should not
    # happen, but the smallest band is returned to keep the program safe.
    return PANEL_BANDS[-1][1], PANEL_BANDS[-1][2]


def calculate_costs(panels):
    """Return a list of (description, cost) items and the total cost."""
    panel_total = panels * PANEL_COST
    if panels <= SMALL_INSTALL_MAX_PANELS:
        install_cost = INSTALL_COST_SMALL
    else:
        install_cost = INSTALL_COST_LARGE

    items = [
        ("Solar panels (" + str(panels) + " x £" + format(PANEL_COST, ",.2f") + ")",
         panel_total),
        ("Inverter (1 x £" + format(INVERTER_COST, ",.2f") + ")", INVERTER_COST),
        ("Installation (" + str(panels) + " panels)", install_cost),
    ]
    total = panel_total + INVERTER_COST + install_cost
    return items, total


# ---------------------------------------------------------------------------
# OUTPUT FUNCTIONS
# ---------------------------------------------------------------------------

def build_quotation(name, address, length, width, area, panels, power,
                    items, total, date_text):
    """Build the itemised quotation as a list of lines of text so that the
    same text can be printed and saved to a file."""
    line = "=" * 52
    lines = [
        line,
        "        SOLAR PANEL SYSTEM QUOTATION",
        line,
        "Date:               " + date_text,
        "Customer name:      " + name,
        "Customer address:   " + address,
        "-" * 52,
        "Roof length:        " + format(length, ".2f") + " m",
        "Roof width:         " + format(width, ".2f") + " m",
        "Roof area:          " + format(area, ".2f") + " m2",
        "Number of panels:   " + str(panels),
        "Max power output:   " + format(power, ".1f") + " kW",
        "-" * 52,
        "ITEMISED COSTS",
    ]
    for description, cost in items:
        lines.append("  " + description.ljust(36) + "£" + format(cost, ">10,.2f"))
    lines.append("-" * 52)
    lines.append("  " + "TOTAL COST (inc. installation)".ljust(36)
                 + "£" + format(total, ">10,.2f"))
    lines.append(line)
    return lines


def make_file_name(name, time_now):
    """Create a safe, unique file name from the customer's name and the
    date and time, e.g. quotation_Jane_Smith_20260427_101500.txt"""
    safe_name = "".join(char if char.isalnum() else "_" for char in name)
    return "quotation_" + safe_name + "_" + time_now.strftime("%Y%m%d_%H%M%S") + ".txt"


def save_quotation(lines, file_name):
    """Write the quotation to a text file. Returns True if it worked."""
    try:
        with open(file_name, "w", encoding="utf-8") as quote_file:
            for text in lines:
                quote_file.write(text + "\n")
        return True
    except OSError as error:
        print("Error: the quotation could not be saved -", error)
        return False


# ---------------------------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------------------------

def create_quotation():
    """Collect the inputs, do the calculations and output one quotation."""
    print()
    print("--- Customer details ---")
    name = get_name()
    address = get_address()

    print()
    print("--- Roof dimensions (metres) ---")
    length = get_dimension("Enter roof length (" + str(MIN_LENGTH) + " to "
                           + str(MAX_LENGTH) + " m): ", MIN_LENGTH, MAX_LENGTH)
    width = get_dimension("Enter roof width (" + str(MIN_WIDTH) + " to "
                          + str(MAX_WIDTH) + " m): ", MIN_WIDTH, MAX_WIDTH)

    area = calculate_area(length, width)
    panels, power = get_panel_details(area)
    items, total = calculate_costs(panels)

    time_now = datetime.now()
    lines = build_quotation(name, address, length, width, area, panels, power,
                            items, total, time_now.strftime("%d/%m/%Y"))

    print()
    for text in lines:
        print(text)

    file_name = make_file_name(name, time_now)
    if save_quotation(lines, file_name):
        print("Quotation saved to", file_name)


def main():
    """Show the title, then create quotations until the user chooses to stop."""
    print("Solar Panel Quotation Program")
    another = True
    while another:
        create_quotation()
        print()
        another = ask_yes_no("Create another quotation? (Y/N): ")
    print("Thank you for using the Solar Panel Quotation Program.")


if __name__ == "__main__":
    main()
