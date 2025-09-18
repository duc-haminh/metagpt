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

# Phoenix OpenTelemetry instrumentation
from phoenix.otel import register
from openinference.instrumentation.openai import OpenAIInstrumentor
from openai import OpenAI

model_name = "gpt-4.1"
SCRIPT_NAME = os.path.splitext(os.path.basename(__file__))[0]
RESULTS_DIR = f"my_workspace/2.waterfall/result/{model_name}"
BASE_WATERFALL_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_waterfall")
os.makedirs(BASE_WATERFALL_FOLDER, exist_ok=True)

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
os.environ['PYGAME_IGNORE_IMPORT_ERRORS'] = '1'

tracer_provider = register(
    project_name=f"flappy_bird_js_agile_{model_name}",
    endpoint="http://localhost:6006/v1/traces"
)
OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 and GPT-3.5 use this tokenizer

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class FileManager:
    """Manages code files for a Waterfall development process"""
    
    def __init__(self, project_folder):
        self.project_folder = project_folder
        self.files = {
            'excel_processor.py': '',
            'requirements.txt': 'pandas==2.0.3\nPySimpleGUI==4.60.4\nopenpyxl==3.1.2\nxlrd==2.0.1\n'
        }
        
    def update_file(self, filename, content):
        """Update a file with new content"""
        self.files[filename] = content
    
    def get_file_content(self, filename, max_chars=None):
        """Get the content of a file with optional length limitation"""
        content = self.files.get(filename, '')
        if max_chars and len(content) > max_chars:
            return content[:max_chars] + f"\n... (truncated, {len(content) - max_chars} more characters)"
        return content
    
    def save_files(self, folder=None):
        """Save all current files to the specified folder"""
        target_folder = folder if folder else self.project_folder
        for filename, content in self.files.items():
            # Only write non-empty files
            if content:
                file_path = os.path.join(target_folder, filename)
                with open(file_path, 'w') as f:
                    f.write(content)
                logger.info(f"Saved {filename} to {file_path}")
    
    def get_all_file_contents(self):
        """Get all file contents as a dictionary"""
        return self.files


