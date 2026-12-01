
import time
import subprocess
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

PROJECT_DIR = Path(__file__).resolve().parent
DEBOUNCE_SECONDS = 20

IGNORED_PARTS = {
    ".git",
    ".ipynb_checkpoints",
    "__pycache__",
    "extracted",
    "external_images",
}

IGNORED_SUFFIXES = {".pyc", ".tmp", ".swp"}

def should_ignore(path):
    path = Path(path)

    if any(part in IGNORED_PARTS for part in path.parts):
        return True

    if path.name.startswith("~$"):
        return True

    if path.suffix.lower() in IGNORED_SUFFIXES:
        return True

    return False

def run_git(*args):
    return subprocess.run(
        ["git", *args],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )

def sync_to_github():
    print("\nChecking project changes...")

    result = run_git("add", "-A")
    if result.returncode != 0:
        print("Git add failed:", result.stderr)
        return

    result = run_git("diff", "--cached", "--quiet")

    if result.returncode == 0:
        print("No new changes to upload.")
        return

    if result.returncode != 1:
        print("Could not check staged changes:", result.stderr)
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message = f"Automatic update: {timestamp}"

    result = run_git("commit", "-m", message)

    if result.returncode != 0:
        print("Commit failed:", result.stderr)
        return

    print("Changes committed successfully.")

    result = run_git("push", "origin", "main")

    if result.returncode == 0:
        print("Successfully pushed changes to GitHub!")
    else:
        print("Push failed. Your local commit is محفوظ.")
        print(result.stderr)

class ChangeHandler(FileSystemEventHandler):
    def __init__(self):
        self.last_change = 0

    def on_any_event(self, event):
        if event.is_directory:
            return

        if should_ignore(event.src_path):
            return

        if event.event_type not in {"created", "modified", "deleted", "moved"}:
            return

        self.last_change = time.time()
        print("Project file change detected. Waiting for saving to finish...")

    def on_moved(self, event):
        if should_ignore(event.dest_path):
            return
        self.last_change = time.time()

handler = ChangeHandler()
observer = Observer()
observer.schedule(handler, str(PROJECT_DIR), recursive=True)

print("Automatic GitHub sync is running.")
print("It checks for saved changes and waits 20 seconds before syncing.")
print("Keep this window open while you work.")
print("Press Ctrl+C to stop.")

observer.start()

try:
    while True:
        time.sleep(2)

        if handler.last_change and time.time() - handler.last_change >= DEBOUNCE_SECONDS:
            handler.last_change = 0
            sync_to_github()

except KeyboardInterrupt:
    observer.stop()
    print("\nAutomatic sync stopped.")

observer.join()
