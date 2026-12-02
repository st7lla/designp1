import bcrypt


def authenticate():
    """
    Logs a user in by checking their userid and password against
    users.csv. Calls sign_up() if the user wants to create an account.

    Parameters:
        None
    Returns:
        str: the userid of the user once logged in
    """
    # Ask if the user already has an account, and sign them up if not
    has_account = input("Do you have an account? (y/n): ")
    if has_account.lower() != "y":
        sign_up()

    while True:
        # Read users.csv into a list of userids and a list of hashed passwords
        userids = []
        hashes = []
        file = open("users.csv", "r")
        for line in file:
            line = line.strip()
            if line != "":
                parts = line.split(",")
                userids.append(parts[0])
                hashes.append(parts[1])
        file.close()

        # Prompt for a userid until the user logs in
        while True:
            userid = input("Enter your userid: ")

            # Userid not found, so offer to create a new account
            if userid not in userids:
                print("User ID not found")
                choice = input("Create a new account? (y/n): ")
                if choice.lower() == "y":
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
