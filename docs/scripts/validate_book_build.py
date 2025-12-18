import subprocess
import sys
import os
from pathlib import Path


def validate_book_build():
    """
    Validate that the Docusaurus book builds without errors
    """
    print("Starting book build validation...")
    
    # Navigate to the docs directory
    docs_path = Path("docs")
    os.chdir(docs_path)
    
    # Install dependencies if not already installed
    if not Path("node_modules").exists():
        print("Installing dependencies...")
        try:
            subprocess.run(["npm", "install"], check=True)
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            sys.exit(1)
    
    # Attempt to build the book
    print("Building the book...")
    try:
        result = subprocess.run(["npm", "run", "build"], check=True)
        print("✅ Book build successful!")
        print("Build output is in the 'build' directory")
        return True
    except subprocess.CalledProcessError:
        print("❌ Book build failed!")
        return False
    finally:
        # Return to original directory
        os.chdir("..")


if __name__ == "__main__":
    success = validate_book_build()
    sys.exit(0 if success else 1)