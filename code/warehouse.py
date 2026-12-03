"""ENG 1P13 - Friday-22 Warehouse Ordering System

Stella Migmar, 400651317
Rukayat Hossain, 400704484
Eric Sun, 400726971
Yasar Sadeq, 400681033

This program lets a user sign up or log in, scan a barcode to place an
order, and uses the Q arm to pack each product into the shipping
container. A receipt is printed for every order and saved to orders.csv,
and a summary of the user's order history is shown at the end."""

import csv
import random
from time import sleep

import bcrypt


##

symbols = "!@#$%^&*()-_=+[]{};:'\"<>.?/\\|`~"

ROOK_POS = [0.5351460045577583, 0.06310454491140446, 0.12127944557182074]
BOTTLE_POS = [0.5415553600056415, 0.14232975533626466, 0.22013022259933934]
SPONGE_POS = [0.5563154741216328, 0.1871495748421237, 0.1278768754295184]
WITCHHAT_POS = [0.5271910841928377, -0.07120695997003954, 0.052176207437212185]
BOWL_POS = [0.5543423776840543, -0.12138974624720286, 0.01810995164858714]
D12_POS = [0.518854868200273, -0.0011941637511675499, 0.024168489690372386]
SHIPPING_POS = [0.05380281520840685, -0.31212749135838896, 0.42416930736250485]


def ask_yes_no(prompt):
    """
    Asks the user a yes or no question until they give a valid answer.
    Accepts y, yes, n or no (not case sensitive).

    Parameters:
        prompt (str): the question to show the user
    Returns:
        bool: True if the user answered yes, False if they answered no
    """
    while True:
        answer = input(prompt).strip().lower()

        if answer == "y" or answer == "yes":
            return True
        elif answer == "n" or answer == "no":
            return False
        else:
            print("Please enter y or n")


def load_users():
    """
    Reads users.csv and returns the saved userids and hashed passwords
    as two parallel lists. Creates users.csv if it doesn't exist yet.

    Parameters:
        None
    Returns:
        list: the userids stored in users.csv
        list: the hashed passwords, in the same order as the userids
    """
    userids = []
    hashes = []

    ## opening in "a" first makes the file if it doesn't exist yet
    file = open("users.csv", "a")
    file.close()

    file = open("users.csv", "r")
    for line in file:
        row = line.strip().split(",")
        if len(row) == 2:
            userids.append(row[0])
            hashes.append(row[1])
    file.close()
    return userids, hashes


def sign_up():
    """
    Creates a new account. Asks for a userid that isn't already taken
    and a strong password, then hashes the password with bcrypt and
    saves the userid and hash to users.csv.

    Parameters:
        None
    Returns:
        str: the userid of the new account

    Lead: Eric Sun, 400726971
    Support: Yasar Sadeq, 400681033
    """
    userids, hashes = load_users()

    while True:
        userid = input("Enter a new userid: ").strip()

        if userid == "" or " " in userid or "\t" in userid or "," in userid:
            print("Invalid ID - no blanks, spaces, tabs or commas")
        elif userid in userids:
            print("ID already taken, try another")
        else:
            break

    while True:
        password = input("Enter a password: ")

        has_upper = False
        has_lower = False
        has_digit = False
        has_symbol = False

        for char in password:
            if char.isupper():
                has_upper = True
            elif char.islower():
                has_lower = True
            elif char.isdigit():
                has_digit = True
            elif char in symbols:
                has_symbol = True

        if len(password) >= 6 and has_upper and has_lower and has_digit and has_symbol:
            confirm = input("Re-enter password to confirm: ")

            if confirm == password:
                break
            else:
                print("Passwords do not match")
        else:
            print("Weak password. Your password must have:")
            print("at least 6 characters")
            print("at least one uppercase letter")
            print("at least one lowercase letter")
            print("at least one digit")
            print("at least one symbol from: " + symbols)

    hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    file = open("users.csv", "a")
    file.write(userid + "," + hash + "\n")
    file.close()

    print("Account created successfully")
    return userid
    
def authenticate():
    """
    Logs a user in by checking their userid and password against
    users.csv. Calls sign_up() if the user wants to create an account.

    Parameters:
        None
    Returns:
        str: the userid of the user once logged in

    Lead: Eric Sun, 400726971
    Support: Stella Migmar, 400651317
    """
    # Ask if the user already has an account, and sign them up if not
    if not ask_yes_no("Do you have an account? (y/n): "):
        sign_up()

    while True:
        # Read users.csv into a list of userids and a list of hashed passwords
        # (load_users creates the file if it doesn't exist and skips bad lines)
        userids, hashes = load_users()
        
        # Prompt for a userid until the user logs in
        while True:
            userid = input("Enter your userid: ").strip()

            # Userid not found, so offer to create a new account
            if userid not in userids:
                print("User ID not found")
                if ask_yes_no("Create a new account? (y/n): "):
                    sign_up()
                    break  # go back and re-read users.csv with the new user
                continue

            # Get the stored hashed password for this userid
            hash = hashes[userids.index(userid)]
            attempts = 0

            # Allow up to 3 password attempts
            while attempts < 3:
                password = input("Enter your password: ")

                # Check the entered password against the stored hash
                if bcrypt.checkpw(password.encode('utf-8'), hash.encode('utf-8')):
                    print("Login successful. Welcome, " + userid + "!")
                    return userid

                attempts = attempts + 1
                if attempts < 3:
                    print("Incorrect password. " + str(3 - attempts) + " tries left")

            # Out of attempts, so go back to asking for a userid
            print("Too many failed attempts. Re-enter ID")

