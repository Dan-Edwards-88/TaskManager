from pathlib import Path
from typing import Iterable, Optional


class FileHandler:
    """
    Small helper for reading/writing text files safely.

    Params:
        filename: Relative or absolute path to the file.
        base_dir: Optional base directory to resolve relative paths
        against. Defaults to current working directory.
    """

    def __init__(
        self, filename: str | Path, base_dir: Optional[Path] = None
    ) -> None:
        """
        Start the file handler and resolve the file path, creating if
        necessary.

        Params:
            - filename: Relative or absolute path to the file.
            - base_dir: Optional base directory to resolve relative paths
              against. Defaults to current working directory.
        """

        # Resolve base directory and default to storage if none set
        self._base_dir = (
            Path(base_dir) if base_dir is not None else Path.cwd() / "storage"
        )

        if not self._base_dir.exists():
            self._base_dir.mkdir(parents=True)

        # Resolve the file path
        self._path = self._resolve(filename)

        # If file does not exist, create it
        if not self._path.exists():
            self._path.touch()

    @property
    def path(self) -> Path:
        """
        Resolved absolute path of the file.
        """

        return self._path

    def exists(self) -> bool:
        """
        Check if the file exists.
        """

        return self._path.exists()

    def read_lines(
        self, encoding: str = "utf-8", strip_newlines: bool = True
    ) -> list[str]:
        """
        Read file as lines, skipping blank lines.

        Params:
            - encoding: Text encoding to use (default: utf-8).
            - strip_newlines: Whether to strip newlines from the end
              of each line (default: True).

        Returns:
            - List of non-empty lines from the file.
        """

        # Read the file contents
        text = self._path.read_text(encoding=encoding)

        # Split the text into lines
        lines = (
            text.splitlines()
            if strip_newlines
            else text.splitlines(keepends=True)
        )

        return [line for line in lines if line.strip()]

    def write_text(
        self,
        text: str,
        *,
        encoding: str = "utf-8",
    ) -> None:
        """
        Write text to the file (overwrites).

        Params:
            - text: Text to write to the file.
            - encoding: Text encoding to use (default: utf-8).
        """

        self._path.write_text(f"{text}", encoding=encoding)

    def write_lines(
        self,
        lines: Iterable[str],
        *,
        encoding: str = "utf-8",
        newline: str = "\n",
    ) -> None:
        """
        Write lines, adding a newline between items.

        Params:
            - lines: Lines to write to the file.
            - encoding: Text encoding to use (default: utf-8).
            - newline: Newline character to use (default: "\n").
        """

        # Join the lines with the specified newline character
        text = newline.join(lines)

        # Write the joined text to the file
        self.write_text(text, encoding=encoding)

    def append_text(self, text: str, *, encoding: str = "utf-8") -> None:
        """
        Append text to the file (creates it if missing).

        Params:
            - text: Text to append to the file.
            - encoding: Text encoding to use (default: utf-8).
        """

        # Append the text to the file
        with self._path.open("a", encoding=encoding) as f:
            # Write the text to the end of the file
            f.write(f"{text}")

    def append_lines(
        self,
        lines: Iterable[str],
        *,
        encoding: str = "utf-8",
        newline: str = "\n",
        ensure_trailing_newline: bool = True,
    ) -> None:
        """
        Append lines with newline separators.

        Params:
            - lines: Lines to append to the file.
            - encoding: Text encoding to use (default: utf-8).
            - newline: Newline character to use (default: "\n").
            - ensure_trailing_newline: Whether to ensure a trailing
              newline (default: True).
        """

        # Join the lines with the specified newline character
        to_write = newline.join(lines)

        # Ensure a trailing newline if specified
        if ensure_trailing_newline and (not to_write.endswith(("\n", "\r"))):
            to_write += newline
        self.append_text(to_write, encoding=encoding)

    def _resolve(self, filename: str | Path) -> Path:
        """
        Resolve the absolute path of a file.

        Params:
            - filename: The name of the file to resolve.

        Returns:
            - The absolute path of the file.
        """

        path = Path(filename)
        return (
            path if path.is_absolute() else (self._base_dir / path).resolve()
        )


if __name__ == "__main__":
    print("Invalid Access - Please run main.py")
