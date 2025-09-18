import asyncio
import re
import subprocess
import os
import time
import fire
import pandas as pd
from metagpt.actions import Action
from metagpt.logs import logger
from metagpt.roles.role import Role, RoleReactMode
from metagpt.schema import Message
import tiktoken
import json

# # Phoenix OpenTelemetry instrumentation
# from phoenix.otel import register
# from openinference.instrumentation.openai import OpenAIInstrumentor
# from openai import OpenAI

model_name = "gpt-4.1"
SCRIPT_NAME = os.path.splitext(os.path.basename(__file__))[0]
RESULTS_DIR = f"my_workspace/1.agile/result/{model_name}"
BASE_AGILE_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_agile")
os.makedirs(BASE_AGILE_FOLDER, exist_ok=True)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
os.environ['PYGAME_IGNORE_IMPORT_ERRORS'] = '1'

# tracer_provider = register(
#     project_name=f"flappy_bird_js_agile_{model_name}",
#     endpoint="http://localhost:6006/v1/traces"
# )
# OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 and GPT-3.5 use this tokenizer

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class SprintManager:
    """Manages code between sprints to avoid sending full content each time"""
    
    def __init__(self, experiment_folder):
        self.experiment_folder = experiment_folder
        self.files = {
            'excel_processor.py': '',
            'requirements.txt': 'pandas==2.0.3\nPySimpleGUI==4.60.4\nopenpyxl==3.1.2\nxlrd==2.0.1\n'
        }
        self.latest_sprint_folder = None
        
    def update_files(self, sprint_folder):
        """Update file contents from the latest sprint"""
        self.latest_sprint_folder = sprint_folder
        for filename in self.files.keys():
            file_path = os.path.join(sprint_folder, filename)
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    self.files[filename] = f.read()
    
    def get_file_content(self, filename, max_chars=2000):
        """Get the content of a file with length limitation for context"""
        content = self.files.get(filename, '')
        if len(content) > max_chars:
            return content[:max_chars] + f"\n... (truncated, {len(content) - max_chars} more characters)"
        return content
    
    def save_files(self, sprint_folder, updated_files=None):
        """Save all current files to the sprint folder"""
        for filename, content in self.files.items():
            # Only write non-empty files
            if content:
                file_path = os.path.join(sprint_folder, filename)
                with open(file_path, 'w') as f:
                    f.write(content)
                logger.info(f"Saved {filename} to {file_path}")
        
        # If we have specific updated files, update our master copies
        if updated_files:
            for filename, content in updated_files.items():
                if filename in self.files:
                    self.files[filename] = content
    
    def get_relevant_context(self, target_files):
        """Get content of specified files for context"""
        context = {}
        for filename in target_files:
            if filename in self.files:
                context[filename] = self.get_file_content(filename)
        return context


