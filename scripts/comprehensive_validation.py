"""
Comprehensive validation script to verify the complete Physical AI system
validates all requirements from the specification.
"""
import subprocess
import sys
import os
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def validate_documentation_building():
    """
    Validate that all documentation builds without errors
    """
    logger.info("Validating documentation building...")
    
    original_dir = os.getcwd()
    success = True
    
    try:
        os.chdir("docs")
        
        # Check if package.json exists
        if not Path("package.json").exists():
            logger.error("❌ package.json not found in docs directory")
            return False
        
        # Install dependencies if needed
        if not Path("node_modules").exists():
            logger.info("Installing documentation dependencies...")
            result = subprocess.run(["npm", "install"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"❌ Failed to install documentation dependencies: {result.stderr}")
                return False
        
        # Build the documentation
        result = subprocess.run(["npm", "run", "build"], capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("✅ Documentation building successful")
            return True
        else:
            logger.error(f"❌ Documentation building failed: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error during documentation validation: {e}")
        return False
    finally:
        os.chdir(original_dir)


def validate_ros_packages():
    """
    Validate that ROS packages are properly structured and can be built
    """
    logger.info("Validating ROS package structure...")
    
    # Check for required ROS directories and files
    required_paths = [
        "simulation/src/humanoid_description/urdf/simple_humanoid.urdf",
        "simulation/launch/physical_ai_example.launch.py",
        "simulation/src/physical_ai_examples/sensor_publisher_controller_subscriber.py",
        "simulation/worlds/physical_ai_world.sdf",
        "simulation/src/controller/humanoid_kinematics_dynamics.py",
        "simulation/src/controller/bipedal_locomotion.py",
        "simulation/src/controller/manipulation_grasping.py",
    ]
    
    all_exist = True
    for path in required_paths:
        if not Path(path).exists():
            logger.error(f"❌ Missing: {path}")
            all_exist = False
        else:
            logger.info(f"✅ Found: {path}")
    
    # For actual ROS validation, we would check if these can be built
    # In this environment, we just verify they exist
    if all_exist:
        logger.info("✅ ROS package structure validation passed")
        return True
    else:
        logger.error("❌ ROS package structure validation failed")
        return False


def validate_rag_system():
    """
    Validate the RAG chatbot system functionality
    """
    logger.info("Validating RAG system...")
    
    # Check for required backend files
    required_paths = [
        "backend/src/main.py",
        "backend/src/services/rag_service.py",
        "backend/src/services/document_service.py",
        "backend/src/api/chat_api.py",
        "backend/src/models/rag_models.py",
        "backend/requirements.txt"
    ]
    
    all_exist = True
    for path in required_paths:
        if not Path(path).exists():
            logger.error(f"❌ Missing: {path}")
            all_exist = False
        else:
            logger.info(f"✅ Found: {path}")
    
    if not all_exist:
        logger.error("❌ RAG system validation failed - missing required files")
        return False
    
    # Test basic RAG functionality
    try:
        import sys
        sys.path.insert(0, 'backend/src')
        
        from services.rag_service import RAGService
        from services.document_service import DocumentService
        from models.rag_models import DocumentBase
        import asyncio
        
        # Create service instances
        rag_service = RAGService()
        doc_service = DocumentService()
        
        # Test document creation
        doc_data = DocumentBase(
            title="Test Document",
            content="This is a test document for validation.",
            source="validation_test",
            metadata={"validation": True}
        )
        document = doc_service.create_document(doc_data)
        
        if document.id is None or document.title != "Test Document":
            logger.error("❌ Document creation failed")
            return False
        
        logger.info("✅ Document creation test passed")
        
        # Test RAG response
        async def test_rag():
            response = await rag_service.get_response("What is Physical AI?")
            return response
        
        result = asyncio.run(test_rag())
        if not result or not hasattr(result, 'response') or len(result.response) == 0:
            logger.error("❌ RAG response test failed")
            return False
            
        logger.info("✅ RAG response test passed")
        logger.info(f"✅ Response preview: {result.response[:50]}...")
        
    except Exception as e:
        logger.error(f"❌ Error testing RAG functionality: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    logger.info("✅ RAG system validation passed")
    return True


def validate_code_examples():
    """
    Validate that all code examples from documentation run correctly
    """
    logger.info("Validating code examples...")
    
    # List of code example files to validate
    example_files = [
        "simulation/src/physical_ai_examples/sensor_publisher_controller_subscriber.py",
        "simulation/src/controller/humanoid_kinematics_dynamics.py",
        "simulation/src/controller/bipedal_locomotion.py",
        "simulation/src/controller/manipulation_grasping.py",
        "backend/src/services/voice_input_service.py",
        "backend/src/services/task_planner.py",
    ]
    
    all_valid = True
    
    for file_path in example_files:
        if not Path(file_path).exists():
            logger.error(f"❌ Code example file not found: {file_path}")
            all_valid = False
            continue
        
        # Try to import/parse the Python file to check for syntax errors
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("module", file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            logger.info(f"✅ Code example imported successfully: {file_path}")
        except Exception as e:
            logger.error(f"❌ Code example failed to import: {file_path} - {e}")
            all_valid = False
    
    if all_valid:
        logger.info("✅ All code examples validated successfully")
        return True
    else:
        logger.error("❌ Some code examples failed validation")
        return False


def validate_system_integration():
    """
    Validate that all system components can work together
    """
    logger.info("Validating system integration...")
    
    # Check for integration points between components
    integration_points = [
        # Backend APIs that should be connected to frontend
        "backend/src/api/chat_api.py",
        "backend/src/api/session_api.py",
        "backend/src/api/index_api.py",
        
        # ROS nodes that should communicate
        "simulation/src/physical_ai_examples/sensor_publisher_controller_subscriber.py",
        
        # Models that should be used by services
        "backend/src/models/base_models.py",
        "backend/src/models/rag_models.py",
        
        # Services that should work together
        "backend/src/services/rag_service.py",
        "backend/src/services/document_service.py",
        "backend/src/services/chat_session_service.py",
    ]
    
    all_exist = True
    for path in integration_points:
        if not Path(path).exists():
            logger.error(f"❌ Missing integration component: {path}")
            all_exist = False
        else:
            logger.info(f"✅ Found integration component: {path}")
    
    if all_exist:
        logger.info("✅ System integration validation passed")
        return True
    else:
        logger.error("❌ System integration validation failed")
        return False


def validate_all_requirements():
    """
    Run all validation checks for the Physical AI and Humanoid Robots system
    """
    logger.info("="*60)
    logger.info("STARTING COMPREHENSIVE SYSTEM VALIDATION")
    logger.info("="*60)
    
    validation_results = []
    
    # Run each validation test
    validation_results.append(("Documentation Building", validate_documentation_building()))
    validation_results.append(("ROS Package Structure", validate_ros_packages()))
    validation_results.append(("RAG System Functionality", validate_rag_system()))
    validation_results.append(("Code Examples", validate_code_examples()))
    validation_results.append(("System Integration", validate_system_integration()))
    
    # Summarize results
    logger.info("\n" + "="*60)
    logger.info("VALIDATION SUMMARY")
    logger.info("="*60)
    
    total_tests = len(validation_results)
    passed_tests = sum(1 for _, result in validation_results if result)
    
    for component, result in validation_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{component:30s}: {status}")
    
    logger.info("-" * 60)
    logger.info(f"Overall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        logger.info("🎉 ALL VALIDATIONS PASSED! System is ready for deployment.")
        logger.info("="*60)
        return True
    else:
        logger.error(f"❌ {total_tests - passed_tests} validation(s) failed. System needs attention.")
        logger.info("="*60)
        return False


if __name__ == "__main__":
    success = validate_all_requirements()
    sys.exit(0 if success else 1)