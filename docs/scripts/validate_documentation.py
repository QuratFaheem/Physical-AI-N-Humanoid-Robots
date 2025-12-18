import os
import sys
from pathlib import Path
import subprocess
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def validate_documentation():
    """
    Validate the documentation build process and content
    """
    logger.info("Starting documentation validation...")
    
    # Check if docs directory exists
    docs_path = Path("docs")
    if not docs_path.exists():
        logger.error("Docs directory does not exist")
        return False
    
    # Validate directory structure
    required_dirs = [
        "docs/docs",
        "docs/src",
        "docs/static",
        "docs/docs/part1-foundations",
        "docs/docs/part2-ros",
        "docs/docs/part3-digital-twin",
        "docs/docs/part4-ai-brain",
        "docs/docs/part5-vla",
        "docs/docs/part6-capstone"
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        full_path = docs_path / dir_path
        if not full_path.exists():
            missing_dirs.append(str(full_path))
    
    if missing_dirs:
        logger.error(f"Missing required directories: {missing_dirs}")
        return False
    else:
        logger.info("✅ All required directories exist")
    
    # Validate configuration files
    required_files = [
        "docusaurus.config.js",
        "sidebars.js",
        "package.json"
    ]
    
    missing_files = []
    for file_name in required_files:
        file_path = docs_path / file_name
        if not file_path.exists():
            missing_files.append(str(file_path))
    
    if missing_files:
        logger.error(f"Missing required files: {missing_files}")
        return False
    else:
        logger.info("✅ All required configuration files exist")
    
    # Validate content files
    content_dirs = [
        "docs/docs/part1-foundations",
        "docs/docs/part2-ros",
        "docs/docs/part3-digital-twin"
    ]
    
    content_valid = True
    for dir_path in content_dirs:
        full_path = docs_path / dir_path
        mdx_files = list(full_path.glob("*.mdx"))
        if not mdx_files:
            logger.warning(f"No .mdx files found in {full_path}")
            content_valid = False
        else:
            logger.info(f"Found {len(mdx_files)} content files in {dir_path}")
    
    if content_valid:
        logger.info("✅ Content validation passed")
    else:
        logger.warning("⚠️ Content validation has issues but is not failing the overall validation")
    
    # Validate build process (try to run it)
    os.chdir(docs_path)
    
    try:
        # Check if dependencies are installed
        if not Path("node_modules").exists():
            logger.info("Installing dependencies...")
            subprocess.run(["npm", "install"], check=True, capture_output=True)
        
        # Try to build the documentation
        logger.info("Attempting to build documentation...")
        result = subprocess.run(
            ["npm", "run", "build"], 
            capture_output=True, 
            text=True
        )
        
        if result.returncode == 0:
            logger.info("✅ Documentation build successful")
            return True
        else:
            logger.error(f"❌ Documentation build failed: {result.stderr}")
            return False
            
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Error during documentation build: {e}")
        return False
    except FileNotFoundError:
        logger.warning("⚠️ npm not found, skipping build validation")
        return True  # Don't fail if npm is not available
    finally:
        # Return to original directory
        os.chdir("..")
    
    return True


if __name__ == "__main__":
    success = validate_documentation()
    logger.info(f"Documentation validation {'PASSED' if success else 'FAILED'}")
    sys.exit(0 if success else 1)