class Project_manager(Action):
    PROMPT_TEMPLATE: str = """
    Create a comprehensive Product Requirements Document (PRD) for an Excel Processor Application in JSON format.
    The document should include all the following sections:
    
    1. Language: English
    2. Programming Language: Python (using PySimpleGUI and pandas)
    3. Original Requirements: Detailed description of the application requirements including:
       - Read and display Excel files (.xlsx and .xls)
       - Merge multiple Excel files into a single file
       - Support both .xlsx and .xls file formats
       - User-friendly UI for file selection, merging, and previewing data
       - Display full content of Excel files with scrollable view
       - Handle null values (replace with 'N/A' or skip them)
       - Include "Preview" button to show content of selected files
       - Include "Handle Null Values" button to process null values
    4. Project Name: "Excel Processor"
    5. Product Goals: 
       - Create a simple but powerful Excel file processor
       - Provide intuitive UI for common Excel operations
       - Handle different Excel formats seamlessly
    6. User Stories: List of user stories in "As a [role], I want [feature] so that [benefit]" format including:
       - As a user, I want to view Excel files so I can inspect their contents
       - As a user, I want to merge multiple files so I can consolidate data
       - As a user, I want to handle null values so I can clean my data
    7. Competitive Quadrant Chart: Description of where this product fits in the competitive landscape
    8. Requirement Analysis: Analysis of the requirements including technical feasibility
    9. Requirement Pool: Prioritized list of requirements with ['P0', 'P1', 'P2'] priorities:
       - P0: Read and display Excel files
       - P0: Basic UI with file selection
       - P0: Preview functionality
       - P1: Merge functionality
       - P1: Scrollable data display
       - P2: Null value handling options
       - P2: Support for both .xlsx and .xls
    10. UI Design draft: High-level description of the UI design including:
        - Main window with:
          - File selection buttons
          - Preview button
          - Merge button
          - Null handling options
        - Data display area with scrollable table
        - Status bar showing current file info
        - Color scheme: Professional blues and grays
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "WriteRequirements"

    async def run(self, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE
        logger.info(f"Agent {self.name} is defining requirements.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            prd = json.loads(cleaned_rsp)
            
            # Save the PRD as JSON
            requirements_filename = os.path.join(experiment_folder, "prd.json")
            with open(requirements_filename, 'w') as f:
                json.dump(prd, f, indent=2)
            logger.info(f"Agent {self.name} saved requirements to {requirements_filename}")
            
            # Also save a text version for readability
            requirements_txt_filename = os.path.join(experiment_folder, "requirements.txt")
            with open(requirements_txt_filename, 'w') as f:
                f.write(json.dumps(prd, indent=2))
            
            return prd, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse PRD JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            requirements_filename = os.path.join(experiment_folder, "requirements.txt")
            with open(requirements_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Designer(Action):
    PROMPT_TEMPLATE: str = """
    Design system architecture for {project_name} focusing on: {sprint_focus}
    
    Based on the Product Requirements Document:
    {prd}
    
    Create a comprehensive design document in JSON format with these sections:
    1. architecture_description: Text description of the architecture
    2. class_diagram: Class structure for the Python implementation including:
       - ExcelReader class with methods: read_file, get_sheet_names, get_data
       - ExcelMerger class with methods: merge_files, save_merged_file
       - NullHandler class with methods: replace_nulls, skip_nulls
       - MainApp class handling: UI setup, event handling, display management
    3. data_flow: Description of data flow between components
    4. library_dependencies: Required libraries including:
       - PySimpleGUI for UI
       - pandas for Excel operations
       - openpyxl for .xlsx support
       - xlrd for .xls support
    5. main_loop: Structure of the main application loop with:
       - Event handling (button clicks)
       - File operations
       - Data display updates
    6. state_management: How application state is handled
    7. requirements_mapping: How PRD requirements map to this implementation
    
    Focus specifically on aspects related to: {sprint_focus}
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, sprint_focus: str, experiment_folder: str):
        # Convert PRD to string if it's a dict
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            sprint_focus=sprint_focus,
            project_name=prd.get('Project Name', 'Excel Processor') if isinstance(prd, dict) else 'Excel Processor'
        )
        logger.info(f"Agent {self.name} is designing the system for sprint focus: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            design = json.loads(cleaned_rsp)
            
            # Save the design as JSON
            design_filename = os.path.join(experiment_folder, "design.json")
            with open(design_filename, 'w') as f:
                json.dump(design, f, indent=2)
            logger.info(f"Agent {self.name} saved design to {design_filename}")
            
            # Also save a text version of the architecture description
            if 'architecture_description' in design:
                arch_filename = os.path.join(experiment_folder, "architecture.txt")
                with open(arch_filename, 'w') as f:
                    f.write(design['architecture_description'])
            
            return design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse design JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            design_filename = os.path.join(experiment_folder, "design.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Developer(Action):
    PROMPT_TEMPLATE: str = """
    Implement or modify {project_name} focused on: {sprint_focus}
    
    Sprint design details:
    {design}
    
    Current code state:
    {code_context}
    
    IMPORTANT: 
    - ONLY modify what's needed for this sprint's focus ({sprint_focus}).
    - Use PySimpleGUI for the UI and pandas for Excel operations
    - Follow Python best practices
    - Include comments for important sections
    - Implement the core Excel processing functionality:
      * File reading with pandas
      * Data display in PySimpleGUI table
      * Basic merge functionality
    
    Return ONLY the complete content of excel_processor.py in the following format:
    ```python
    # excel_processor.py
    <your_modified_python_code_here>
    ```
    
    If you need to update requirements.txt, include it like this:
    ```text
    # requirements.txt
    <updated_requirements>
    ```
    """

    name: str = "ImplementSystem"

    async def run(self, design: dict, sprint_focus: str, target_files: list, 
                 sprint_manager: SprintManager, experiment_folder: str):
        # Get relevant context for this sprint
        code_context = sprint_manager.get_relevant_context(target_files)
        code_context_str = "\n\n".join([
            f"--- {filename} ---\n{content}" 
            for filename, content in code_context.items()
        ])
        
        # Convert design to string if it's a dict
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            design=design_str,
            sprint_focus=sprint_focus,
            code_context=code_context_str,
            project_name=design.get('Project Name', 'Excel Processor') if isinstance(design, dict) else 'Excel Processor'
        )
        logger.info(f"Agent {self.name} is implementing system for sprint focus: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Parse the modified files
        updated_files = self.parse_code(rsp)
        
        # Update the sprint manager with new files and save them
        sprint_manager.save_files(experiment_folder, updated_files)
            
        return rsp, input_tokens, output_tokens, updated_files

    @staticmethod
    def parse_code(rsp):
        # Extract Python code and requirements from the response
        python_pattern = r"```python(.*?)```"
        requirements_pattern = r"```text(.*?)```"

        python_match = re.search(python_pattern, rsp, re.DOTALL)
        requirements_match = re.search(requirements_pattern, rsp, re.DOTALL)

        updated_files = {}
        
        if python_match:
            python_code = python_match.group(1).strip()
            updated_files["excel_processor.py"] = python_code
            
        if requirements_match:
            requirements = requirements_match.group(1).strip()
            updated_files["requirements.txt"] = requirements
            
        return updated_files


class Tester(Action):
    PROMPT_TEMPLATE: str = """
    Test {project_name} focusing on: {sprint_focus}
    
    Based on the Product Requirements Document:
    {prd}
    
    And the current design:
    {design}
    
    Specifically test these features:
    {sprint_features}
    
    Current code summary:
    {file_summary}
    
    Return a comprehensive test report in JSON format with these sections:
    1. tests_performed: List of tests performed with descriptions including:
       - File reading (.xlsx and .xls)
       - Data display in UI
       - File merging functionality
       - Null value handling
    2. results: Pass/fail status for each test
    3. issues_found: Any bugs or issues discovered with severity levels
    4. recommendations: Suggestions for improvement
    5. prd_compliance: Assessment of how well the implementation matches the PRD
    6. manual_test_instructions: Steps to manually test the application including:
       - Launch the application and verify UI appears
       - Test file selection with different Excel formats
       - Verify data display in table
       - Test merge functionality
       - Test null value handling options
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "TestSystem"

    async def run(self, prd: dict, design: dict, sprint_focus: str, sprint_features: str, 
                 sprint_manager: SprintManager, experiment_folder: str):
        # Create a summary of files instead of sending full content
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in sprint_manager.files.items() 
            if content
        ])
        
        # Convert PRD and design to strings if they're dicts
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            design=design_str,
            sprint_focus=sprint_focus,
            sprint_features=sprint_features,
            file_summary=file_summary,
            project_name=prd.get('Project Name', 'Flappy Bird Clone') if isinstance(prd, dict) else 'Flappy Bird Clone'
        )
        logger.info(f"Agent {self.name} is testing the system for: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            test_results = json.loads(cleaned_rsp)
            
            # Save the test results as JSON
            test_results_filename = os.path.join(experiment_folder, "test_results.json")
            with open(test_results_filename, 'w') as f:
                json.dump(test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved test results to {test_results_filename}")
            
            # Also save a text version of the summary
            if 'prd_compliance' in test_results:
                summary_filename = os.path.join(experiment_folder, "test_summary.txt")
                with open(summary_filename, 'w') as f:
                    f.write(f"PRD Compliance: {test_results['prd_compliance']}\n\n")
                    f.write(f"Issues Found: {len(test_results.get('issues_found', []))}\n")
                    f.write(f"Tests Performed: {len(test_results.get('tests_performed', []))}\n")
            
            # Instructions for manual testing
            if 'manual_test_instructions' in test_results:
                test_instructions = os.path.join(experiment_folder, "manual_test_instructions.txt")
                with open(test_instructions, 'w') as f:
                    if isinstance(test_results['manual_test_instructions'], list):
                        # Handle both list of strings and list of dictionaries
                        instructions = []
                        for item in test_results['manual_test_instructions']:
                            if isinstance(item, dict):
                                # Extract the instruction text if it's a dictionary
                                instructions.append(item.get('step', str(item)))
                            else:
                                instructions.append(str(item))
                        f.write("\n".join(instructions))
                    else:
                        f.write(str(test_results['manual_test_instructions']))

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            test_results_filename = os.path.join(experiment_folder, "test_results_raw.txt")
            with open(test_results_filename, 'w') as f:
                f.write(cleaned_rsp)
            test_results = {"error": "Failed to parse JSON", "raw_response": cleaned_rsp}

        return test_results, input_tokens, output_tokens

class Deployer(Action):
    name: str = "DeploySystem"

    async def run(self, test_results: dict, experiment_folder: str):
        logger.info(f"Agent {self.name} is deploying the system.")

        # Convert test_results to string if it's a dict
        test_results_str = json.dumps(test_results, indent=2) if isinstance(test_results, dict) else test_results
        
        deployment_filename = os.path.join(experiment_folder, "deployment_results.txt")
        with open(deployment_filename, "w") as f:
            f.write(test_results_str)
        logger.info(f"Agent {self.name} deployed the system. Results saved to {deployment_filename}")

        # Create a run script
        run_script = os.path.join(experiment_folder, "run_app.bat")
        with open(run_script, "w") as f:
            f.write("@echo off\n")
            f.write("pip install -r requirements.txt\n")
            f.write("python excel_processor.py\n")
        
        # Make the script executable on Unix systems
        if os.name != 'nt':
            run_script_sh = os.path.join(experiment_folder, "run_app.sh")
            with open(run_script_sh, "w") as f:
                f.write("#!/bin/bash\n")
                f.write("pip install -r requirements.txt\n")
                f.write("python excel_processor.py\n")
            os.chmod(run_script_sh, 0o755)

        return "Deployment completed successfully!", 0, 0  # No tokens used in deployment


class AgileExcelProcessorDeveloper(Role):
    name: str = "ExcelDev"
    profile: str = "AgileExcelProcessorDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([Project_manager, Designer, Developer, Tester, Deployer])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        experiment_folder = os.path.join(BASE_AGILE_FOLDER, f"experiment_{int(time.time())}")
        os.makedirs(experiment_folder, exist_ok=True)
        
        # Initialize the sprint manager
        sprint_manager = SprintManager(experiment_folder)

        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0

        # Define sprints with focused tasks for Excel Processor development
        sprints = [
            {
                "name": "Sprint 1", 
                "focus": "basic application setup and file reading",
                "features": "- PySimpleGUI window setup\n- File selection dialog\n- Excel file reading with pandas\n- Basic data display",
                "target_files": ["excel_processor.py"]
            },
            {
                "name": "Sprint 2", 
                "focus": "data display and UI improvements",
                "features": "- Scrollable table display\n- Multiple sheet support\n- Status bar information\n- UI layout improvements",
                "target_files": ["excel_processor.py"]
            },
            {
                "name": "Sprint 3", 
                "focus": "file merging functionality",
                "features": "- Multiple file selection\n- Merge functionality\n- Save merged file option\n- Progress indicators",
                "target_files": ["excel_processor.py"]
            },
            {
                "name": "Sprint 4", 
                "focus": "null value handling and polish",
                "features": "- Null value detection\n- Options for handling nulls\n- Error handling\n- Final testing and bug fixes",
                "target_files": ["excel_processor.py", "requirements.txt"]
            }
        ]

        # Initialize data for CSV
        data = {
            "Sprint": [],
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        # First get full requirements
        start_time = time.time()
        write_req_action = Project_manager()
        requirements, input_tokens, output_tokens = await write_req_action.run(experiment_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Initial requirements defined")

        # Record data for CSV
        data["Sprint"].append("Initial")
        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Iterate through each sprint with focused tasks
        for sprint in sprints:
            # Create a subfolder for each sprint
            sprint_folder = os.path.join(experiment_folder, sprint["name"].replace(" ", "_"))
            os.makedirs(sprint_folder, exist_ok=True)
            
            logger.info(f"Starting {sprint['name']}: {sprint['focus']}")

            # Phase 1: Focused Design
            start_time = time.time()
            design_action = Designer()
            design, input_tokens, output_tokens = await design_action.run(
                requirements, 
                sprint["focus"], 
                sprint_folder
            )
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Design phase completed for {sprint['focus']}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Design")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 2: Focused Implementation
            start_time = time.time()
            implement_action = Developer()
            code_text, input_tokens, output_tokens, updated_files = await implement_action.run(
                design, 
                sprint["focus"],
                sprint["target_files"], 
                sprint_manager,
                sprint_folder
            )
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            
            # Update sprint manager with latest code
            sprint_manager.update_files(sprint_folder)
            
            logger.info(f"Implementation phase completed. Files modified: {list(updated_files.keys())}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Implementation")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 3: Focused Testing
            start_time = time.time()
            test_action = Tester()
            test_results, input_tokens, output_tokens = await test_action.run(
                requirements,
                design,
                sprint["focus"],
                sprint["features"],
                sprint_manager,
                sprint_folder
            )
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Testing phase completed for {sprint['focus']}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Testing")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 4: Deployment
            start_time = time.time()
            deploy_action = Deployer()
            deployment_result, input_tokens, output_tokens = await deploy_action.run(test_results, sprint_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Deployment phase completed for {sprint['name']}.")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Deployment")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            logger.info(f"{sprint['name']} completed.")
            
            # Save the final version of all files to the experiment folder
            if sprint["name"] == sprints[-1]["name"]:  # If it's the last sprint
                sprint_manager.save_files(experiment_folder)

        # Create summary of token usage
        logger.info(f"Total input tokens used: {total_input_tokens}")
        logger.info(f"Total output tokens generated: {total_output_tokens}")
        logger.info(f"Total execution time: {total_execution_time:.2f} seconds")

        # Save token usage and execution time to CSV
        df = pd.DataFrame(data)

        # Add total row
        total_row = {
            "Sprint": "Total",
            "Phase": "All Phases",
            "Input Tokens": total_input_tokens,
            "Output Tokens": total_output_tokens,
            "Execution Time (s)": total_execution_time
        }

        # Append total row to the DataFrame
        df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)

        # Save to CSV
        csv_filename = os.path.join(experiment_folder, "cost.csv")
        df.to_csv(csv_filename, index=False)
        logger.info(f"Token usage and execution time saved to {csv_filename}")
        
        # Create summary file with token savings
        token_summary = {
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_execution_time": total_execution_time,
        }
        
        with open(os.path.join(experiment_folder, "token_summary.json"), "w") as f:
            json.dump(token_summary, f, indent=2)

        msg = Message(content="All sprints completed successfully! Excel Processor application is ready.", role=self.profile, cause_by=type(deploy_action))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop an Excel Processor application using Python with Agile process"):
    start_time = time.time()
    role = AgileExcelProcessorDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time:.2f} seconds")
    
    # Create or update product_cost.csv with the totals from this run
    update_product_cost_csv()


def update_product_cost_csv():
    """Update the product_cost.csv file with totals from all experiments"""
    product_cost_file = os.path.join(BASE_AGILE_FOLDER, "product_cost.csv")
    
    # Find all cost.csv files in experiment folders
    cost_files = []
    for root, dirs, files in os.walk(BASE_AGILE_FOLDER):
        if "cost.csv" in files:
            cost_files.append(os.path.join(root, "cost.csv"))
    
    # Extract the total rows from each cost.csv
    total_rows = []
    for cost_file in cost_files:
        try:
            df = pd.read_csv(cost_file)
            total_row = df[df['Sprint'] == 'Total'].iloc[-1]  # Get the last total row
            total_rows.append(total_row)
        except Exception as e:
            logger.error(f"Error processing {cost_file}: {e}")
    
    if total_rows:
        # Combine all total rows into a single DataFrame
        product_cost_df = pd.DataFrame(total_rows)
        
        # Add a timestamp column
        product_cost_df['Timestamp'] = pd.to_datetime('now').strftime('%Y-%m-%d %H:%M:%S')
        
        # Reorder columns
        product_cost_df = product_cost_df[['Timestamp', 'Sprint', 'Phase', 'Input Tokens', 
                                         'Output Tokens', 'Execution Time (s)']]
        
        # Save to product_cost.csv
        product_cost_df.to_csv(product_cost_file, index=False)
        logger.info(f"Updated product cost summary at {product_cost_file}")
    else:
        logger.warning("No cost data found to aggregate")


if __name__ == "__main__":
    fire.Fire(main)