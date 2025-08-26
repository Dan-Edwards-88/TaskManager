from datetime import datetime
from textwrap import fill
from tabulate import tabulate
from file_handler import FileHandler as FH
from session_handler import Session
from utilities import message_box as msg
from utilities import ask, parse_int, parse_title, parse_date
from reports import build_reports as build_reports_module
from reports import view_reports as view_reports_module


class Task:
    """
    Task holder class for tasks within the TaskManager.

    Params:
        - index: (int) The task's index
        - username: (str) The user assigned to the task
        - title: (str) The title of the task
        - description: (str) The task's description
        - added_date: (datetime) The date the task was added
        - due_date: (datetime) The task's due date
        - completed: (str) The task's completion status
    """

    def __init__(
        self,
        index: int,
        username: str,
        title: str,
        description: str,
        added_date: datetime,
        due_date: datetime,
        completed: str = "no",
    ) -> None:
        self.index = int(index)
        self.username = str(username)
        self.title = str(title)
        self.description = str(description)
        self.due_date = datetime.strftime(due_date, "%d %b %Y")
        self.added_date = datetime.strftime(added_date, "%d %b %Y")
        self.completed = str(completed)

    def is_overdue(self) -> bool:
        """
        Checks if the task is overdue.

        Returns:
            - True if the task is overdue, False otherwise.
        """

        due_date = datetime.strptime(self.due_date, "%d %b %Y").date()
        return (
            due_date < datetime.today().date()
            and self.completed.lower() != "yes"
        )

    def to_line(self) -> str:
        """
        Converts the task to a line for saving to a file.

        Return:
            - a CSV-like string for saving to tasks.txt.
        """

        return ", ".join(
            [
                self.username,
                self.title.strip().replace(",", ",_"),
                self.description.strip().replace(",", ",_"),
                self.due_date,
                self.added_date,
                self.completed.lower(),
            ]
        )

    def __str__(self) -> str:
        """
        String handler for Task class.

        Returns:
            - A formatted string representation of the task.
        """

        overdue = (
            "\033[91m *** OVERDUE ***\033[0m" if self.is_overdue() else ""
        )

        return (
            f"Task:           {self.title}\n"
            f"Assigned to:    {self.username}\n"
            f"Date assigned:  {self.added_date}\n"
            f"Due date:       {self.due_date}{overdue}\n"
            f"Task Complete?  {self.completed}\n"
            f"Task description:\n"
            f"  {fill(self.description, width=65, subsequent_indent='  ')}"
        )


