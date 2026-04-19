import os
import shutil
import sqlite3
import getpass
import argparse
from pathlib import Path

# --- FOUNDATION v3.1.0 Skill Setup Script ---

### Start of modified code ###

import subprocess
import sys
import importlib.util

def check_dependencies():
    """Ensure required packages are installed with interactive prompting."""
    required = {'bcrypt': 'bcrypt'}
    
    for lib_name, pip_name in required.items():
        # Check if library is installed
        if importlib.util.find_spec(lib_name) is None:
            print(f"[!] '{lib_name}' is not installed.")
            choice = input(f"Would you like me to install '{lib_name}' via pip now? [y/N]: ").lower()
            
            if choice == 'y':
                print(f"Installing {lib_name}...")
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
                    print(f"Successfully installed {lib_name}.")
                except subprocess.CalledProcessError:
                    print(f"Error: Failed to install {lib_name}. Please install it manually.")
                    sys.exit(1)
            else:
                print(f"Cannot proceed without {lib_name}. Aborting.")
                sys.exit(1)
        else:
            print(f"  Dependency '{lib_name}' verified.")

        
def setup_logs(base_path):
    log_file = base_path / "volumes/logs/app.log"
    if not log_file.exists():
        log_file.touch()
        print("  Created empty log file") 


def setup_gitignore(base_path):
    print_step("Checking .gitignore...")
    gitignore_path = base_path / ".gitignore"
    standard_ignores = [
        "venv/",
        "__pycache__/",
        "*.pyc",
        ".env",
        "volumes/data/*.db",
        "volumes/data/*.db-journal",
        "volumes/data/*.db-wal",
        "volumes/logs/*.log",
        ".DS_Store",
    ]
    
    if not gitignore_path.exists():
        with open(gitignore_path, "w") as f:
            f.write("\n".join(standard_ignores) + "\n")
        print("  Created .gitignore with FOUNDATION defaults")
    else:
        print("  .gitignore already exists. Skipping.")



### End of modified code ###

def print_step(msg):
    print(f"\n[FOUNDATION] {msg}")

def check_project_root(base_path):
    """Ensure we're running in what looks like a project root."""
    marker = base_path / ".foundation"
    if not marker.exists():
        print(f"[!] Error: .foundation marker not found in {base_path}")
        print("    FOUNDATION setup must be run from the project root.")
        sys.exit(1)
    print("  Project root verified via .foundation marker.")

def setup_directories(base_path):
    print_step("Checking directory structure...")
    dirs = [
        "app/routes",
        "app/templates/partials",
        "app/static/css",
        "app/static/js",
        "volumes/config",
        "volumes/data",
        "volumes/logs",
        "deployment",
    ]
    for d in dirs:
        p = base_path / d
        if not p.exists():
            p.mkdir(parents=True, exist_ok=True)
            print(f"  Created: {d}")
        else:
            print(f"  Exists:  {d}")

def setup_env(base_path, skill_resources_path):
    print_step("Checking environment configuration...")
    env_file = base_path / ".env"
    example_template = skill_resources_path / ".env.example"
    local_example = base_path / ".env.example"
    
    # 1. Ensure .env.example exists in project root
    if not local_example.exists():
        if example_template.exists():
            shutil.copy(example_template, local_example)
            print("  Created .env.example from skill resources")
        else:
            print("  Warning: Skill resource .env.example not found.")
    
    # 2. Ensure .env exists
    if not env_file.exists():
        if local_example.exists():
            shutil.copy(local_example, env_file)
            print("  Created .env from .env.example")
        else:
            print("  Warning: Creating a default .env")
            env_file.write_text("DATABASE_URL=sqlite:///volumes/data/app.db\nSECRET_KEY=dev-secret-key\n")
    else:
        print("  .env already exists. Skipping.")

def init_db(base_path):
    print_step("Initializing Database...")
    db_path = base_path / "volumes/data/app.db"
    
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    # 🔹 FOUNDATION SPEC: SQLite WAL Mode
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    print(f"  Database initialized at {db_path} (WAL mode enabled)")
    return conn

def create_admin(conn, interactive=True):
    print_step("Create Admin User")
    
    # Check if admin already exists
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE is_admin = 1")
    if cursor.fetchone():
        print("  Admin user already exists. Skipping.")
        return

    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")

    if not interactive:
        if not email or not password:
            print("  Error: ADMIN_EMAIL and ADMIN_PASSWORD must be set in non-interactive mode.")
            return
        print(f"  Creating admin user '{email}' from environment variables.")
    else:
        if not email:
            email = input("  Enter admin email: ").strip()
        if not email:
            print("  Email cannot be empty. Skipping.")
            return

        if not password:
            password = getpass.getpass("  Enter admin password: ")
            confirm = getpass.getpass("  Confirm password: ")
            if password != confirm:
                print("  Passwords do not match. Aborting.")
                return

    try:
        import bcrypt
        # FOUNDATION SPEC: bcrypt for password hashing
        pwd_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(pwd_bytes, salt).decode('utf-8')
    except ImportError:
        print("  Warning: 'bcrypt' library not found. Falling back to insecure plaintext (NOT FOR PRODUCTION).")
        print("  Please run: pip install bcrypt")
        hashed = password

    try:
        conn.execute(
            "INSERT INTO users (email, password_hash, is_admin) VALUES (?, ?, ?)",
            (email, hashed, True)
        )
        conn.commit()
        print(f"  Admin user '{email}' created successfully.")
    except sqlite3.IntegrityError:
        print(f"  Error: User with email '{email}' already exists.")

def main():
    parser = argparse.ArgumentParser(description="FOUNDATION v3.1.0 Project Setup")
    parser.add_argument("--non-interactive", action="store_true", help="Run without user prompts")
    args = parser.parse_args()

    print("========================================")
    print("   FOUNDATION v3.1.0 Project Setup      ")
    print("========================================")
    
    base_path = Path(".").resolve()
    skill_resources_path = Path(__file__).parent.parent / "resources"

    # 1. Safety First
    check_project_root(base_path)
    if args.non_interactive:
        print("  Running in non-interactive mode.")
    else:
        check_dependencies() 
    
    # 2. Infrastructure
    setup_directories(base_path)
    setup_logs(base_path)
    setup_gitignore(base_path)
    
    # 3. Config & Data
    setup_env(base_path, skill_resources_path)
    conn = init_db(base_path)
    
    try:
        create_admin(conn, interactive=not args.non_interactive)
    finally:
        conn.close()
    
    print("\n[FOUNDATION] Setup complete!")

if __name__ == "__main__":
    main()