def lookup_products(products):
    """
    Looks up each scanned product in products.csv and gets its price.
    Products that aren't in the file or have an invalid price are
    skipped with a warning.

    Parameters:
        products (str): the scanned product names separated by spaces
            (can be None if the scan failed)
    Returns:
        list: a [name, price] pair for each product found, where name
            is a str and price is a float

    Lead: Stella Migmar, 400651317
    Support: Eric Sun, 400726971
    """
    found_products = []

    # a failed scan can return None, so treat it as an empty scan
    if products == None:
        products = ""

    for item in products.split():
        found = False
        file = open("products.csv")
        for line in file:
            row = line.strip().split(",")
            if len(row) >= 2 and row[0].strip().lower() == item.lower():
                try:
                    found_products.append([row[0].strip(), float(row[1])])
                except ValueError:
                    print("Warning: " + item + " has an invalid price in products.csv, skipping.")
                found = True  # it exists in the file, so don't also print "not found"
                break

        if not found:
            print(f"Warning: {item} not found in products.csv, skipping.")

    return found_products


def pack_products(product_list):
    """
    Controls the Q arm to pick up each recognized product from its
    designated position and move it to the shipping container, then homes
    the arm.

    parameters:
        product_list (list): A list of product entries, where each entry's
            first element (product[0]) is the product name (str).

    Returns:
        None
    """
    packed = []  # products the arm actually packed

    for product in product_list:
        name = product[0].strip().lower()
        print("Packing " + product[0] + "...")

        if name == "rook":
            arm.set_arm_position(ROOK_POS)
            arm.rotate_gripper(-9)
            arm.rotate_base(2)
            arm.rotate_elbow(-7)
            arm.rotate_shoulder(7)
            arm.rotate_gripper(20)
            sleep(2)
            arm.rotate_shoulder(-40)

        elif name == "bottle":
            arm.set_arm_position(BOTTLE_POS)
            arm.rotate_gripper(-2)
            arm.rotate_shoulder(15)
            arm.rotate_gripper(24)
            arm.rotate_shoulder(-40)

        elif name == "sponge":
            arm.set_arm_position(SPONGE_POS)
            arm.rotate_gripper(-10)
            arm.rotate_shoulder(10)
            arm.rotate_wrist(8)
            arm.rotate_gripper(35)
            arm.rotate_shoulder(-40)

        elif name == "witchhat":
            arm.set_arm_position(WITCHHAT_POS)
            arm.rotate_gripper(-6)
            arm.rotate_elbow(-11)
            arm.rotate_shoulder(13)
            arm.rotate_wrist(4)
            sleep(1)
            arm.rotate_gripper(15)
            arm.rotate_shoulder(-40)

        elif name == "bowl":
            arm.set_arm_position(BOWL_POS)
            arm.rotate_gripper(-8)
            arm.rotate_elbow(-8)
            arm.rotate_shoulder(7)
            arm.rotate_gripper(15)
            arm.rotate_shoulder(-40)

        elif name == "d12":
            arm.set_arm_position(D12_POS)
            arm.rotate_gripper(-6)
            arm.rotate_elbow(-8)
            arm.rotate_shoulder(8)
            sleep(1)
            arm.rotate_gripper(10)
            arm.rotate_shoulder(-40)

        else:
            print("Error:", product[0], "is not a recognized product.")
            continue

        # Move to shipping location and drop the item
        arm.set_arm_position(SHIPPING_POS)
        arm.rotate_gripper(-8)
        arm.rotate_gripper(15)
        sleep(3)
        packed.append(product)

    arm.home()
    return packed