class TaskManager:
    """
    Manages the task lifecycle, including creation, reading, updating,
    and deletion.

    Params:
        - session: The user session object.
        - tasks: The task manager object.
    """

    def __init__(self, session: Session) -> None:
        self.session = session
        self._tasks: list[Task] = []

    def read_tasks(self) -> list[Task]:
        """
        Reads the tasks from file and processes the data into a Task
        object.

        Returns:
            - List of Task objects
        """

        # Ensure task list is empty before reading
        self._tasks.clear()
        
        # Read lines from the tasks file
        lines = FH("tasks.txt").read_lines() or []

        # Generate an index number for each task during reading
        for index, line in enumerate(lines, 1):
            username, title, description, due_date, added_date, completed = (
                line.strip().split(", ")
            )
            self._tasks.append(
                Task(
                    index,
                    username,
                    # Replace escaped commas from file
                    title.replace(",_", ",").strip(),
                    description.replace(",_", ",").strip(),
                    datetime.strptime(added_date, "%d %b %Y"),
                    datetime.strptime(due_date, "%d %b %Y"),
                    completed,
                )
            )

        return self._tasks

    def add_task(self) -> None:
        """
        Adds a new task to the task list and saves it to the file.
        """

        # Index is 1-based and always appends to the end
        index = len(self._tasks) + 1

        # Prompt for task details & check assignee is a valid user
        assignee = ask(
            "Enter the person you are assigning the task to or "
            "<Enter> for yourself: ",
            parse_title,
            allow_blank=True,
            allowed_values=[*self.session.userlist],
        )
        title = ask("Enter task title: ", parse_title)
        description = ask("Enter task description: ", parse_title)
        due_date = ask("Enter due date (dd MMM YYYY): ", parse_date)
        today = datetime.today().date().strftime("%d %b %Y")

        # Once all inputs are valid, create the task
        task = Task(
            index,
            str(assignee) if assignee else str(self.session.user),
            title,
            description,
            datetime.strptime(today, "%d %b %Y"),
            datetime.strptime(due_date, "%d %b %Y"),
        )

        # Append the task to the task list
        self._tasks.append(task)

        # Write the task to the file and display a success message
        FH("tasks.txt").append_text(f"\n{task.to_line()}")
        msg(f"Task added successfully: {task.title}", continue_msg=True)

    def update_task(
        self,
        task_index: int,
        task_completed: str = "yes",
        update_flag: bool = False,
    ) -> None:
        """
        Update an existing task.

        Params:
            - task_index (int): The index of the task to update.
            - task_completed (str): The completion status, default: Yes
            - update_flag (bool): Flag indicating task is being updated.
        """

        # Validate task_index to ensure its in bounds
        task = (
            self._tasks[task_index - 1]
            if 0 < task_index <= len(self._tasks)
            else None
        )
        if not task:
            msg("Task not found.", color="red")
            return

        msg(f"Updating task: {task.title}...")

        # Normalize completion
        task.completed = task_completed.strip().lower()

        # If the task is being updated, prompt for new details
        if update_flag:
            new_username = ask(
                "Enter the person you are updating the task to "
                "(or press Enter to keep current): ",
                parse_title,
                allow_blank=True,
                allowed_values=[*self.session.userlist],
            )

            # Update due date
            new_due_str = ask(
                "Enter due date (dd MMM YYYY) "
                "(or press Enter to keep current): ",
                parse_date,
                allow_blank=True,
            )

            # Apply updates to the task object
            task.username = new_username if new_username else task.username
            task.due_date = new_due_str if new_due_str else task.due_date

        # Update task file
        self._save_all()

        msg("Task updated successfully.", continue_msg=True)

        return

    def delete_task(self) -> None:
        """
        Browse all tasks, select one by index, confirm deletion, remove
        it from memory, reindex remaining tasks, and rewrite tasks.txt.
        """

        # Prompt for task index to delete
        while True:
            if not self._tasks:
                msg("No tasks found.", continue_msg=True)
                return

            # Display tasks in a table format
            print(self._build_table(self._tasks))
            index_map = {t.index: t for t in self._tasks}

            # Prompt for task selection
            choice = self._prompt_task_selection(index_map)
            if choice is None:
                return

            # Display the selected task
            msg(str(index_map[choice]), color="yellow")

            # Delete the selected task
            self._manage_task(choice, delete=True)

    @staticmethod
    def _prompt_task_selection(index_map: dict[int, Task]) -> int | None:
        """
        Prompt for a task number and validate it against a lookup table.

        Params:
        - index_map (dict[int): Mapping of valid indices to tasks.
        - exit_loop (str): Sentinel value to exit (default "-1").

        Returns
        - int | None: Valid index, None to exit.
        """

        # Prompt for task selection
        task_number = ask(
            "Enter task number to view or '-1' to exit: ",
            parse_int,
            allowed_values=[-1, *index_map],
        )

        # Check if the user wants to exit
        if task_number == -1:
            return None

        # If valid, return the task number
        return task_number

    def view_all(self) -> None:
        """
        Iteratively display all tasks in a table, allow selecting one
        to manage, or exit back to the main menu.
        """

        while True:
            if not self._tasks:
                msg("No tasks found.", color="yellow", continue_msg=True)
                return

            print(self._build_table(self._tasks))
            index_map = {t.index: t for t in self._tasks}

            choice = self._prompt_task_selection(index_map)
            if choice is None:
                return

            msg(str(index_map[choice]), color="cyan")
            self._manage_task(choice)

    def view_completed(self) -> None:
        """
        Display only completed tasks in a table, allow selecting one
        to manage (e.g., mark not complete), or exit.
        """

        while True:
            completed = [
                t for t in self._tasks if t.completed.lower() == "yes"
            ]
            if not completed:
                print("No tasks found.")
                input("Press Enter to continue...")
                return

            print(self._build_table(completed))
            index_map = {t.index: t for t in completed}

            choice = self._prompt_task_selection(index_map)
            if choice is None:
                return

            print(index_map[choice])
            self._manage_task(choice)

    def view_my_tasks(self) -> None:
        """
        Display tasks assigned to the current session user, allow selecting
        one to manage, or exit.
        """

        # Display tasks assigned to the current user
        while True:
            my_tasks = [
                t
                for t in self._tasks
                if t.username.title() == self.session.user
            ]
            if not my_tasks:
                msg("No tasks found.", color="yellow", continue_msg=True)
                return

            # Display the tasks in a table format and map the index
            print(self._build_table(my_tasks))
            index_map = {t.index: t for t in my_tasks}

            choice = self._prompt_task_selection(index_map)
            if choice is None:
                return

            msg(str(index_map[choice]), color="cyan")
            self._manage_task(choice)

    def build_reports(self) -> None:
        """
        Build task and user reports.
        """

        build_reports_module(
            self._tasks, notifier=lambda s: msg(s, continue_msg=True)
        )

    def view_reports(self) -> None:
        """
        View the generated reports.
        """

        view_reports_module(self._tasks)

    def _manage_task(self, task_index: int, delete: bool = False) -> None:
        """
        Manage a specific task by allowing the user to update its
        status, delete it, or go back to the previous menu.

        Params:
            - task_index (int): The index of the task to manage.
            - delete (bool): True if we entered delete mode.
        """

        # Get the task to manage
        task = self._tasks[task_index - 1]

        # Mapped out actions, delete handled below
        actions = {
            "u": lambda: self.update_task(
                task_index, task_completed="no", update_flag=True
            ),
            "c": lambda: self.update_task(task_index, "yes"),
            "n": lambda: self.update_task(task_index, "no"),
            "b": lambda: None,
        }

        # Build the choices & prompt text using session + task state
        if delete:
            allowed = ["delete", "b"]
            prompt = (
                f"\033[31mWARNING! You are about to delete task '{task.title}'"
                ". This action cannot be undone. Type delete to confirm or "
                "(B)ack to cancel: \033[0m"
            )
        elif task.completed.lower() == "yes":
            allowed = ["n", "b"]
            prompt = f"Task '{task.title}' is completed. Choose an action: "\
            "(N)ot complete, (B)ack: "
        else:
            if (
                task.username == self.session.user
                or self.session.access_level == 1
            ):
                allowed = ["u", "c", "b"]
                prompt = "Choose an action: (U)pdate, (C)omplete, (B)ack: "
            else:
                allowed = ["b"]
                prompt = "Choose an action: (B)ack: "

        # Prompt for action and insert allowed values and color
        choice = ask(
            prompt, parse_title, allowed_values=allowed, min_length=1
        ).lower()

        # DELETE path
        if choice == "delete" and delete:
            removed = self._tasks.pop(task_index - 1)

            # Reindex remaining tasks so index matches list order
            for i, t in enumerate(self._tasks, start=1):
                t.index = i

            # Persist and notify
            self._save_all()
            msg(f"Deleted: {removed.title}", color="red", continue_msg=True)
            return

        # Handle simple actions / back
        if choice in actions:
            if choice == "b":
                msg("Returning to previous menu")
                return

            # Perform the action
            actions[choice]()
            return

        # This should never happen because of ask() logic
        # but keep a guard just in case parse rules change.
        msg("Invalid choice. Please try again.", color="red")

    def _save_all(self) -> None:
        """
        Overwrite tasks.txt with the current in-memory task list.
        """

        # Overwrite the tasks.txt file with the current task list
        lines = [t.to_line() for t in self._tasks]
        FH("tasks.txt").write_lines(lines)

    def _build_table(self, tasks: list[Task]) -> str:
        """
        Build a formatted table of tasks.

        Params:
            - tasks (list[Task]): The list of tasks to include in the
              table.

        Returns:
            - str: A formatted table of tasks.
        """

        table = []
        headers = ["ID", "Task", "Due Date", "Assigned To", "Completed"]

        for task in tasks:
            row = [
                task.index,
                task.title,
                task.due_date
                # Red text if overdue and not complete
                if datetime.strptime(task.due_date, "%d %b %Y").date()
                >= datetime.today().date()
                or task.completed.lower() == "yes"
                else f"\033[91m{task.due_date}\033[0m",
                task.username,
                "✔" if task.completed.lower() == "yes" else "✘",
            ]
            table.append(row)

        return tabulate(table, headers=headers, tablefmt="fancy_grid")


if __name__ == "__main__":
    print("Invalid access - Please run main.py")
