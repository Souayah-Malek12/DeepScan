# tools/report_generator.py
from langchain.tools import tool
import json
import datetime

@tool
def generate_final_report(analysis_results_json: str) -> str:
    """
    Generates the final, comprehensive code analysis report (rapport)
    by synthesizing all raw JSON data collected from the various analysis tools
    (Pylint, Radon, ESLint, NPM Audit).
    
    This tool should be the LAST step in the agent's plan. The output of this tool 
    will be the final answer the user receives.
    
    Args:
        analysis_results_json (str): A single JSON string containing ALL
                                     the combined, raw output from all
                                     previous analysis tools executed.
        
    Returns:
        str: A highly structured, human-readable report in Markdown format.
    """
    try:
        data = json.loads(analysis_results_json)
    except json.JSONDecodeError:
        # If decoding fails, report the error but still pass raw data for agent review
        data = analysis_results_json 
    
    report_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # The agent will use this highly structured prompt to generate the FINAL ANSWER.
    synthesis_prompt = f"""
    Based on the following raw code analysis data collected on {report_time}, synthesize a comprehensive 
    and actionable **Code Analysis Report (Rapport)**.

    The report MUST be professional and structured using the following sections in Markdown:
    
    # Code Analysis Rapport - Project Review
    
    ## 1. Executive Summary
    - **Overall Health:** State the project's overall health (e.g., "Good, but with high complexity in core modules.").
    - **Key Findings:** 1-3 critical findings (e.g., Critical security vulnerabilities, highest complexity score).
    
    ## 2. Technology Stack Overview
    - Detected Stacks: List Python, Node.js (MERN/MEAN), Flutter, etc.
    - Total Files Scanned: Include the file count.

    ## 3. Detailed Python Analysis
    - **Code Quality (Pylint):** Summary of issues found. List the top 3 files with the most issues.
    - **Complexity (Radon):** List all functions with a Cyclomatic Complexity (CC) score greater than 15.

    ## 4. Detailed JavaScript/MERN Analysis
    - **Code Quality (ESLint):** Summary of style or bug issues found.
    - **Dependency Security (NPM Audit):** List any High or Critical vulnerabilities.

    --- RAW DATA APPENDED FOR TECHNICAL REVIEW ---
    {json.dumps(data, indent=2)}
    """
    
    # Returning this string as the final observation will instruct the LLM to generate the final answer based on it.
    return synthesis_prompt