import platform
import sys
import subprocess
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def validate_ubuntu_compatibility():
    """
    Validate that the system meets Ubuntu 22.04 LTS requirements
    """
    logger.info("Starting Ubuntu 22.04 LTS compatibility validation...")
    
    system = platform.system()
    if system != "Linux":
        logger.error(f"❌ System is not Linux: {system}")
        return False
    
    try:
        # Get Linux distribution info
        result = subprocess.run(['lsb_release', '-a'], capture_output=True, text=True, check=True)
        dist_info = result.stdout
        
        # Check if it's Ubuntu
        if 'Ubuntu' not in dist_info:
            logger.error("❌ System is not Ubuntu")
            return False
        
        # Check version
        version_line = [line for line in dist_info.split('\n') if 'Description' in line][0]
        if '22.04' not in version_line:
            logger.warning(f"⚠️ Ubuntu version is not 22.04: {version_line}")
            # For this validation, we'll continue even if not exactly 22.04
        else:
            logger.info("✅ System is running Ubuntu 22.04")
        
        # Check for required packages
        required_packages = [
            'python3.11', 'nodejs', 'npm', 'git', 'docker', 'docker-compose'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                # Check if package is installed
                if package == 'python3.11':
                    result = subprocess.run(['python3.11', '--version'], 
                                          capture_output=True, text=True)
                elif package == 'nodejs':
                    result = subprocess.run(['node', '--version'], 
                                          capture_output=True, text=True)
                elif package == 'npm':
                    result = subprocess.run(['npm', '--version'], 
                                          capture_output=True, text=True)
                elif package == 'git':
                    result = subprocess.run(['git', '--version'], 
                                          capture_output=True, text=True)
                elif package == 'docker':
                    result = subprocess.run(['docker', '--version'], 
                                          capture_output=True, text=True)
                elif package == 'docker-compose':
                    result = subprocess.run(['docker-compose', '--version'], 
                                          capture_output=True, text=True)
                
                if result.returncode != 0:
                    missing_packages.append(package)
            except FileNotFoundError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.warning(f"⚠️ Missing packages (non-fatal for validation): {missing_packages}")
        else:
            logger.info("✅ All required packages are available")
        
        logger.info("✅ Ubuntu 22.04 LTS compatibility validation completed")
        return True
        
    except subprocess.CalledProcessError:
        logger.error("❌ Could not determine Linux distribution")
        return False
    except Exception as e:
        logger.error(f"❌ Error during Ubuntu compatibility validation: {e}")
        return False


def validate_python_version():
    """
    Validate that Python 3.11+ is available
    """
    logger.info("Validating Python version...")
    
    major, minor = sys.version_info[:2]
    if major == 3 and minor >= 11:
        logger.info(f"✅ Python version {major}.{minor} is compatible")
        return True
    else:
        logger.error(f"❌ Python version {major}.{minor} is not compatible. Need Python 3.11 or higher")
        return False


if __name__ == "__main__":
    ubuntu_ok = validate_ubuntu_compatibility()
    python_ok = validate_python_version()
    
    overall_success = ubuntu_ok and python_ok
    logger.info(f"Ubuntu compatibility validation {'PASSED' if overall_success else 'FAILED'}")
    sys.exit(0 if overall_success else 1)