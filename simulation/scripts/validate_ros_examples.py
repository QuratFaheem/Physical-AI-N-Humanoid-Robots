import os
import sys
from pathlib import Path
import ast
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def validate_ros_examples():
    """
    Validate all ROS 2 examples in the simulation directory
    """
    logger.info("Starting ROS examples validation...")
    
    simulation_path = Path("simulation")
    
    # Find all Python files in the simulation/src directory
    python_files = list(simulation_path.rglob("*.py"))
    
    logger.info(f"Found {len(python_files)} Python files to validate")
    
    success_count = 0
    failure_count = 0
    failed_files = []
    
    for py_file in python_files:
        if validate_single_file(py_file):
            success_count += 1
        else:
            failure_count += 1
            failed_files.append(str(py_file))
    
    logger.info(f"Validation Results: {success_count} passed, {failure_count} failed")
    
    if failed_files:
        logger.error(f"Failed files: {failed_files}")
        return False
    else:
        logger.info("✅ All ROS examples validated successfully")
        return True


def validate_single_file(file_path):
    """
    Validate a single Python file for basic ROS 2 patterns
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the file to check for syntax errors
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            logger.error(f"Syntax error in {file_path}: {e}")
            return False
        
        # Check for basic ROS 2 import patterns
        has_ros_imports = False
        lines = content.split('\n')
        
        ros_import_patterns = [
            'import rclpy',
            'from rclpy',
            'import ros2',
            'Node',
        ]
        
        for line in lines:
            # Skip comments and docstrings
            stripped = line.strip()
            if stripped.startswith('#') or stripped.startswith('"""') or stripped.startswith("'''"):
                continue
            
            for pattern in ros_import_patterns:
                if pattern in line:
                    has_ros_imports = True
                    break
        
        # Log result
        if has_ros_imports:
            logger.info(f"✅ {file_path} - Valid ROS 2 pattern detected")
        else:
            logger.info(f"ℹ️ {file_path} - No ROS-specific patterns detected (might be utility code)")
        
        return True
        
    except Exception as e:
        logger.error(f"Error validating {file_path}: {e}")
        return False


def validate_ros_launch_files():
    """
    Validate ROS 2 launch files
    """
    logger.info("Validating ROS 2 launch files...")
    
    launch_path = Path("simulation/launch")
    if not launch_path.exists():
        logger.warning("Launch directory does not exist")
        return True
    
    launch_files = list(launch_path.rglob("*.py"))
    logger.info(f"Found {len(launch_files)} launch files to validate")
    
    success_count = 0
    failure_count = 0
    
    for launch_file in launch_files:
        try:
            with open(launch_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the launch file to check for syntax errors
            try:
                tree = ast.parse(content)
                logger.info(f"✅ {launch_file} - Valid Python syntax")
                success_count += 1
            except SyntaxError as e:
                logger.error(f"Syntax error in {launch_file}: {e}")
                failure_count += 1
                
        except Exception as e:
            logger.error(f"Error validating {launch_file}: {e}")
            failure_count += 1
    
    logger.info(f"Launch file validation: {success_count} passed, {failure_count} failed")
    return failure_count == 0


def validate_urdf_files():
    """
    Validate URDF files for basic XML structure
    """
    logger.info("Validating URDF files...")
    
    import xml.etree.ElementTree as ET
    
    urdf_path = Path("simulation/src/humanoid_description/urdf")
    if not urdf_path.exists():
        logger.warning("URDF directory does not exist")
        return True
    
    urdf_files = list(urdf_path.rglob("*.urdf"))
    logger.info(f"Found {len(urdf_files)} URDF files to validate")
    
    success_count = 0
    failure_count = 0
    
    for urdf_file in urdf_files:
        try:
            tree = ET.parse(urdf_file)
            root = tree.getroot()
            
            # Basic validation: check if it's a robot element
            if root.tag == 'robot':
                logger.info(f"✅ {urdf_file} - Valid URDF structure")
                success_count += 1
            else:
                logger.error(f"❌ {urdf_file} - Not a valid robot URDF")
                failure_count += 1
                
        except ET.ParseError as e:
            logger.error(f"XML parsing error in {urdf_file}: {e}")
            failure_count += 1
        except Exception as e:
            logger.error(f"Error validating {urdf_file}: {e}")
            failure_count += 1
    
    logger.info(f"URDF validation: {success_count} passed, {failure_count} failed")
    return failure_count == 0


if __name__ == "__main__":
    success1 = validate_ros_examples()
    success2 = validate_ros_launch_files()
    success3 = validate_urdf_files()
    
    overall_success = success1 and success2 and success3
    logger.info(f"ROS examples validation {'PASSED' if overall_success else 'FAILED'}")
    sys.exit(0 if overall_success else 1)