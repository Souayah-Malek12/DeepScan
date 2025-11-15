# tools/js_analyzer.py
import subprocess
import json
from langchain.tools import tool

@tool
def run_js_analysis(project_dir: str) -> str:
    """
    Analyzes a JavaScript/Node.js project directory by running ESLint for code quality
    and NPM Audit for dependency security issues. This tool must be called on a 
    directory containing a package.json file.
    
    Args:
        project_dir (str): The path to the root directory of the Node.js project.
        
    Returns:
        str: A JSON formatted string containing both ESLint and NPM Audit findings.
    """
    results = {}
    
    # --- 1. Run ESLint for Code Quality ---
    # We assume 'npx eslint' is available
    try:
        eslint_command = ['npx', 'eslint', project_dir, '--format', 'json']
        
        eslint_result = subprocess.run(
            eslint_command,
            capture_output=True,
            text=True,
            check=False 
        )
        
        results['eslint_issues'] = json.loads(eslint_result.stdout) if eslint_result.stdout else "No ESLint issues found."

    except FileNotFoundError:
        results['eslint_error'] = "ESLint (via npx) not found. Is Node.js/npm installed?"
    except Exception as e:
        results['eslint_error'] = f"Error during ESLint: {str(e)}"

    
    # --- 2. Run NPM Audit for Dependency Security ---
    try:
        npm_audit_command = ['npm', 'audit', '--json']
        
        npm_audit_result = subprocess.run(
            npm_audit_command,
            cwd=project_dir, # Run in the project directory
            capture_output=True,
            text=True,
            check=False
        )
        
        audit_output = npm_audit_result.stdout or npm_audit_result.stderr
        if audit_output:
             results['npm_audit_findings'] = json.loads(audit_output)
        else:
             results['npm_audit_findings'] = "NPM Audit ran successfully, no vulnerabilities reported."

    except FileNotFoundError:
        results['npm_audit_error'] = "npm not found. Is Node.js/npm installed?"
    except Exception as e:
        results['npm_audit_error'] = f"Error during NPM Audit: {str(e)}"
        
    return json.dumps(results, indent=2)