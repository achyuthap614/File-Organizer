r"""
Smart File Organizer
====================
An intermediate-level Python project that automatically organizes files
in a given directory into categorized folders using OOP principles.

Usage:
    python smart_file_organizer.py
    # Then enter the directory path when prompted.

    Or programmatically:
        organizer = FileOrganizer(r"C:\Users\you\Downloads")
        organizer.organize()
"""

from pathlib import Path
import shutil


class FileOrganizer:
    """
    Scans a directory, classifies files by extension,
    creates category folders, and moves files into them.
    """

    # ── Extension → Category mapping ──────────────────────────────────
    CATEGORIES: dict[str, list[str]] = {
        "Images":    [".jpg", ".jpeg", ".png"],
        "Documents": [".pdf", ".docx", ".txt"],
        "Videos":    [".mp4", ".mkv"],
        "Code":      [".py", ".ipynb", ".js"],
    }

    def __init__(self, folder_path: str) -> None:
        """
        Initialize the organizer with the target directory.

        Args:
            folder_path: Absolute or relative path to the directory
                         whose files should be organized.

        Raises:
            FileNotFoundError: If the path does not exist.
            NotADirectoryError: If the path is not a directory.
        """
        self.folder_path = Path(folder_path)

        # ── Validate the provided path ────────────────────────────────
        if not self.folder_path.exists():
            raise FileNotFoundError(
                f"The path '{self.folder_path}' does not exist."
            )
        if not self.folder_path.is_dir():
            raise NotADirectoryError(
                f"The path '{self.folder_path}' is not a directory."
            )

        # Files discovered during scanning (populated by scan_files)
        self.files: list[Path] = []

        # Summary counters:  category → number of files moved
        self.summary: dict[str, int] = {}

    # ── Helper: determine which category a file belongs to ────────────
    def _get_category(self, file: Path) -> str:
        """
        Return the category name for a file based on its extension.
        Falls back to 'Others' if the extension is not mapped.
        """
        ext = file.suffix.lower()          # e.g. ".PDF" → ".pdf"
        for category, extensions in self.CATEGORIES.items():
            if ext in extensions:
                return category
        return "Others"

    # ── Step 1: Scan files ────────────────────────────────────────────
    def scan_files(self) -> list[Path]:
        """
        Scan the target directory for files (non-recursive).
        Directories and this script itself are ignored.

        Returns:
            A list of Path objects representing the discovered files.
        """
        self.files = [
            item
            for item in self.folder_path.iterdir()
            if item.is_file()                        # skip sub-folders
            and item.name != Path(__file__).name      # skip this script
        ]
        print(f"[SCAN] Found {len(self.files)} file(s) in '{self.folder_path}'.")
        return self.files

    # ── Step 2: Create category folders ───────────────────────────────
    def create_folders(self) -> None:
        """
        Determine which category folders are needed and create any
        that do not already exist.
        """
        # Collect the unique categories required for the scanned files
        needed = {self._get_category(f) for f in self.files}

        for category in needed:
            category_dir = self.folder_path / category
            if not category_dir.exists():
                category_dir.mkdir()
                print(f"[CREATE] Created folder: '{category}'")
            else:
                print(f"[EXISTS] Folder already exists: '{category}'")

    # ── Step 3: Move files into their category folders ────────────────
    def move_files(self) -> None:
        """
        Move each scanned file into its corresponding category folder.
        Updates the summary dict with counts per category.
        """
        self.summary.clear()

        for file in self.files:
            category = self._get_category(file)
            destination = self.folder_path / category / file.name

            # Handle name collisions by appending a numeric suffix
            counter = 1
            while destination.exists():
                stem = file.stem           # filename without extension
                suffix = file.suffix       # extension including the dot
                destination = (
                    self.folder_path / category / f"{stem}_{counter}{suffix}"
                )
                counter += 1

            shutil.move(str(file), str(destination))

            # Update the summary counter
            self.summary[category] = self.summary.get(category, 0) + 1

    # ── Step 4: Print a human-readable summary ────────────────────────
    def _print_summary(self) -> None:
        """Display a formatted summary of all file movements."""
        print("\n" + "=" * 45)
        print("  ORGANIZATION SUMMARY")
        print("=" * 45)

        total = 0
        for category, count in sorted(self.summary.items()):
            print(f"  {category:<15} │ {count} file(s)")
            total += count

        print("-" * 45)
        print(f"  {'Total':<15} │ {total} file(s)")
        print("=" * 45 + "\n")

    # ── Public entry-point: run the full pipeline ─────────────────────
    def organize(self) -> None:
        """
        Execute the complete organize pipeline:
            scan → create folders → move files → print summary.
        """
        self.scan_files()

        if not self.files:
            print("[INFO] No files to organize. Directory is empty or "
                  "contains only folders.")
            return

        self.create_folders()
        self.move_files()
        self._print_summary()
        print("[DONE] Files organized successfully!")


# ── Main entry-point ──────────────────────────────────────────────────
def main() -> None:
    """Prompt the user for a directory path and run the organizer."""
    print("\n╔══════════════════════════════════════╗")
    print("║     SMART FILE ORGANIZER  v1.0       ║")
    print("╚══════════════════════════════════════╝\n")

    folder_path = input("Enter the directory path to organize: ").strip().strip('"').strip("'")
    
    # Debug: Show what path is being checked
    resolved_path = Path(folder_path).resolve()
    print(f"[DEBUG] Checking path: {resolved_path}")
    print(f"[DEBUG] Path exists: {resolved_path.exists()}")
    print(f"[DEBUG] Is directory: {resolved_path.is_dir()}\n")

    try:
        organizer = FileOrganizer(folder_path)
        organizer.organize()
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
    except NotADirectoryError as e:
        print(f"[ERROR] {e}")
    except PermissionError:
        print("[ERROR] Permission denied. Try running as administrator.")
    except Exception as e:
        print(f"[ERROR] An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()
