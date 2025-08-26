from typing import Callable
from datetime import datetime


def parse_title(
    string: str,
    allow_blank: bool = False,
    min_length: int = 3,
    allowed_values: list[str] | None = None,
    disallowed_values: list[str] | None = None,
) -> str | None:
    """
    Validate and normalise a title string.

    Params:
        - string: Raw input string from the user.
        - allow_blank: If True, allow blank input and return None.
        - min_length: Minimum length of the string (default 3).
        - allowed_values: Optional list of allowed values.
        - disallowed_values: Optional list of disallowed values.

    Returns:
        - Title-cased string, or None if blank and allow_blank=True.

    Raises:
        - ValueError if input is invalid.
    """

    # Normalize whitespace and check for blank input
    s = (string or "").strip().lower()
    disallowed = (
        [d.lower() for d in disallowed_values] if disallowed_values else []
    )
    allowed = [a.lower() for a in allowed_values] if allowed_values else []

    if len(s) < min_length and not allow_blank:
        raise ValueError(
            f"Value must be at least {min_length} characters long."
        )
    if not s:
        # If blank and allow_blank is True, return None
        if allow_blank:
            return None
        raise ValueError("Cannot be blank. Please enter a value.")

    if disallowed and s in disallowed:
        raise ValueError("Username already taken, please try again")

    if allowed and s not in allowed:
        raise ValueError(
            f"Value must be one of the allowed values: {allowed_values}"
        )

    return s.title()


def parse_int(
    string: str,
    min_value: int = 0,
    allow_blank: bool = False,
    allowed_values: list[int] | None = None,
) -> int | None:
    """
    Validate and convert an integer input.

    Params:
        - string: Raw input string from the user.
        - min_value: Minimum allowed value (default 0).
        - allow_blank: If True, allow blank input and return None.
        - allowed_values: Optional list of allowed values.

    Returns:
        - Parsed int, or None if blank and allow_blank=True.

    Raises:
        - ValueError if input is invalid or out of range.
    """

    # Normalize whitespace and check for blank input
    s = (string or "").strip()
    if not s:
        if allow_blank:
            return None
        raise ValueError("A number is required.")

    # Attempt to parse the integer, handle errors if not valid
    try:
        n = int(s)
    except ValueError:
        raise ValueError("Input must be a valid integer.")

    # If allowed_values is specified, bypass and return
    if allowed_values and n not in allowed_values:
        raise ValueError(f"Number must be in: {allowed_values}.")

    if n < min_value and n not in (allowed_values or []):
        raise ValueError(f"Number must be ≥ {min_value}.")
    return n


def parse_date(
    string: str,
    allow_blank: bool = False,
) -> str | None:
    """
    Validate and normalize a date string.

    Params:
        - string: Raw input string from the user.
        - allow_blank: If True, allow blank input and return None.

    Returns:
        - Formatted date string (dd MMM YYYY), or None if blank and
          allow_blank=True.

    Raises:
        - ValueError if input is invalid.
    """

    # Normalize whitespace and check for blank input
    s = (string or "").strip()
    if not s:
        if allow_blank:
            return None
        raise ValueError("A date is required.")

    # Attempt to parse the date
    try:
        date = datetime.strptime(s, "%d %b %Y").date()
    except ValueError:
        raise ValueError("Input must be a valid date (dd MMM YYYY).")
    
    if date < datetime.today().date():
        raise ValueError("Date cannot be in the past.")

    return date.strftime("%d %b %Y")


def ask(prompt: str, parser: Callable, **kwargs):
    """
    Prompt the user until valid input is entered.

    Params:
        - prompt: Prompt string to show.
        - parser: A validation function (e.g. parse_title, parse_int).
        - kwargs: Extra args passed to the parser
          (e.g. min_value, allow_blank).

    Returns:
        - Parsed/validated value.
    """

    # Keep prompting until valid input is received and handle errors
    while True:
        string = input(prompt)
        try:
            return parser(string, **kwargs)
        except ValueError as e:
            message_box(f"Invalid input: {e}", color="red")


def message_box(
    string: str = "", color: str = "green", continue_msg: bool = False
) -> None:
    """
    Display a formatted message box with the given string and color.

    Params:
        - string: The message to display.
        - color: The color of the message box (default "green").
        - continue_msg: If True, provides an interactive prompt to
          continue the program.
    """
    # Ensure we have at least one line of output.
    if string == "" and not continue_msg:
        raise ValueError("Message box requires at least one line of output.")

    # Dictionary of color escape codes
    color_codes = {
        "green": "\033[32m",
        "red": "\033[31m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
    }

    # Get the color code for the specified color
    color_code = color_codes.get(color, "\033[37m")

    # if string provided, display it in a formatted box
    if string != "":
        print(f"{color_code}{'=' * 70}\033[0m")
        print(f"{color_code}{string}\033[0m")
        print(f"{color_code}{'=' * 70}\033[0m")

    # If continue_msg is True, provide an interactive prompt to continue
    # the program.
    if continue_msg:
        input("\033[32mPress Enter to continue...\033[0m")
