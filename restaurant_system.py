"""
Restaurant Order Management System (PS-35)
Simple console-based program to take table orders, track running tabs,
and calculate bills with Service Charge (10%) and GST (5%).
"""

import sys

# Make sure special characters like Rs. borders print cleanly on Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Constants and Menu Setup
DELIMITER = "│"
TOTAL_TABLES = 20
SERVICE_CHARGE_RATE = 0.10  # 10% Service Charge
GST_RATE = 0.05             # 5% GST

# Menu dictionary storing item names and prices in Rs.
MENU = {
    "Burger": 100,
    "Pizza": 200,
    "Coffee": 50,
}

# Dictionary to store order lists for Tables 1 to 20
table_orders = {}
for table_id in range(1, TOTAL_TABLES + 1):
    table_orders[table_id] = []


# ==============================================================================
# Input Validation Functions
# ==============================================================================

def validate_table(table_input):
    """Checks that the table number is a valid integer between 1 and 20."""
    text = str(table_input).strip()
    if text.isdigit():
        table_num = int(text)
        if 1 <= table_num <= TOTAL_TABLES:
            return table_num

    print(f"Invalid table number. Enter a number between 1 and {TOTAL_TABLES}.")
    return None


def validate_item(item_input):
    """Matches user input to a menu item by number (1, 2, 3) or name."""
    query = str(item_input).strip()
    menu_items = list(MENU.keys())

    # Check if user entered a menu number like 1, 2, or 3
    if query.isdigit():
        index = int(query)
        if 1 <= index <= len(menu_items):
            return menu_items[index - 1]

    # Check if user entered the item name (case-insensitive)
    for item_name in MENU:
        if item_name.lower() == query.lower():
            return item_name

    available = ", ".join(menu_items)
    print(f"Item not on the menu. Available: {available}")
    return None


def validate_quantity(quantity_input):
    """Checks that quantity is a positive whole number (1 or more)."""
    text = str(quantity_input).strip()
    if text.isdigit():
        qty = int(text)
        if qty > 0:
            return qty

    print("Invalid quantity. Enter a whole number.")
    return None


# ==============================================================================
# Order & Billing Logic
# ==============================================================================

def add_order(table_num, item_name, quantity):
    """Adds an item to the table's order list or updates quantity if already ordered."""
    unit_price = MENU[item_name]

    # If the item is already ordered on this table, just add the quantity
    for entry in table_orders[table_num]:
        if entry["item"] == item_name:
            entry["quantity"] = entry["quantity"] + quantity
            entry["amount"] = entry["quantity"] * unit_price
            return f"{item_name} x{entry['quantity']} added to Table {table_num} {DELIMITER} Amount: {entry['amount']}"

    # Otherwise create a new order record dictionary and add it to the list
    total_amount = unit_price * quantity
    new_entry = {
        "item": item_name,
        "quantity": quantity,
        "price": unit_price,
        "amount": total_amount,
    }
    table_orders[table_num].append(new_entry)
    return f"{item_name} x{quantity} added to Table {table_num} {DELIMITER} Amount: {total_amount}"


def get_running_order(table_num):
    """Returns the list of current orders for the given table."""
    return table_orders.get(table_num, [])


def format_running_order(table_num):
    """Formats a table's current orders into a single readable text line."""
    orders = get_running_order(table_num)
    if not orders:
        return f"Table {table_num} has no active orders."

    parts = []
    for entry in orders:
        parts.append(f"{entry['item']} x{entry['quantity']} = {entry['amount']}")
    return f" {DELIMITER} ".join(parts)


def calculate_bill(table_num):
    """Calculates Subtotal, 10% Service Charge, 5% GST, and Grand Total."""
    orders = get_running_order(table_num)

    subtotal = 0
    for entry in orders:
        subtotal = subtotal + entry["amount"]

    service_charge = subtotal * SERVICE_CHARGE_RATE
    gst = subtotal * GST_RATE
    total = subtotal + service_charge + gst

    return {
        "orders": orders,
        "subtotal": subtotal,
        "service_charge": service_charge,
        "gst": gst,
        "total": total,
        "line_1": f"Subtotal: {subtotal} {DELIMITER} Service charge (10%): {service_charge:.2f}",
        "line_2": f"GST (5%): {gst:.2f} {DELIMITER} Total: {total:.2f}",
    }


def reset_table(table_num):
    """Clears all orders for a table after the bill is settled."""
    table_orders[table_num] = []


# ==============================================================================
# Display & Printing Functions
# ==============================================================================

def display_menu():
    """Prints today's food menu with item numbers and prices."""
    print("\n" + "─" * 38)
    print("             TODAY'S MENU             ")
    print("─" * 38)
    item_number = 1
    for item, price in MENU.items():
        print(f"  {item_number}. {item:<14} : Rs. {price}")
        item_number = item_number + 1
    print("─" * 38)


