from session_handler import Session
from task_manager import TaskManager
from menu import build_menu_items, menu


class App:
    """
    Main application class for managing the task manager.
    """

    def __init__(self) -> None:
        self.session = Session()
        self.tasks = TaskManager(self.session)


def create_app() -> App:
    """
    Factory function to create the App instance.
    """

    return App()


if __name__ == "__main__":
    # Create the application instance
    app = create_app()

    while True:
        # User login and task loading
        app.session.login()

        # Load tasks for the logged-in user
        app.tasks.read_tasks()

        # Build and display the menu
        items = build_menu_items(app.session, app.tasks)
        result = menu(app.session, items)

        # Handle menu selection
        if result == "exit":
            break
        elif result == "logout":
            continue
