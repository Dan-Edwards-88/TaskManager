import getpass
from file_handler import FileHandler as FH
from utilities import message_box as msg
from utilities import ask, parse_title


class Session:
    def __init__(self):
        self.user = None
        self.access_level = 2
        self.userlist = set()

    def _read_users(self) -> dict[str, str]:
        """
        Reads user credentials from a file and populates the user session.

        Returns:
            - Dictionary of users
        """

        users = {}
        lines = FH("user.txt").read_lines() or []
        for line in lines:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) != 2: 
                continue
            username, password = parts
            users[username.title()] = password
            self.userlist.add(username.title())

        return users

    def login(self) -> int:
        """
        Function to handle user login operation.

        Returns:
        - access level (int)
        """

        # Get the user list and return if it's empty/not found
        users = self._read_users()
        if not users:
            msg(
                "Userlist not found. Press ENTER to create a default user.",
                color="magenta",
                continue_msg=True,
            )
            FH("user.txt").write_text("Admin, admin")
            if FH("user.txt").exists():
                msg("Admin user created successfully.", color="green")
                return self.login()

            else:
                msg("Failed to create Admin user.", color="red")
                exit()

        msg("Welcome! Please login to continue")
        username = None
        while username not in users:
            username = input("Enter your username: ").strip().title()
            if not username or len(username) < 3:
                msg(
                    "Invalid username. Please enter at least 3 characters.",
                    color="red",
                )

            elif username not in users:
                msg("Username not found. Please try again.", color="red")

        password = None
        while users[username] != password:
            # getpass used to obfuscate password entry
            password = getpass.getpass("Enter your password: ")
            if not password or users[username] != password:
                msg("Invalid password. Please try again.", color="red")

        # Build session for the user
        self.user = username

        # Check if Admin session and set access level
        self.access_level = 1 if username == "Admin" else 2

        return self.access_level

    def logout(self) -> None:
        """
        Clears session data on user logout.
        """

        msg(f"Successfully logged out {self.user}")

        # Clear the session to allow menu rebuild
        self.user = None
        self.access_level = 2

    def register_user(self) -> None:
        """
        Function to handle user registration operation.
        """

        # Ensure username does not exist and meets len requirements
        username = ask(
            "Enter a new username: ",
            parse_title,
            disallowed_values=list(self.userlist),
        )

        # Obfuscate password entry for privacy
        password = None
        while not password:
            password = getpass.getpass("Enter a new password: ")
            confirm_password = getpass.getpass("Confirm your password: ")
            if password == confirm_password:
                # If passwords match, add user to user.txt
                FH("user.txt").append_text(f"\n{username}, {password}")
                msg(
                    f"User {username} registered successfully.",
                    continue_msg=True,
                )

                # Add the new user to the userlist
                self.userlist.add(username)

            else:
                msg(
                    "Passwords do not match. Registration failed.", color="red"
                )
                password = None


if __name__ == "__main__":
    print("Invalid Access - Please run main.py")
