import bcrypt


def sign_up():
    """
    Creates a new warehouse account with a unique userid and a secure
    password, and saves it to users.csv with the password hashed.

    Parameters:
        None
    Returns:
        None
    """
    # Read users.csv and store every existing userid in a list
    existing_ids = []
    file = open("users.csv", "r")
    for line in file:
        line = line.strip()
        if line != "":
            existing_ids.append(line.split(",")[0])
    file.close()

    # Prompt for a new userid until it is valid and not already taken
    while True:
        userid = input("Enter a new userid: ")

        if userid == "" or " " in userid or "," in userid:
            print("Invalid ID - no blanks, spaces or commas")
        elif userid in existing_ids:
            print("ID already taken, try another")
        else:
            break

    # Symbols allowed in a password
    symbols = "!.@#$%^&*()_[]"

    # Prompt for a password until it meets the rules and is confirmed
    while True:
        password = input("Enter a password: ")

        # Track which password rules have been met
        has_upper = False
        has_lower = False
        has_digit = False
        has_symbol = False

        # Check each character in the password
        for char in password:
            if char.isupper():
                has_upper = True
            elif char.islower():
                has_lower = True
            elif char.isdigit():
                has_digit = True
            elif char in symbols:
                has_symbol = True

        # Password meets all rules, so ask the user to confirm it
        if len(password) >= 6 and has_upper and has_lower and has_digit and has_symbol:
            confirm = input("Re-enter password to confirm: ")

            if confirm == password:
                break
            else:
                print("Passwords do not match")
        # Password is too weak, so show the rules
        else:
            print("Weak password. Your password must have:")
            print("at least 6 characters")
            print("at least one uppercase letter")
            print("at least one lowercase letter")
            print("at least one digit")
            print("at least one symbol from: " + symbols)

    # Encrypt (hash) the password with bcrypt
    hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    # Write the new userid and hashed password to users.csv
    file = open("users.csv", "a")
    file.write(userid + "," + hash + "\n")
    file.close()

    print("Account created successfully")