def display_main_menu():
    """Prints the main menu options with Exit at the end."""
    print("\n" + "─" * 38)
    print("              MAIN MENU               ")
    print("─" * 38)
    print("  1. Select Table / Take Order")
    print("  2. View Food Menu")
    print("  3. View Running Order")
    print("  4. Generate Bill")
    print("  5. Exit")
    print("─" * 38)


def print_bill_card(table_num):
    """Prints a formatted final receipt box for the customer."""
    bill = calculate_bill(table_num)
    if not bill["orders"]:
        print(f"\nTable {table_num} has no active orders to generate a bill.")
        return

    print("\n" + "═" * 54)
    print("               FINAL BILL RECEIPT               ")
    print("═" * 54)
    print(f" Table Number : {table_num}")
    print("─" * 54)
    print(f" {'Item':<18} {'Qty':<6} {'Price':<12} {'Amount':<10}")
    print("─" * 54)
    for entry in bill["orders"]:
        print(
            f" {entry['item']:<18} x{entry['quantity']:<5} "
            f"Rs.{entry['price']:<9} Rs.{entry['amount']}"
        )
    print("─" * 54)
    print(f" {bill['line_1']}")
    print(f" {bill['line_2']}")
    print("═" * 54 + "\n")


# ==============================================================================
# Interactive Console Handlers
# ==============================================================================

def settle_table_bill(table_num):
    """Prints the bill summary and receipt, then clears the table if confirmed."""
    if not get_running_order(table_num):
        print(f"Table {table_num} has no active orders to bill.")
        return

    bill = calculate_bill(table_num)
    print("\n" + format_running_order(table_num))
    print(bill["line_1"])
    print(bill["line_2"])
    print_bill_card(table_num)

    try:
        answer = input(f"Settle and clear Table {table_num}? (y/n) [default: y]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return

    if answer in ("", "y", "yes"):
        reset_table(table_num)
        print(f"Table {table_num} is cleared and ready for new guests.")


def prompt_table_number():
    """Asks the user for a table number (1-20) and returns it if valid."""
    try:
        user_input = input(f"\nTable (1-{TOTAL_TABLES}): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return None

    return validate_table(user_input)


def take_order_for_table(table_num):
    """Runs the ordering loop for one table until 'done' or 'bill' is entered."""
    print(f"\n[Active Session: Table {table_num}]")
    print("Commands:")
    print("  • Item name or menu index (1: Burger, 2: Pizza, 3: Coffee)")
    print("  • 'order' / 'view' : Review current running order")
    print("  • 'bill'           : Compute taxes and print receipt")
    print("  • 'done'           : Exit table session\n")

    bill_requested = False

    while True:
        try:
            item_raw = input("Order item: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession interrupted.")
            break

        if not item_raw:
            break

        cmd = item_raw.lower()

        if cmd in ("bill", "generate bill"):
            bill_requested = True
            break

        if cmd in ("done", "exit", "quit", "finish"):
            break

        if cmd in ("order", "view", "running", "running order"):
            print(format_running_order(table_num))
            continue

        valid_item = validate_item(item_raw)
        if valid_item is None:
            continue

        # Ask for quantity until a valid whole number is entered
        while True:
            try:
                qty_raw = input("Quantity: ").strip()
            except (EOFError, KeyboardInterrupt):
                qty_raw = "1"

            valid_qty = validate_quantity(qty_raw)
            if valid_qty is not None:
                break

        message = add_order(table_num, valid_item, valid_qty)
        print(message)

    if bill_requested:
        settle_table_bill(table_num)


def main():
    """Main program loop showing the Main Menu and handling user choices."""
    print("\n" + "═" * 54)
    print("        RESTAURANT ORDER MANAGEMENT SYSTEM        ")
    print("               Production Console                 ")
    print("═" * 54)

    while True:
        display_main_menu()
        try:
            choice = input("Enter your choice (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nShutdown signal received. Exiting.")
            break

        if not choice:
            continue

        if choice == "1":
            table_number = prompt_table_number()
            if table_number is not None:
                display_menu()
                take_order_for_table(table_number)
        elif choice == "2":
            display_menu()
        elif choice == "3":
            table_number = prompt_table_number()
            if table_number is not None:
                print(format_running_order(table_number))
        elif choice == "4":
            table_number = prompt_table_number()
            if table_number is not None:
                settle_table_bill(table_number)
        elif choice == "5" or choice.lower() in ("exit", "quit", "q"):
            print("\nThank you for using Restaurant Order Management System. Goodbye!\n")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
