# tools/python_analyzer.py (FINAL, CORRECTED VERSION)
import subprocess
import json
from langchain.tools import tool
from typing import List
from pathlib import Path

# Define the root name used in main_agent.py
PROJECT_ROOT_DIR_NAME = "test_projects" 

def _sanitize_and_fix_path(input_path: str) -> str:
    """
    1. Extracts the actual path string from JSON wrapping.
    2. Prepends the project root if the path is relative.
    """
    # 1. Sanitize JSON Input
    try:
        parsed_input = json.loads(input_path)
        if isinstance(parsed_input, dict) and 'file_path' in parsed_input:
            input_path = parsed_input['file_path']
        elif isinstance(parsed_input, dict) and 'project_dir' in parsed_input:
            input_path = parsed_input['project_dir']
    except (json.JSONDecodeError, TypeError, AttributeError):
        pass
    
    # 2. Fix Relative Pathing
    # If the path is relative (doesn't start with / or the project root), prepend the project root.
    if not Path(input_path).is_absolute() and not input_path.startswith(PROJECT_ROOT_DIR_NAME):
        return str(Path(PROJECT_ROOT_DIR_NAME) / input_path)
        
    return input_path

@tool
def run_pylint_analysis(file_path: str) -> str:
    """
    Analyzes a specific Python file using Pylint to check for code quality issues.
    """
    file_path = _sanitize_and_fix_path(file_path) # <<< APPLIED FIX
    pylint_command = ['pylint', file_path, '--output-format=json']
    
    try:
        result = subprocess.run(pylint_command, capture_output=True, text=True, check=False)
        if result.stdout:
            return result.stdout
        else:
            return json.dumps({"file": file_path, "status": "No Pylint issues found"})
    except Exception as e:
        return json.dumps({"error": f"Pylint analysis failed for {file_path}: {str(e)}"})


@tool
def run_radon_complexity_analysis(file_path: str) -> str:
    """
    Calculates Cyclomatic Complexity (CC) metrics for a Python file using Radon. 
    """
    file_path = _sanitize_and_fix_path(file_path) # <<< APPLIED FIX
    radon_command = ['radon', 'cc', file_path, '-j']
    
    try:
        result = subprocess.run(radon_command, capture_output=True, text=True, check=False)
        if result.stdout:
            return result.stdout
        else:
            return json.dumps({"file": file_path, "status": "Radon found no analyzable functions."})
    except Exception as e:
        return json.dumps({"error": f"Radon analysis failed for {file_path}: {str(e)}"})