class RequirementsEngineer(Action):
    PROMPT_TEMPLATE: str = """
    Create a comprehensive Product Requirements Document (PRD) for an Excel Processor Application in JSON format.
    The document should include all the following sections:
    
    1. Language: English
    2. Programming Language: Python (using pandas)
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

    async def run(self, project_folder: str):
        prompt = self.PROMPT_TEMPLATE
        logger.info(f"Agent {self.name} is defining requirements according to Waterfall methodology.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            prd = json.loads(cleaned_rsp)
            
            # Save the PRD as JSON
            requirements_filename = os.path.join(project_folder, "prd.json")
            with open(requirements_filename, 'w') as f:
                json.dump(prd, f, indent=2)
            logger.info(f"Agent {self.name} saved requirements to {requirements_filename}")
            
            # Also save a text version for readability
            requirements_txt_filename = os.path.join(project_folder, "requirements.txt")
            with open(requirements_txt_filename, 'w') as f:
                f.write(json.dumps(prd, indent=2))
            
            return prd, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse PRD JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            requirements_filename = os.path.join(project_folder, "requirements_raw.txt")
            with open(requirements_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class SystemArchitect(Action):
    PROMPT_TEMPLATE: str = """
    Design a complete system architecture for {project_name} based on the provided requirements.
    
    Product Requirements Document:
    {prd}
    
    Create a comprehensive design document in JSON format with these sections:
    1. architecture_description: Text description of the complete system architecture
    2. class_diagram: Comprehensive class structure for the Python implementation including:
       - ExcelReader class with methods: read_file, get_sheet_names, get_data
       - ExcelMerger class with methods: merge_files, save_merged_file
       - NullHandler class with methods: replace_nulls, skip_nulls
       - MainApp class handling: UI setup, event handling, display management
    3. data_flow: Detailed description of data flow between all components
    4. library_dependencies: All required libraries including:
       - PySimpleGUI for UI
       - pandas for Excel operations
       - openpyxl for .xlsx support
       - xlrd for .xls support
    5. main_loop: Structure of the complete application loop with:
       - Event handling (button clicks)
       - File operations
       - Data display updates
    6. state_management: How the application state is handled across all components
    7. requirements_mapping: How all PRD requirements map to this implementation
    8. error_handling: Complete error handling strategy
    9. deployment_strategy: How the application will be packaged and distributed
    
    This is for a Waterfall development process, so the design must be COMPLETE and COMPREHENSIVE before any coding begins.
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, project_folder: str):
        # Convert PRD to string if it's a dict
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            project_name=prd.get('Project Name', 'Excel Processor') if isinstance(prd, dict) else 'Excel Processor'
        )
        logger.info(f"Agent {self.name} is designing the complete system according to Waterfall methodology.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            design = json.loads(cleaned_rsp)
            
            # Save the design as JSON
            design_filename = os.path.join(project_folder, "design.json")
            with open(design_filename, 'w') as f:
                json.dump(design, f, indent=2)
            logger.info(f"Agent {self.name} saved design to {design_filename}")
            
            # Also save a text version of the architecture description
            if 'architecture_description' in design:
                arch_filename = os.path.join(project_folder, "architecture.txt")
                with open(arch_filename, 'w') as f:
                    f.write(design['architecture_description'])
            
            return design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse design JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            design_filename = os.path.join(project_folder, "design_raw.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Developer(Action):
    PROMPT_TEMPLATE: str = """
    Implement the COMPLETE {project_name} application based on the comprehensive design and requirements.
    
    Product Requirements Document:
    {prd_summary}
    
    System Design:
    {design_summary}
    
    IMPORTANT: 
    - This is a Waterfall development process, so implement the COMPLETE application in one go.
    - Use PySimpleGUI for the UI and pandas for Excel operations
    - Follow Python best practices with proper comments and documentation
    - Implement ALL required functionality:
      * File reading with pandas (both .xlsx and .xls)
      * Data display in PySimpleGUI table with scrolling
      * Complete merge functionality for multiple files
      * Proper null value handling options
      * Error handling throughout the application
      * Status bar with file information
    
    Return ONLY the complete content of excel_processor.py in the following format:
    ```python
    # excel_processor.py
    <your_complete_python_code_here>
    ```
    
    If you need to update requirements.txt, include it like this:
    ```text
    # requirements.txt
    <updated_requirements>
    ```
    """

    name: str = "ImplementSystem"

    async def run(self, prd: dict, design: dict, file_manager: FileManager, project_folder: str):
        # Create summaries for prompt context management
        prd_summary = self._create_summary(prd) if isinstance(prd, dict) else prd[:3000]
        design_summary = self._create_summary(design) if isinstance(design, dict) else design[:3000]
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd_summary=prd_summary,
            design_summary=design_summary,
            project_name=prd.get('Project Name', 'Excel Processor') if isinstance(prd, dict) else 'Excel Processor'
        )
        logger.info(f"Agent {self.name} is implementing the complete system according to Waterfall methodology.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Parse the files from the response
        updated_files = self.parse_code(rsp)
        
        # Update the file manager with the implementation
        for filename, content in updated_files.items():
            file_manager.update_file(filename, content)
        
        # Save the files to the project folder
        file_manager.save_files(project_folder)
            
        return rsp, input_tokens, output_tokens, updated_files

    @staticmethod
    def _create_summary(data):
        """Create a shortened summary of the data for context"""
        if isinstance(data, dict):
            summary = {}
            for key, value in data.items():
                if isinstance(value, dict):
                    summary[key] = "Dict with keys: " + ", ".join(value.keys())
                elif isinstance(value, list):
                    summary[key] = f"List with {len(value)} items"
                else:
                    summary[key] = value
            return json.dumps(summary, indent=2)
        return str(data)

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


class QualityAssurance(Action):
    PROMPT_TEMPLATE: str = """
    Perform comprehensive testing on the complete {project_name} application.
    
    Product Requirements Document:
    {prd_summary}
    
    System Design:
    {design_summary}
    
    Implementation Summary:
    {implementation_summary}
    
    Perform a thorough testing of ALL requirements and features:
    - File reading (.xlsx and .xls)
    - Data display in UI with scrolling
    - File merging functionality
    - Null value handling options
    - UI layout and responsiveness
    - Error handling and edge cases
    
    Return a comprehensive test report in JSON format with these sections:
    1. tests_performed: Detailed list of ALL tests performed with descriptions
    2. results: Pass/fail status for each test with detailed notes
    3. issues_found: Any bugs or issues discovered with severity levels
    4. recommendations: Suggestions for bug fixes or improvements
    5. requirements_verification: Complete verification that ALL requirements are met
    6. manual_test_instructions: Detailed steps to manually test the application
    7. test_coverage_analysis: Analysis of code coverage by the tests
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "TestSystem"

    async def run(self, prd: dict, design: dict, file_manager: FileManager, project_folder: str):
        # Create summaries for prompt context management
        prd_summary = self._create_summary(prd) if isinstance(prd, dict) else prd[:3000]
        design_summary = self._create_summary(design) if isinstance(design, dict) else design[:3000]
        
        # Create an implementation summary
        implementation_files = file_manager.get_all_file_contents()
        implementation_summary = "\n".join([
            f"- {filename}: {len(content)} characters" 
            for filename, content in implementation_files.items() 
            if content
        ])
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd_summary=prd_summary,
            design_summary=design_summary,
            implementation_summary=implementation_summary,
            project_name=prd.get('Project Name', 'Excel Processor') if isinstance(prd, dict) else 'Excel Processor'
        )
        logger.info(f"Agent {self.name} is performing comprehensive testing according to Waterfall methodology.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            test_results = json.loads(cleaned_rsp)
            
            # Save the test results as JSON
            test_results_filename = os.path.join(project_folder, "test_results.json")
            with open(test_results_filename, 'w') as f:
                json.dump(test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved test results to {test_results_filename}")
            
            # Save a summary of the test results
            test_summary_filename = os.path.join(project_folder, "test_summary.txt")
            with open(test_summary_filename, 'w') as f:
                f.write(f"Tests Performed: {len(test_results.get('tests_performed', []))}\n")
                f.write(f"Issues Found: {len(test_results.get('issues_found', []))}\n")
                if 'requirements_verification' in test_results:
                    f.write(f"\nRequirements Verification: {test_results['requirements_verification']}\n")
            
            # Save the manual test instructions
            if 'manual_test_instructions' in test_results:
                test_instructions_filename = os.path.join(project_folder, "manual_test_instructions.txt")
                with open(test_instructions_filename, 'w') as f:
                    f.write("\n".join(test_results['manual_test_instructions']))

            return test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            test_results_filename = os.path.join(project_folder, "test_results_raw.txt")
            with open(test_results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens

    @staticmethod
    def _create_summary(data):
        """Create a shortened summary of the data for context"""
        if isinstance(data, dict):
            summary = {}
            for key, value in data.items():
                if isinstance(value, dict):
                    summary[key] = "Dict with keys: " + ", ".join(value.keys())
                elif isinstance(value, list):
                    summary[key] = f"List with {len(value)} items"
                else:
                    summary[key] = value
            return json.dumps(summary, indent=2)
        return str(data)


class Deployer(Action):
    PROMPT_TEMPLATE: str = """
    Create a deployment package for {project_name} based on all previous phases.
    
    Test Results Summary:
    {test_summary}
    
    Prepare a complete deployment strategy with:
    1. Installation instructions
    2. User guide
    3. Any updates needed to fix issues found in testing
    4. Deployment package structure
    
    In Waterfall methodology, this is the final phase before release.
    
    Return the deployment plan in JSON format with these sections:
    1. deployment_instructions: How to deploy the application
    2. installation_steps: Step-by-step installation guide
    3. user_guide: Complete user guide for the application
    4. known_issues: List of known issues and their workarounds
    5. system_requirements: Minimum system requirements
    6. future_enhancements: Potential future improvements
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DeploySystem"

    async def run(self, test_results: dict, file_manager: FileManager, project_folder: str):
        # Create a summary of the test results for context
        test_summary = self._create_test_summary(test_results)
        
        prompt = self.PROMPT_TEMPLATE.format(
            test_summary=test_summary,
            project_name="Excel Processor"
        )
        logger.info(f"Agent {self.name} is creating the deployment package according to Waterfall methodology.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            deployment_plan = json.loads(cleaned_rsp)
            
            # Save the deployment plan as JSON
            deployment_filename = os.path.join(project_folder, "deployment_plan.json")
            with open(deployment_filename, 'w') as f:
                json.dump(deployment_plan, f, indent=2)
            logger.info(f"Agent {self.name} saved deployment plan to {deployment_filename}")
            
            # Save the user guide separately
            if 'user_guide' in deployment_plan:
                user_guide_filename = os.path.join(project_folder, "user_guide.txt")
                with open(user_guide_filename, 'w') as f:
                    f.write(deployment_plan['user_guide'])
            
            # Create installation scripts
            self._create_installation_scripts(project_folder, deployment_plan)
            
            # Copy final files to the deployment folder
            deployment_folder = os.path.join(project_folder, "deployment")
            os.makedirs(deployment_folder, exist_ok=True)
            file_manager.save_files(deployment_folder)
            
            return deployment_plan, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse deployment plan JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            deployment_filename = os.path.join(project_folder, "deployment_plan_raw.txt")
            with open(deployment_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens

    @staticmethod
    def _create_test_summary(test_results):
        """Create a summary of test results for context"""
        if isinstance(test_results, dict):
            summary = {
                "tests_performed_count": len(test_results.get("tests_performed", [])),
                "issues_found_count": len(test_results.get("issues_found", [])),
                "critical_issues": [issue for issue in test_results.get("issues_found", []) 
                                    if isinstance(issue, dict) and issue.get("severity") == "critical"],
                "recommendations_summary": test_results.get("recommendations", "No recommendations provided"),
            }
            return json.dumps(summary, indent=2)
        return "Test results unavailable"

    @staticmethod
    def _create_installation_scripts(project_folder, deployment_plan):
        """Create installation scripts for the application"""
        # Create Windows batch file
        batch_file = os.path.join(project_folder, "install_and_run.bat")
        with open(batch_file, "w") as f:
            f.write("@echo off\n")
            f.write("echo Installing Excel Processor...\n")
            f.write("pip install -r requirements.txt\n")
            f.write("echo Installation complete. Running application...\n")
            f.write("python excel_processor.py\n")
        
        # Create shell script for Unix/Linux/Mac
        shell_file = os.path.join(project_folder, "install_and_run.sh")
        with open(shell_file, "w") as f:
            f.write("#!/bin/bash\n")
            f.write("echo Installing Excel Processor...\n")
            f.write("pip install -r requirements.txt\n")
            f.write("echo Installation complete. Running application...\n")
            f.write("python excel_processor.py\n")
        
        # Make the shell script executable
        os.chmod(shell_file, 0o755)


class WaterfallExcelProcessorDeveloper(Role):
    name: str = "ExcelDev"
    profile: str = "WaterfallExcelProcessorDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([RequirementsEngineer, SystemArchitect, Developer, QualityAssurance, Deployer])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        # Create a main project folder
        project_folder = os.path.join(BASE_WATERFALL_FOLDER, f"project_{int(time.time())}")
        os.makedirs(project_folder, exist_ok=True)
        
        # Initialize file manager
        file_manager = FileManager(project_folder)

        # Track tokens and execution time
        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0
        
        # Initialize data for CSV tracking
        data = {
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        # Phase 1: Requirements Engineering
        phase_folder = os.path.join(project_folder, "1_requirements")
        os.makedirs(phase_folder, exist_ok=True)
        start_time = time.time()
        
        requirements_action = RequirementsEngineer()
        requirements, input_tokens, output_tokens = await requirements_action.run(phase_folder)
        
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Requirements phase completed in {phase_duration:.2f} seconds")
        
        # Record data
        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 2: System Architecture
        phase_folder = os.path.join(project_folder, "2_architecture")
        os.makedirs(phase_folder, exist_ok=True)
        start_time = time.time()
        
        design_action = SystemArchitect()
        design, input_tokens, output_tokens = await design_action.run(requirements, phase_folder)
        
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Architecture phase completed in {phase_duration:.2f} seconds")
        
        # Record data
        data["Phase"].append("Architecture")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 3: Implementation
        phase_folder = os.path.join(project_folder, "3_implementation")
        os.makedirs(phase_folder, exist_ok=True)
        start_time = time.time()
        
        develop_action = Developer()
        implementation, input_tokens, output_tokens, updated_files = await develop_action.run(
            requirements, design, file_manager, phase_folder
        )
        
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Implementation phase completed in {phase_duration:.2f} seconds")
        
        # Record data
        data["Phase"].append("Implementation")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 4: Testing
        phase_folder = os.path.join(project_folder, "4_testing")
        os.makedirs(phase_folder, exist_ok=True)
        start_time = time.time()
        
        test_action = QualityAssurance()
        test_results, input_tokens, output_tokens = await test_action.run(
            requirements, design, file_manager, phase_folder
        )
        
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Testing phase completed in {phase_duration:.2f} seconds")
        
        # Record data
        data["Phase"].append("Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 5: Deployment
        phase_folder = os.path.join(project_folder, "5_deployment")
        os.makedirs(phase_folder, exist_ok=True)
        start_time = time.time()
        
        deploy_action = Deployer()
        deployment_plan, input_tokens, output_tokens = await deploy_action.run(
            test_results, file_manager, phase_folder
        )
        
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Deployment phase completed in {phase_duration:.2f} seconds")
        
        # Record data
        data["Phase"].append("Deployment")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Save all final files to the project folder
        file_manager.save_files(project_folder)

        # Create summary of token usage
        logger.info(f"Total input tokens used: {total_input_tokens}")
        logger.info(f"Total output tokens generated: {total_output_tokens}")
        logger.info(f"Total execution time: {total_execution_time:.2f} seconds")

        # Save token usage and execution time to CSV
        df = pd.DataFrame(data)

        # Add total row
        total_row = {
            "Phase": "All Phases",
            "Input Tokens": total_input_tokens,
            "Output Tokens": total_output_tokens,
            "Execution Time (s)": total_execution_time
        }

        # Append total row to the DataFrame
        df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)

        # Save to CSV
        csv_filename = os.path.join(project_folder, "cost.csv")
        df.to_csv(csv_filename, index=False)
        logger.info(f"Token usage and execution time saved to {csv_filename}")
        
        # Create summary file with token usage
        token_summary = {
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_execution_time": total_execution_time,
        }
        
        with open(os.path.join(project_folder, "token_summary.json"), "w") as f:
            json.dump(token_summary, f, indent=2)

        msg = Message(content="Waterfall development process completed successfully! Excel Processor application is ready.", role=self.profile, cause_by=type(deploy_action))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop an Excel Processor application using Waterfall methodology"):
    start_time = time.time()
    role = WaterfallExcelProcessorDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time:.2f} seconds")
    
    # Create or update product_cost.csv with the totals from this run
    update_product_cost_csv()


def update_product_cost_csv():
    """Update the product_cost.csv file with totals from all experiments"""
    product_cost_file = os.path.join(BASE_WATERFALL_FOLDER, "product_cost.csv")
    
    # Find all cost.csv files in experiment folders
    cost_files = []
    for root, dirs, files in os.walk(BASE_WATERFALL_FOLDER):
        if "cost.csv" in files:
            cost_files.append(os.path.join(root, "cost.csv"))
    
    # Extract the total rows from each cost.csv
    total_rows = []
    for cost_file in cost_files:
        try:
            df = pd.read_csv(cost_file)
            total_row = df[df['Phase'] == 'All Phases'].iloc[-1]  # Get the last total row
            total_rows.append(total_row)
        except Exception as e:
            logger.error(f"Error processing {cost_file}: {e}")
    
    if total_rows:
        # Combine all total rows into a single DataFrame
        product_cost_df = pd.DataFrame(total_rows)
        
        # Add a timestamp column
        product_cost_df['Timestamp'] = pd.to_datetime('now').strftime('%Y-%m-%d %H:%M:%S')
        
        # Reorder columns
        product_cost_df = product_cost_df[['Timestamp', 'Phase', 'Input Tokens', 
                                         'Output Tokens', 'Execution Time (s)']]
        
        # Save to product_cost.csv
        product_cost_df.to_csv(product_cost_file, index=False)
        logger.info(f"Updated product cost summary at {product_cost_file}")
    else:
        logger.warning("No cost data found to aggregate")


if __name__ == "__main__":
    fire.Fire(main)