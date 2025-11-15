# tools/flutter_analyzer.py
import subprocess
import json
from langchain.tools import tool

@tool
def run_flutter_analysis(project_dir: str) -> str:
    """
    Analyzes a Flutter/Dart project directory by executing 'dart analyze'. 
    This command performs static analysis to check for common Dart language
    style guide violations, errors, and warnings.
    
    The tool must be called on the root directory of the Flutter project 
    (where the pubspec.yaml file is located).
    
    Args:
        project_dir (str): The path to the root directory of the Flutter project.
        
    Returns:
        str: A JSON formatted string containing the raw output of the analysis 
             or an error message if the command fails.
    """
    
    try:
        # dart analyze is the standard static analysis tool for Flutter/Dart
        dart_analyze_command = ['dart', 'analyze']
        
        # Execute the command in the project directory
        result = subprocess.run(
            dart_analyze_command,
            cwd=project_dir, 
            capture_output=True,
            text=True,
            check=False # Do not raise error, as non-zero exit code means issues were found
        )
        
        # The output of 'dart analyze' is usually clean text. 
        # For the Agent, we wrap this text output in a JSON structure for better processing.
        analysis_output = {
            "tool": "dart_analyze",
            "project_path": project_dir,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
            "summary": "Dart analysis complete. Review stdout for errors/warnings."
        }
        
        return json.dumps(analysis_output, indent=2)

    except FileNotFoundError:
        return json.dumps({
            "error": "Dart/Flutter command not found.", 
            "message": "Ensure the Flutter SDK is installed and configured in the system PATH."
        })
    except Exception as e:
        return json.dumps({
            "error": "An unexpected error occurred during Flutter analysis.", 
            "details": str(e)
        })

# Export the tool
FLUTTER_TOOL = run_flutter_analysis