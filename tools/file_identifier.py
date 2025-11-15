# tools/file_identifier.py
from pathlib import Path
from langchain.tools import tool
import json
import os
from typing import List

@tool
def identify_project_stack(project_path: str) -> str:
    """
    Scans the provided directory path to identify the primary programming
    languages and frameworks (e.g., MERN, Python, Flutter) used in the project.
    
    The tool returns a JSON string listing all detected stack components
    and the file paths that indicate their presence.

    Args:
        project_path (str): The root directory path of the code project.
        
    Returns:
        str: A JSON formatted string of the detected technologies and
             relevant file indicators.
    """
    
    # --- INPUT SANITIZATION FIX (CRITICAL) ---
    # This block handles the error where the Agent wraps the path string in a JSON dictionary.
    try:
        # Attempt to parse the input as JSON
        parsed_input = json.loads(project_path)
        # If it's a dictionary and contains the key, use the value as the path
        if isinstance(parsed_input, dict) and 'project_path' in parsed_input:
            project_path = parsed_input['project_path']
    except (json.JSONDecodeError, TypeError, AttributeError):
        # If parsing fails, the input is already the path string (or should be handled as such).
        pass
    # --- END FIX ---

    project_root = Path(project_path)
    if not project_root.exists() or not project_root.is_dir():
        # This will now correctly show the path that failed (e.g., "test_projects")
        return json.dumps({"error": f"Path not found or is not a directory: {project_path}"})

    # Find key indicator files (glob searches recursively)
    indicators = {
        "python": list(project_root.rglob('*.py')), # List all .py files
        "nodejs_npm": list(project_root.rglob('package.json')),
        "flutter": list(project_root.rglob('pubspec.yaml')),
    }
    
    detected_stack = {}
    
    for stack_name, file_list in indicators.items():
        if file_list:
            # Store paths relative to the project root for clean reporting
            detected_stack[stack_name] = [str(file.relative_to(project_root)) for file in file_list]
            
            # Special check for MERN/MEAN frameworks within package.json (simplified for the agent)
            if stack_name == "nodejs_npm":
                detected_stack['mern_mean_possible'] = [str(f) for f in file_list] # Mark for deeper inspection

    # Include basic project scope metrics
    file_count = sum(1 for _ in project_root.rglob('*') if _.is_file())
    
    final_output = {
        "project_root": project_path,
        "total_files_scanned": file_count,
        "detected_technologies": detected_stack
    }
    
    return json.dumps(final_output, indent=2)