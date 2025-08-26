from typing import Callable
from utilities import message_box as msg
from utilities import ask, parse_title


class MenuItems:
    """
    Represents a menu item in the application.

    Params:
        - key: Unique identifier for the menu item.
        - label: Display label for the menu item.
        - function: Function to execute when the menu item is selected.
        - access_level: Min access level required to use the menu item.
    """

    def __init__(
        self,
        key: str,
        label: str,
        function: Callable[[], None],
        access_level: int = 2,
    ) -> None:
        self.key = key
        self.label = label
        self.function = function
        self.access_level = access_level

    def __str__(self) -> str:
        """
        String representation of the menu item.
        """

        return f"{self.key}: {self.label}"


def build_menu_items(session, tasks) -> list[MenuItems]:
    items_data = [
        ("va", "View All Tasks", tasks.view_all, 2),
        ("a", "Add Task", tasks.add_task, 2),
        ("r", "Register User", session.register_user, 1),
        ("vm", "View My Tasks", tasks.view_my_tasks, 2),
        ("vc", "View Completed Tasks", tasks.view_completed, 1),
        ("del", "Delete Task", tasks.delete_task, 1),
        ("rep", "Build Reports", tasks.build_reports, 1),
        ("vr", "View Reports", tasks.view_reports, 1),
        ("l", "Logout", lambda: None, 2),
        ("e", "Exit", lambda: None, 2),
    ]
    # Show items the user is allowed to use (1 = admin, 2 = user)
    return [
        MenuItems(key, label, function, level)
        for key, label, function, level in items_data
        if level >= session.access_level
    ]


def menu(session, menu_items: list[MenuItems]) -> str:
    while session.user is not None:
        msg(
            f"Welcome {session.user}!\nPlease select an option from the menu below:"
        )
        for item in menu_items:
            print(item)
        print("-" * 70)

        index = {menu.key: menu for menu in menu_items}
        choice = ask(
            "Select an option: ",
            parse_title,
            min_length=1,
            allowed_values=[*index.keys()],
        ).lower()

        if choice == "e":
            msg("Exiting program, goodbye!")
            return "exit"
        if choice == "l":
            session.logout()
            return "logout"

        item = index.get(choice)
        if item:
            item.function()
        else:
            msg(
                "Invalid choice, please try again.",
                color="red",
                continue_msg=True,
            )

    return "logout"
