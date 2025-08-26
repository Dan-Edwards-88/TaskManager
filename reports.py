from typing import Callable, Iterable, Protocol
from tabulate import tabulate
from utilities import message_box as msg
from file_handler import FileHandler as FH


class ReportTask(Protocol):
    """
    Protocol for reportable tasks.
    """

    # User-related attributes
    username: str
    completed: str

    # Method to check if the task is overdue
    def is_overdue(self) -> bool: ...


def build_reports(
    tasks: Iterable[ReportTask],
    *,
    user_report_path: str = "user_overview.txt",
    task_report_path: str = "task_overview.txt",
    notifier: Callable[[str], None] | None = None,
) -> None:
    """
    Generate one-line reports for global task stats and per-user stats,
    then write them to task_overview.txt and user_overview.txt.

    Params:
        - tasks: The list of tasks to generate reports from.
        - user_report_path: The file path for the user report.
        - task_report_path: The file path for the task report.
        - notifier: An optional notification callback.
    """

    # Prepare data for report generation
    tasks_list = list(tasks)
    total_tasks = len(tasks_list)

    # Per-user aggregation
    users: dict[str, dict[str, float | int]] = {}
    for task in tasks_list:
        u = task.username
        if u not in users:
            users[u] = {
                "total_tasks": 0,
                "completed_tasks": 0,
                "incomplete_tasks": 0,
                "overdue_tasks": 0,
                "percentage_of_all": 0.0,
                "percentage_complete": 0.0,
                "percentage_incomplete": 0.0,
                "percentage_overdue": 0.0,
            }

        users[u]["total_tasks"] += 1
        if task.completed.lower() == "yes":
            users[u]["completed_tasks"] += 1
        else:
            users[u]["incomplete_tasks"] += 1
            if task.is_overdue():
                users[u]["overdue_tasks"] += 1

    # Derive percentages per user
    for u, data in users.items():
        tot_u = int(data["total_tasks"])
        inc_u = int(data["incomplete_tasks"])
        data["percentage_of_all"] = (
            (tot_u / total_tasks * 100) if total_tasks else 0.0
        )
        data["percentage_complete"] = (
            (data["completed_tasks"] / tot_u * 100) if tot_u else 0.0
        )
        data["percentage_incomplete"] = (inc_u / tot_u * 100) if tot_u else 0.0
        data["percentage_overdue"] = (
            (data["overdue_tasks"] / inc_u * 100) if inc_u else 0.0
        )

    # Global stats
    total_completed = sum(
        1 for t in tasks_list if t.completed.lower() == "yes"
    )
    total_not_completed = total_tasks - total_completed
    total_overdue = sum(1 for t in tasks_list if t.is_overdue())
    percent_not_completed = (
        (total_not_completed / total_tasks * 100) if total_tasks else 0.0
    )
    percent_overdue = (
        (total_overdue / total_not_completed * 100)
        if total_not_completed
        else 0.0
    )

    # Serialize reports
    user_overview_text = "\n".join(
        f"{u},"
        f"{data['total_tasks']},"
        f"{data['percentage_of_all']:.1f},"
        f"{data['completed_tasks']},"
        f"{data['percentage_complete']:.1f},"
        f"{data['incomplete_tasks']},"
        f"{data['percentage_incomplete']:.1f},"
        f"{data['overdue_tasks']},"
        f"{data['percentage_overdue']:.1f}"
        for u, data in users.items()
    )

    task_overview_text = (
        f"{total_tasks},{total_completed},{total_not_completed},"
        f"{total_overdue},{percent_not_completed:.1f},{percent_overdue:.1f}"
    )

    # Write reports to files
    FH(user_report_path).write_text(user_overview_text)
    FH(task_report_path).write_text(task_overview_text)

    # Notify completion
    if notifier:
        notifier("Reports generated.")


def view_reports(
    tasks: Iterable[ReportTask],
    *,
    user_report_path: str = "user_overview.txt",
    task_report_path: str = "task_overview.txt",
    pause: bool = True,
    ensure_built: bool = True,
) -> None:
    """
    Display the generated reports from task_overview and user_overview.
    If files are missing/empty and ensure_built=True, they will be 
    (re)built.

    Params:
        - tasks: The list of tasks to generate reports from.
        - user_report_path: The file path for the user report.
        - task_report_path: The file path for the task report.
        - pause: If True, pause between sections for user to read.
        - ensure_built: Ensure reports are built before viewing.
    """

    # Load reports (build if needed)
    task_lines = FH(task_report_path).read_lines()
    user_lines = FH(user_report_path).read_lines()

    # Ensure reports are built
    if ensure_built and (not task_lines or not user_lines):
        build_reports(tasks)
        task_lines = FH(task_report_path).read_lines()
        user_lines = FH(user_report_path).read_lines()

    # Check if reports are available
    if not task_lines or not user_lines:
        msg("No reports available.", continue_msg=True, color="yellow")
        return

    # Parse task overview
    task_headers = ["Total Tasks", "Completed", "Not Completed", "Overdue"]
    parts = [p.strip() for p in task_lines[0].split(",")]
    task_row = [
        parts[0],  # Total
        parts[1],  # Completed
        f"{parts[2]} ({parts[4]}%)",  # Not Completed + %
        f"{parts[3]} ({parts[5]}%)",  # Overdue + %
    ]

    # Parse user overview
    user_headers = ["Username", "Total", "Completed", "Incomplete", "Overdue"]
    user_rows: list[list[str]] = []
    for line in user_lines:
        if not line.strip():
            continue
        p = [x.strip() for x in line.split(",")]
        row = [
            p[0],
            f"{p[1]} ({p[2]}%)",  # Total + %
            f"{p[3]} ({p[4]}%)",  # Completed + %
            f"{p[5]} ({p[6]}%)",  # Incomplete + %
            f"{p[7]} ({p[8]}%)",  # Overdue + %
        ]
        user_rows.append(row)

    # Display
    msg("Task Overview")
    print(tabulate([task_row], headers=task_headers, tablefmt="fancy_grid"))
    if pause:
        input("\nPress Enter to continue to User Overview...")

    msg("User Overview")
    print(tabulate(user_rows, headers=user_headers, tablefmt="fancy_grid"))
    if pause:
        input("\nEnd of report. Press Enter to continue to menu...")
