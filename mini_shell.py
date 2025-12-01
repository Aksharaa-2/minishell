import os
import subprocess
import psutil
import difflib
import shutil
import time

# Optional voice recognition
try:
    import speech_recognition as sr
    voice_enabled = True
except ImportError:
    voice_enabled = False


def execute_command(cmd):
    """Run shell/system commands safely."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr:
            print(f"\033[91m{result.stderr.strip()}\033[0m")
    except Exception as e:
        print(f"\033[91mError executing command: {e}\033[0m")


def system_info():
    """Display system information."""
    print("\n\033[93m=== SYSTEM INFORMATION ===\033[0m")
    print(f"CPU Usage: {psutil.cpu_percent()}%")
    print(f"Memory Usage: {psutil.virtual_memory().percent}%")
    print(f"Disk Usage: {psutil.disk_usage('/').percent}%")
    print(f"Number of Cores: {psutil.cpu_count(logical=True)}")
    print(f"Battery: {psutil.sensors_battery().percent if psutil.sensors_battery() else 'N/A'}%")
    print("============================\n")


def ai_help(command):
    """Explain the purpose of a command."""
    explanations = {
        "ls": "Lists all files and directories in the current directory.",
        "cd": "Changes the current working directory.",
        "mkdir": "Creates a new directory.",
        "cat": "Displays the content of a file.",
        "clear": "Clears the screen output.",
        "cut": "Copies the content of one file to another.",
        "find": "Searches for files by name in the current directory.",
        "sysinfo": "Displays system information like CPU, memory, and disk usage.",
        "backup": "Creates a zip backup of a folder.",
        "exit": "Exits the mini shell.",
        "voice": "Listens to your voice command (if enabled)."
    }
    return explanations.get(command, "No AI help available for this command.")


def suggest_command(cmd, commands):
    """Suggest the nearest matching command if a typo is made."""
    matches = difflib.get_close_matches(cmd, commands)
    if matches:
        print(f"Did you mean: {matches[0]} ?")


def voice_command():
    """Accept and execute commands via microphone."""
    if not voice_enabled:
        print("Voice command feature not available. Install SpeechRecognition + PyAudio.")
        return

    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening... (Say something like 'create folder test')")
        audio = r.listen(source)

        try:
            command = r.recognize_google(audio).lower()
            print(f"You said: {command}")
            process_voice_command(command)
        except sr.UnknownValueError:
            print("Could not understand audio.")
        except sr.RequestError:
            print("Speech recognition service unavailable.")


def process_voice_command(command):
    """Map spoken words to real shell actions."""
    if "create folder" in command:
        folder_name = command.replace("create folder", "").strip()
        if folder_name:
            os.makedirs(folder_name, exist_ok=True)
            print(f"Folder '{folder_name}' created.")
    elif "show files" in command:
        execute_command("ls")
    elif "system info" in command:
        system_info()
    else:
        print("Voice command not recognized.")


def find_file(filename, directory='.'):
    """Recursively search for a file."""
    for root, dirs, files in os.walk(directory):
        if filename in files:
            print(f"Found: {os.path.join(root, filename)}")


def backup_folder(folder_name):
    """Create a zip backup of a given folder."""
    if os.path.exists(folder_name):
        backup_name = f"{folder_name}_backup_{int(time.time())}.zip"
        shutil.make_archive(backup_name.replace(".zip", ""), 'zip', folder_name)
        print(f"Backup created: {backup_name}")
    else:
        print("Folder not found.")


def shell():
    """Main shell loop."""
    commands = ["ls", "cd", "mkdir", "cat", "clear", "cut", "find", "sysinfo", "backup", "exit", "voice"]
    print("\n\033[96m=== Welcome to Mini-Shell (Python 3.11.8 Compatible) ===\033[0m")
    print("Type 'help' for AI-assisted command explanations.\n")

    while True:
        try:
            cmd = input("\033[92mmini-shell> \033[0m").strip()

            if not cmd:
                continue

            if cmd == "exit":
                print("\033[91mExiting mini shell... Goodbye!\033[0m")
                break

            elif cmd == "help":
                for c in commands:
                    print(f"{c:<10} - {ai_help(c)}")

            elif cmd.startswith("cd"):
                path = cmd[3:].strip()
                if path:
                    try:
                        os.chdir(path)
                    except FileNotFoundError:
                        print(f"\033[91mNo such directory: {path}\033[0m")
                else:
                    print(os.getcwd())

            elif cmd == "ls":
                execute_command("dir" if os.name == "nt" else "ls")

            elif cmd.startswith("mkdir"):
                folder = cmd[6:].strip()
                os.makedirs(folder, exist_ok=True)
                print(f"Folder '{folder}' created successfully.")

            elif cmd.startswith("cat"):
                file = cmd[4:].strip()
                if os.path.exists(file):
                    with open(file, 'r') as f:
                        print(f.read())
                else:
                    print("File not found.")

            elif cmd.startswith("cut"):
                parts = cmd.split()
                if len(parts) == 3:
                    src, dest = parts[1], parts[2]
                    try:
                        shutil.copy(src, dest)
                        print(f"Copied content from {src} to {dest}.")
                    except Exception as e:
                        print(f"Error: {e}")
                else:
                    print("Usage: cut source.txt destination.txt")

            elif cmd.startswith("find"):
                name = cmd.split(maxsplit=1)[1] if len(cmd.split()) > 1 else ""
                if name:
                    find_file(name)
                else:
                    print("Usage: find filename")

            elif cmd == "sysinfo":
                system_info()

            elif cmd.startswith("backup"):
                folder_name = cmd.split(maxsplit=1)[1] if len(cmd.split()) > 1 else ""
                if folder_name:
                    backup_folder(folder_name)
                else:
                    print("Usage: backup foldername")

            elif cmd == "clear":
                os.system("cls" if os.name == "nt" else "clear")

            elif cmd == "voice":
                voice_command()

            else:
                suggest_command(cmd, commands)

        except KeyboardInterrupt:
            print("\n\033[91mSession terminated by user.\033[0m")
            break


if __name__ == "__main__":
    shell()
