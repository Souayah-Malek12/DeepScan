# main_agent.py (THE FINAL, COMPLETE, AND RUNNABLE CODE)
import os
from pathlib import Path
import subprocess
import shutil
from dotenv import load_dotenv
from typing import List
import datetime 

# --- Core LangChain Imports (CORRECTED for modern LangChain v1.0+/v2.0+) ---
# --- Core LangChain Imports (Valid for Pinned LangChain v0.1.20) ---
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import initialize_agent, Tool, AgentType # THIS LINE WORKS for v0.1.20

# --- Import ALL Tools from the /tools directory ---
from tools.file_identifier import identify_project_stack
from tools.python_analyzer import run_pylint_analysis, run_radon_complexity_analysis
from tools.js_analyzer import run_js_analysis
from tools.report_generator import generate_final_report
from tools.flutter_analyzer import run_flutter_analysis

# 1. Load the API Key
load_dotenv()

# 2. Define the full list of tools available to the Agent
ALL_TOOLS = [
    identify_project_stack,
    run_pylint_analysis,
    run_radon_complexity_analysis,
    run_js_analysis,
    run_flutter_analysis,
    generate_final_report 
]

def create_agent(tools: List[Tool], project_path: str) -> str:
    """Initializes the Gemini Pro powered Agent."""
    
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-pro", 
        temperature=0, # Deterministic reasoning
    )

    # Note: Using the stable initialize_agent syntax compatible with LangChain 0.1.20
    agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, 
        verbose=True,
        max_iterations=20 # Increased for multi-step analysis
    )

    # System prompt (instructions for the agent)

    system_prompt = (
        "You are an Expert Code Analysis Agent specializing in multi-stack projects. "
        "Your process MUST follow these rigid steps: "
        "1. Call `identify_project_stack` on the project path to determine technologies and files. "
        "2. **Based on the file contents (especially readmes and configuration files), generate a concise summary of what the project does and its core purpose (the functional summary).** "
        "3. Based on the observation, create a detailed plan to execute ALL necessary stack-specific tools (Python, JS, Flutter) on the identified files/directories. "
        "4. Collect all raw JSON outputs from the tool observations into a single, consolidated JSON object. "
        "5. Call `generate_final_report` with the ENTIRE consolidated JSON object and the functional summary generated in step 2." 
        "6. The final answer MUST be the structured report generated from the final observation."
    )

    task = (
    f"{system_prompt}\n\n"
    f"Analyze the project located at the root directory: '{project_path}'. "
    "**First, generate a functional summary of what this code project does.** Then, provide a report detailing technology stack, code quality, and complexity."
    )

    print(f"\n--- Agent Starting: Analyzing Project at {project_path} ---")
    
    # Run the agent
    result = agent.run(task)
    
    print("\n--- Agent Final Answer ---")
    print(result)
    
    return result


if __name__ == "__main__":
    
    PROJECT_ROOT = "test_projects"
    REPORTS_DIR = "reports" 
    
    
    # Ensure reports directory exists
    Path(REPORTS_DIR).mkdir(exist_ok=True) 

    Path(PROJECT_ROOT).mkdir(exist_ok=True)
    
    print("--- Setting up Multi-Stack Test Project in /test_projects ---")
    
  
    # --- Check External Tools and Execute Agent ---
    try:
        subprocess.run(['npm', '--version'], check=True, capture_output=True)
        print("🟢 Node.js/npm detected.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("🔴 WARNING: Node.js/npm not found. JS analysis tools may fail.")
        
    try:
        subprocess.run(['dart', 'analyze'], check=True, capture_output=True)
        print("🟢 Dart/Flutter detected.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("🔴 WARNING: Dart/Flutter not found. Flutter analysis tool may fail.")
    
    # EXECUTE AGENT
    analysis_result = create_agent(ALL_TOOLS, PROJECT_ROOT)

    # -----------------------------------------------------------------
    # 🎯 FINAL STEP: Save the report to the /reports folder
    # -----------------------------------------------------------------
    REPORT_FILENAME = Path("/Users/souayahmalek/AgAi/reports/analysis_report.md") 
    
    # Ensure the parent directory for the report exists (e.g., the 'reports' folder)
    REPORT_FILENAME.parent.mkdir(parents=True, exist_ok=True)
    
    final_report_content = analysis_result
    
    try:
        # Save the generated Markdown report string directly to the file
        with open(REPORT_FILENAME, "w", encoding="utf-8") as f:
            f.write(final_report_content)
            
        print("\n--- Report result: ---")
        print(final_report_content)
        print(f"\n✅ Report successfully saved to: {REPORT_FILENAME}")
        
    except Exception as e:
        print(f"\n❌ ERROR saving report: {e}")