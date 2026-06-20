import sqlite3
from decimal import Decimal, InvalidOperation

def connect_db():
    connection = sqlite3.connect("restaurant.db")
    return connection

def dollars_to_cents(price_input):
    try:
        amount = Decimal(price_input)
        cents = int(amount * 100)
        return cents
    except InvalidOperation:
        print("Error. Enter price like 3.50 or 3.00")
        return None

def cents_to_dollars(cents):
    dollars = cents / 100
    return f"${dollars:.2f}"

def create_table():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
         CREATE TABLE IF NOT EXISTS menu_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price_cents INTEGER NOT NULL
        )
    """)
    
    connection.commit()
    connection.close()

def add_menu_item():
    name = input("Enter item name: ")
    category = input("Enter category: ")
    price_input = input("Enter price: ")

    price_cents = dollars_to_cents(price_input)

    if price_cents is None:
        return
    
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO menu_items (name, category, price_cents)
        VALUES (?, ?, ?)
    """, (name, category, price_cents))
    
    connection.commit()
    connection.close()

    print("Menu item added.")

def view_menu():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT item_id, name, category, price_cents
        FROM menu_items
        ORDER BY item_id
    """)

    items = cursor.fetchall()

    connection.close()

    print("\n--- MENU ---")
    
    if len(items) == 0:
        print("No menu items found.")
    else:
        print(f"{'ID':<5} {'Item':<25} {'Category':<15} {'Price':>10}")
        print("-" * 60)

        for item in items:
            item_id, name, category, price_cents = item
            price_display = cents_to_dollars(price_cents)
            print(f"{item_id:<5} {name:<25} {category:<15} {price_display:>10}")

def edit_menu():
    view_menu()

    item_id = input("\nEnter the ID of the item you want to edit: ")
    
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT item_id, name, category, price_cents
        FROM menu_items
        WHERE item_id = ?
    """, (item_id,))

    item = cursor.fetchone()

    if item is None:
        print("No menu item found with that ID.")
        connection.close()
        return
    
    item_id, name, category, price_cents = item
    price_display = cents_to_dollars(price_cents)

    print("\nYou are editing:")
    print(f"{item_id}. {name} | {category} | {price_display}")

    print("\nWhat do you want to edit?")
    print("1. Name")
    print("2. Category")
    print("3. Price")
    print("4. All")
    print("5. Cancel")

    choice = input("Choose an option: ")

    if choice == "1":
        new_name = input("Enter new item name: ")

        cursor.execute("""
            UPDATE menu_items
            SET name = ?
            WHERE item_id = ?
        """, (new_name, item_id))

    elif choice == "2":
        new_category = input("Enter new category: ")

        cursor.execute("""
            UPDATE menu_items
            SET category = ?
            WHERE item_id = ?
        """, (new_category, item_id))

    elif choice == "3":
        new_price_input = input("Enter new price: ")
        new_price_cents = dollars_to_cents(new_price_input)

        if new_price_cents is None:
            connection.close()
            return
        
        cursor.execute("""
            UPDATE menu_items
            SET price_cents = ?
            WHERE item_id = ?
        """, (new_price_cents, item_id))

    elif choice == "4":
        new_name = input("Enter new item name: ")
        new_category = input("Enter new category: ")
        new_price_input = input("Enter new price: ")

        new_price_cents = dollars_to_cents(new_price_input)

        if new_price_cents is None:
            connection.close()
            return
        
        cursor.execute("""
            UPDATE menu_items
            SET name = ?, category = ?, price_cents = ?
            WHERE item_id = ?
        """, (new_name, new_category, new_price_cents, item_id))

    elif choice == "5":
        print("Edit canceled.")
        connection.close()
        return
    
    else:
        print("Invalid choice.")
        connection.close()
        return
    
    connection.commit()
    print("Menu item updated.")
    connection.close()

def delete_menu_item():
    view_menu()

    item_id = input("\nEnter the ID of the item you want to delete: ")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT item_id, name, category, price_cents
        FROM menu_items
        WHERE item_id = ?
    """, (item_id,))

    item = cursor.fetchone()

    if item is None:
        print("No menu item found with that ID.")
        connection.close()
        return
    
    item_id, name, category, price_cents = item
    price_display = cents_to_dollars(price_cents)

    print("\nYou are about to delete:")
    print(f"{item_id}. {name} | {category} | {price_display}")

    confirm = input("Type yes to confirm: ")

    if confirm.lower() != "yes":
        print("Delete canceled.")
        connection.close()
        return
    
    cursor.execute("""
        DELETE FROM menu_items
        WHERE item_id = ?
    """, (item_id,))

    connection.commit()
    connection.close()

    print("Menu item deleted.")

def main():
    create_table()

    while True:
        print("\nRestaurant POS")
        print("1. View menu")
        print("2. Add menu item")
        print("3. Edit menu item")
        print("4. Delete menu item")
        print("5. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            view_menu()
        elif choice == "2":
            add_menu_item()
        elif choice == "3":
            edit_menu()
        elif choice == "4":
            delete_menu_item()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

main()