def complete_order(userid, product_list):
    """
    Calculates the subtotal, a random discount between 5% and 50%, and
    13% tax for the packed products, then prints a receipt and saves
    the order to orders.csv. Also prints the total number of orders
    placed at the warehouse.

    Parameters:
        userid (str): the userid of the logged in user
        product_list (list): a [name, price] pair for each product
            that was packed
    Returns:
        None

    Lead: Rukayat Hossain, 400704484
    Support: Stella Migmar, 400651317
    """
    tax_rate = 0.13
    discount_percent = random.randint(5, 50)
    subtotal = 0
    valid_products = []

    for item in product_list:
        name = item[0]
        price_text = str(item[1]).strip()

        ## only allow numbers with at most one decimal point
        if price_text.count(".") <= 1 and price_text.replace(".", "", 1).isdigit():
            price = float(price_text)
            subtotal += price
            valid_products.append([name, price])
        else:
            print("invalid price for " + str(name) + ", skipping.")

    if not valid_products:
        print("cannot complete order")
        return

    ## tax goes on after the discount
    discount_amount = subtotal * (discount_percent / 100)
    discounted_total = subtotal - discount_amount
    tax_amount = discounted_total * tax_rate
    final_total = discounted_total + tax_amount

    sub_str = f"${subtotal:.2f}"
    disc_label = f"Discount ({discount_percent}%):"
    disc_str = f"-${discount_amount:.2f}"
    tax_str = f"${tax_amount:.2f}"
    tot_str = f"${final_total:.2f}"

    print("\n" + "=" * 40)
    print("             ORDER RECEIPT")
    print("=" * 40)
    print(f"User ID:    {userid:>28}")
    print("-" * 40)
    print(f"{'Item':<25}{'Price':>15}")
    print("-" * 40)

    for name, price in valid_products:
        price_str = f"${price:.2f}"
        print(f"{name:<25}{price_str:>15}")

    print("-" * 40)
    print(f"{'Subtotal:':<25}{sub_str:>15}")
    print(f"{disc_label:<25}{disc_str:>15}")
    print(f"{'Tax (13%):':<25}{tax_str:>15}")
    print("-" * 40)
    print(f"{'TOTAL:':<25}{tot_str:>15}")
    print("=" * 40)

    order_data = [userid, f"{final_total:.2f}"]
    for item in valid_products:
        order_data.append(item[0])

    file = open("orders.csv", "a", newline="")
    writer = csv.writer(file)
    writer.writerow(order_data)
    file.close()

    order_count = 0
    file = open("orders.csv", "r")
    for line in file:
        if line.strip() != "":
            order_count += 1
    file.close()

    print(f"Order saved. Total orders placed at the warehouse: {order_count}\n")


def customer_summary(userid):
    """
    Reads order history from 'orders.csv' and prints a formatted summary
    of total orders, total amount spent, and item quantities for a given user.

    Parameters:
        userid (str)

    Returns:
        None

    Lead: Yasar Sadeq, 400681033
    Support: Rukayat Hossain, 400704484
    """
    
    total_orders = 0
    total_spent = 0.0

    #Parallel list to track the item and their qty
    product_names = []
    product_counts = []

    file = open("orders.csv", "a")
    file.close()

    file = open("orders.csv", "r")
    for row in file:
        new_row = row.strip()

        if new_row == "":
            continue

        data = new_row.split(",")

        # each row is userid, total, then the products
        if data[0] == userid:
            total_orders += 1
            total_spent += float(data[1])

            #Total of each item starting from index 2
            for i in range(2, len(data)):
                item = data[i]

                #ignores empty blocks
                if item == "":
                    continue
                #if the porduct was counted before just add its index
                if item in product_names:
                    index = product_names.index(item)
                    product_counts[index] += 1
                    
                #for new product add it to the list
                else:
                    product_names.append(item)
                    product_counts.append(1)

    file.close()
    total_format = f"${total_spent:.2f}"

    print("\n" + "=" * 42)
    print("         CUSTOMER ORDER SUMMARY")
    print("=" * 42)
    print(f"User ID:      {userid:>28}")
    print(f"Total Orders: {total_orders:>28}")
    print(f"Total Spent: {total_format:>29}")
    print("-" * 42)
    print(f"{'Product Name':<28} | {'Qty':>9}")
    print("-" * 42)

    if len(product_names) == 0:
        print("No previous orders found.")
    else:
        for i in range(len(product_names)):
            name = product_names[i]
            qty = product_counts[i]
            print(f"{name:<28} | {qty:>9}")

    print("=" * 42 + "\n")


def main():
    """ Runs the main warehouse ordering workflow: authenticates the user,
    processes one or more scanned orders, and displays a final
    customer order summary.

    Returns:
        None
    """
    
    print("Welcome to the wonderful warehouse of Friday-22!!")
    print("You are free to place orders and we will ship them to the container!\n")

    userid = authenticate()

    # Prompt the user to start placing orders
    more_orders = ask_yes_no("Do you want to place an order? (yes/no): ")
    
    while more_orders:
        print("Scan a barcode to place your order")
        products = scan_barcode()
        product_list = lookup_products(products)

        # Only pack and complete the order if valid products were found
        if len(product_list) == 0:
            print("No valid products found. Order not placed.")
        else:
            # only charge for items the arm actually packed
            packed = pack_products(product_list)
            if len(packed) == 0:
                print("No products could be packed. Order not placed.")
            else:
                complete_order(userid, packed)

        more_orders = ask_yes_no("Do you want to place another order? (yes/no): ")
    # Display the user's overall order history and exit message
    customer_summary(userid)
    print("Thanks for shopping at Friday-22!")


main()
