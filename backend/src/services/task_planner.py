"""
LLM-based Task Planner for Humanoid Robot

This module converts natural language tasks to ROS 2 action graphs using LLMs.
"""
import json
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from ..services.rag_service import RAGService
from ..models.base_models import Document


class TaskGraph(BaseModel):
    """
    Represents a task as a graph of actions
    """
    nodes: List[Dict[str, Any]]  # List of actions to perform
    edges: List[Dict[str, str]]  # Dependencies between actions
    start_node: str  # The starting node of the graph
    end_node: str    # The final node of the graph


class TaskPlanner:
    """
    Converts natural language tasks to executable action graphs
    """
    
    def __init__(self, rag_service: RAGService):
        self.rag_service = rag_service
        
        # Define basic robot capabilities
        self.capabilities = {
            'locomotion': [
                'move_forward', 'move_backward', 
                'turn_left', 'turn_right',
                'walk_to_location'
            ],
            'manipulation': [
                'pick_up_object', 'place_object',
                'grasp_object', 'release_object',
                'move_arm_to_position'
            ],
            'navigation': [
                'find_path', 'avoid_obstacle',
                'localize', 'map_environment'
            ],
            'perception': [
                'detect_object', 'recognize_object',
                'track_object', 'measure_distance'
            ],
            'communication': [
                'speak_text', 'listen_for_speech',
                'display_message'
            ]
        }
    
    async def plan_task(self, natural_language_task: str) -> TaskGraph:
        """
        Plan a task graph from natural language description
        
        Args:
            natural_language_task: Human-readable task description
            
        Returns:
            TaskGraph representing the plan
        """
        # First, use the RAG system to get relevant context about the task
        rag_response = await self.rag_service.get_response(
            message=f"Explain how to accomplish this task: {natural_language_task}",
            use_selected_text=False  # Use full knowledge base
        )
        
        # Generate a task plan using the LLM with context from RAG
        task_plan = self._generate_task_plan(natural_language_task, rag_response.response)
        
        return task_plan
    
    def _generate_task_plan(self, task_description: str, context: str) -> TaskGraph:
        """
        Generate a task plan based on the task description and context
        """
        # This is a simplified example - in a real implementation,
        # this would involve calling an LLM to parse the task
        
        # Example: Parse a simple task description
        nodes = []
        edges = []
        
        # Convert task description to lowercase for easier matching
        task_lower = task_description.lower()
        
        # Example task parsing logic
        if "pick up" in task_lower and "place" in task_lower:
            # Example: "Pick up the red ball and place it on the table"
            nodes = [
                {"id": "1", "type": "perception", "action": "detect_object", "params": {"object_type": "red ball"}},
                {"id": "2", "type": "navigation", "action": "navigate_to_location", "params": {"target": "object_location"}},
                {"id": "3", "type": "manipulation", "action": "pick_up_object", "params": {"object_type": "red ball"}},
                {"id": "4", "type": "navigation", "action": "navigate_to_location", "params": {"target": "table"}},
                {"id": "5", "type": "manipulation", "action": "place_object", "params": {"location": "table"}}
            ]
            edges = [
                {"from": "1", "to": "2"},
                {"from": "2", "to": "3"},
                {"from": "3", "to": "4"},
                {"from": "4", "to": "5"}
            ]
            start_node = "1"
            end_node = "5"
        
        elif "walk to" in task_lower or "go to" in task_lower:
            # Example: "Walk to the kitchen"
            nodes = [
                {"id": "1", "type": "navigation", "action": "find_path", "params": {"destination": self._extract_location(task_description)}},
                {"id": "2", "type": "locomotion", "action": "move_to_destination", "params": {"path": "calculated_path"}}
            ]
            edges = [{"from": "1", "to": "2"}]
            start_node = "1"
            end_node = "2"
        
        elif "turn" in task_lower or "rotate" in task_lower:
            # Example: "Turn left" or "Rotate 90 degrees right"
            angle = self._extract_angle(task_description) or 90
            direction = "left" if "left" in task_lower else "right"
            
            nodes = [
                {"id": "1", "type": "locomotion", "action": "turn", "params": {"direction": direction, "angle": angle}}
            ]
            edges = []
            start_node = "1"
            end_node = "1"
        
        elif "speak" in task_lower or "say" in task_lower:
            # Example: "Say 'Hello, how are you?'"
            text_to_say = self._extract_speech_content(task_description)
            
            nodes = [
                {"id": "1", "type": "communication", "action": "speak_text", "params": {"text": text_to_say}}
            ]
            edges = []
            start_node = "1"
            end_node = "1"
        
        else:
            # Default: unrecognized task
            nodes = [
                {"id": "1", "type": "system", "action": "unknown_task", "params": {"description": task_description}}
            ]
            edges = []
            start_node = "1"
            end_node = "1"
        
        return TaskGraph(
            nodes=nodes,
            edges=edges,
            start_node=start_node,
            end_node=end_node
        )
    
    def _extract_location(self, task: str) -> str:
        """
        Extract location from task description (simplified)
        """
        # This is a simple keyword-based extraction
        # In a real implementation, this would use more sophisticated NLP
        keywords = ["kitchen", "living room", "bedroom", "bathroom", "office", "table", "chair"]
        task_lower = task.lower()
        
        for keyword in keywords:
            if keyword in task_lower:
                return keyword
        
        return "unknown_location"
    
    def _extract_angle(self, task: str) -> Optional[int]:
        """
        Extract angle from task description (simplified)
        """
        import re
        # Look for numbers followed by degree-related words
        pattern = r'(\d+)\s*(degrees|degree|deg)'
        match = re.search(pattern, task, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        # Look for common angles in words
        if "90" in task:
            return 90
        elif "180" in task:
            return 180
        elif "45" in task:
            return 45
        elif "30" in task:
            return 30
        
        return None
    
    def _extract_speech_content(self, task: str) -> str:
        """
        Extract speech content from task description (simplified)
        """
        import re
        # Look for text within quotes
        pattern = r'["\']([^"\']+)["\']'
        matches = re.findall(pattern, task)
        if matches:
            return matches[0]  # Return first quoted string
        
        # If no quotes, return the part after "say" or "speak"
        if "say" in task.lower():
            parts = task.lower().split("say")
            if len(parts) > 1:
                return parts[1].strip()
        elif "speak" in task.lower():
            parts = task.lower().split("speak")
            if len(parts) > 1:
                return parts[1].strip()
        
        return task  # Return the whole task if nothing else works


class ActionExecutor:
    """
    Executes actions from the task graph
    """
    
    def __init__(self, task_planner: TaskPlanner):
        self.task_planner = task_planner
        self.current_task_graph = None
        self.completed_nodes = set()
        self.failed_nodes = set()
    
    async def execute_task(self, natural_language_task: str) -> Dict[str, Any]:
        """
        Execute a natural language task by planning and executing the task graph
        """
        # Plan the task
        task_graph = await self.task_planner.plan_task(natural_language_task)
        self.current_task_graph = task_graph
        self.completed_nodes = set()
        self.failed_nodes = set()
        
        print(f"Executing task: {natural_language_task}")
        print(f"Task graph has {len(task_graph.nodes)} nodes")
        
        # Execute the graph starting from the start node
        result = await self._execute_graph(task_graph)
        
        return {
            "success": not self.failed_nodes,
            "completed_nodes": list(self.completed_nodes),
            "failed_nodes": list(self.failed_nodes),
            "original_task": natural_language_task,
            "execution_result": result
        }
    
    async def _execute_graph(self, task_graph: TaskGraph) -> Dict[str, Any]:
        """
        Execute the task graph
        """
        # For this example, we'll do a simple execution
        # In a real implementation, this would involve calling ROS 2 services/actions
        
        execution_results = []
        
        # Find all nodes that don't have incoming edges (can be executed first)
        ready_nodes = self._get_ready_nodes(task_graph)
        
        while ready_nodes and not self.failed_nodes:
            # Execute one of the ready nodes
            node = ready_nodes.pop(0)
            
            result = await self._execute_node(node)
            execution_results.append(result)
            
            if result["status"] == "success":
                self.completed_nodes.add(node["id"])
            else:
                self.failed_nodes.add(node["id"])
                break  # Stop on first failure for this simple implementation
            
            # Update ready nodes based on completed nodes
            ready_nodes = self._get_ready_nodes(task_graph)
        
        return {
            "execution_results": execution_results,
            "completed_count": len(self.completed_nodes),
            "failed_count": len(self.failed_nodes)
        }
    
    def _get_ready_nodes(self, task_graph: TaskGraph) -> List[Dict]:
        """
        Get nodes that are ready to be executed (dependencies met)
        """
        ready = []
        
        for node in task_graph.nodes:
            if node["id"] in self.completed_nodes or node["id"] in self.failed_nodes:
                continue  # Already processed
            
            # Check if all dependencies are completed
            is_ready = True
            for edge in task_graph.edges:
                if edge["to"] == node["id"] and edge["from"] not in self.completed_nodes:
                    is_ready = False
                    break
            
            if is_ready:
                ready.append(node)
        
        return ready
    
    async def _execute_node(self, node: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single node in the task graph
        """
        # In a real implementation, this would call ROS 2 services/actions
        # For this example, we'll simulate the execution
        
        print(f"Executing node {node['id']}: {node['action']} with params {node['params']}")
        
        # Simulate execution delay
        import asyncio
        await asyncio.sleep(0.5)
        
        # Simulate success/failure
        import random
        success = random.random() > 0.1  # 90% success rate
        
        return {
            "node_id": node["id"],
            "action": node["action"],
            "status": "success" if success else "failure",
            "result": f"Simulated execution of {node['action']}",
            "timestamp": __import__('datetime').datetime.now().isoformat()
        }


# Example usage
async def main():
    """
    Example of how to use the task planner
    """
    # Create a mock RAG service (in reality this would be a real service)
    from ..services.rag_service import RAGService
    rag_service = RAGService()
    
    # Create the task planner
    planner = TaskPlanner(rag_service)
    
    # Create the action executor
    executor = ActionExecutor(planner)
    
    # Test tasks
    test_tasks = [
        "Pick up the red ball and place it on the table",
        "Walk to the kitchen",
        "Turn left 90 degrees",
        "Say 'Hello, how are you?'"
    ]
    
    for task in test_tasks:
        print(f"\n--- Planning and executing: {task} ---")
        result = await executor.execute_task(task)
        print(f"Task result: {result['success']}")
        print(f"Completed nodes: {len(result['completed_nodes'])}")
        print(f"Failed nodes: {len(result['failed_nodes'])}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())