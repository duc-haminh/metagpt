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

model_name = "gpt-4.1"
SCRIPT_NAME = os.path.splitext(os.path.basename(__file__))[0]
RESULTS_DIR = f"my_workspace/2.waterfall/result/{model_name}"
BASE_WATERFALL_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_waterfall")
os.makedirs(BASE_WATERFALL_FOLDER, exist_ok=True)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 and GPT-3.5 use this tokenizer

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class CodeManager:
    """Manages Python code files through the waterfall development process"""
    
    def __init__(self, experiment_folder):
        self.experiment_folder = experiment_folder
        self.files = {
            'main.py': '',
            'qr_generator.py': '',
            'config.py': '',
            'utils.py': '',
            'gui.py': ''
        }
        
    def update_files(self, phase_folder):
        """Update file contents from the latest phase"""
        for filename in self.files.keys():
            file_path = os.path.join(phase_folder, filename)
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    self.files[filename] = f.read()
    
    def get_file_content(self, filename, max_chars=2000):
        """Get the content of a file with length limitation for context"""
        content = self.files.get(filename, '')
        if len(content) > max_chars:
            return content[:max_chars] + f"\n... (truncated, {len(content) - max_chars} more characters)"
        return content
    
    def save_files(self, phase_folder, updated_files=None):
        """Save all current files to the phase folder"""
        for filename, content in self.files.items():
            # Only write non-empty files
            if content:
                file_path = os.path.join(phase_folder, filename)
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
    Create a comprehensive Product Requirements Document (PRD) for a QR Code Generator application in JSON format.
    The document should include all the following sections:
    
    1. Language: English
    2. Programming Language: Python (using qrcode and Pillow libraries)
    3. Original Requirements: Detailed description of the application requirements
    4. Project Name: "QR Code Generator"
    5. Product Goals: List of product objectives
    6. User Stories: List of user stories in "As a [role], I want [feature] so that [benefit]" format
    7. Competitive Quadrant Chart: Description of where this product fits in the competitive landscape
    8. Requirement Analysis: Analysis of the requirements including technical feasibility
    9. Requirement Pool: Prioritized list of requirements with ['P0', 'P1', 'P2'] priorities
    10. UI Design draft: High-level description of the UI design
    
    Key features to include:
    - Generate QR codes from text input
    - Customizable QR code size
    - Customizable QR code colors (foreground and background)
    - Error correction levels (L, M, Q, H)
    - Save QR code as image file (PNG, JPEG)
    - GUI interface with input fields and preview
    - Command-line interface for batch generation
    - Support for generating QR codes with logos
    - Support for generating QR codes with different versions
    - Support for generating QR codes with different border sizes
    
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
    Design a complete system architecture for {project_name} based on the entire Product Requirements Document:
    {prd}
    
    Create a comprehensive design document in JSON format with these sections:
    1. architecture_description: Text description of the overall architecture
    2. class_diagram: Mermaid.js syntax for the class diagram showing all classes and relationships
    3. data_flow: Description of data flow between all components
    4. ui_design: Detailed description of all UI components and their behavior
    5. state_management: How all application states are handled
    6. requirements_mapping: How each PRD requirement maps to this implementation
    
    Since this is a Waterfall methodology project, your design must be complete and comprehensive, covering:
    - QR code generation core logic
    - Image generation and saving functionality
    - GUI interface components and layout
    - Command-line interface design
    - Color customization system
    - Error correction implementation
    - Logo embedding functionality
    - Version and border size handling
    - File saving options
    
    The application will be implemented in Python using qrcode and Pillow libraries, with Tkinter for GUI.
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, experiment_folder: str):
        # Convert PRD to string if it's a dict
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            project_name=prd.get('Project Name', 'QR Code Generator') if isinstance(prd, dict) else 'QR Code Generator'
        )
        logger.info(f"Agent {self.name} is designing the complete system.")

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
            logger.info(f"Agent {self.name} saved complete design to {design_filename}")
            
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
    Implement the complete {project_name} according to the detailed design:
    {design}
    
    Following the Waterfall methodology, you must implement the entire system in one phase.
    Include all the features described in the design document.
    
    Create all these Python files:
    - main.py (entry point, CLI interface)
    - qr_generator.py (core QR code generation logic)
    - config.py (application configuration, constants)
    - utils.py (utility functions)
    - gui.py (GUI interface using Tkinter)
    
    For a QR Code Generator, ensure you implement:
    - Core QR code generation using qrcode library
    - Image generation and saving using Pillow
    - Color customization (foreground and background)
    - Error correction levels (L, M, Q, H)
    - GUI interface with input fields and preview
    - Command-line interface with options for all features
    - Logo embedding functionality
    - Version and border size configuration
    - File saving in multiple formats (PNG, JPEG)
    
    The implementation should use:
    - qrcode for QR generation
    - Pillow (PIL) for image handling
    - Tkinter for GUI
    - argparse for CLI
    
    Import statements and file structure should be clear and well-organized.
    
    Return the complete code for all files in the following format:
    ```python
    # main.py
    <your_complete_python_code_here>
    ```
    
    ```python
    # qr_generator.py
    <your_complete_python_code_here>
    ```
    
    ```python
    # config.py
    <your_complete_python_code_here>
    ```
    
    ```python
    # utils.py
    <your_complete_python_code_here>
    ```
    
    ```python
    # gui.py
    <your_complete_python_code_here>
    ```
    
    Make sure to implement ALL features completely as per the design document.
    """

    name: str = "ImplementSystem"

    async def run(self, design: dict, code_manager: CodeManager, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            design=design_str,
            project_name=design.get('Project Name', 'QR Code Generator') if isinstance(design, dict) else 'QR Code Generator'
        )
        logger.info(f"Agent {self.name} is implementing the complete system.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Parse the implemented files
        updated_files = self.parse_code(rsp)
        
        # Update the code manager with new files and save them
        code_manager.save_files(experiment_folder, updated_files)
            
        return rsp, input_tokens, output_tokens, updated_files

    @staticmethod
    def parse_code(rsp):
        # Extract Python code from the response for each file
        file_patterns = {
            "main.py": r"```python\s*# main\.py\s*(.*?)```",
            "qr_generator.py": r"```python\s*# qr_generator\.py\s*(.*?)```",
            "config.py": r"```python\s*# config\.py\s*(.*?)```",
            "utils.py": r"```python\s*# utils\.py\s*(.*?)```",
            "gui.py": r"```python\s*# gui\.py\s*(.*?)```"
        }

        updated_files = {}
        
        for filename, pattern in file_patterns.items():
            match = re.search(pattern, rsp, re.DOTALL)
            if match:
                code = match.group(1).strip()
                updated_files[filename] = code
                
        return updated_files


class Tester(Action):
    PROMPT_TEMPLATE: str = """
    Thoroughly test the {project_name} implementation against the requirements and design.
    
    Based on the Product Requirements Document:
    {prd}
    
    And the complete design:
    {design}
    
    Test ALL aspects of the implementation in these files:
    {file_summary}
    
    Following the Waterfall methodology, this comprehensive testing must verify:
    - QR code generation works for various input texts
    - All color customization options work correctly
    - All error correction levels function properly
    - GUI interface works as expected with all features
    - CLI interface works with all specified options
    - Logo embedding works correctly
    - Different versions and border sizes work as expected
    - Image saving works for all supported formats
    - All requirements from the PRD are fully implemented
    
    Return a comprehensive test report in JSON format with these sections:
    1. tests_performed: Complete list of tests performed with descriptions
    2. results: Pass/fail status for each test
    3. issues_found: Any bugs or issues discovered with severity levels
    4. requirements_coverage: Assessment of how each requirement was tested
    5. prd_compliance: Assessment of how well the complete implementation matches the PRD
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "TestSystem"

    async def run(self, prd: dict, design: dict, code_manager: CodeManager, experiment_folder: str):
        # Create a summary of files instead of sending full content
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in code_manager.files.items() 
            if content
        ])
        
        # Convert PRD and design to strings if they're dicts
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            design=design_str,
            file_summary=file_summary,
            project_name=prd.get('Project Name', 'QR Code Generator') if isinstance(prd, dict) else 'QR Code Generator'
        )
        logger.info(f"Agent {self.name} is performing comprehensive testing of the system.")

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
            
            # Create a run script to launch the application
            run_script = os.path.join(experiment_folder, "run_qr_generator.py")
            with open(run_script, 'w') as f:
                f.write("import gui\n\ngui.main()")
            logger.info(f"Created run script at: {run_script}")

            return test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            test_results_filename = os.path.join(experiment_folder, "test_results.txt")
            with open(test_results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Deployer(Action):
    PROMPT_TEMPLATE: str = """
    Prepare a comprehensive deployment plan for the {project_name}.
    
    Based on the test results:
    {test_results}
    
    Following the Waterfall methodology, create a thorough deployment document that includes:
    1. deployment_checklist: List of items to verify before deployment (Python version, required libraries)
    2. deployment_process: Step-by-step process for deployment, including packaging the application
    3. rollback_plan: Steps to take if deployment issues occur
    4. maintenance_plan: Plan for ongoing maintenance and future updates
    5. user_documentation: Basic instructions for users on how to install and use
    
    Additionally, create a requirements.txt file that specifies all needed Python packages.
    Create an installation and setup guide for different operating systems.
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DeploySystem"

    async def run(self, test_results: dict, experiment_folder: str, project_name: str = "QR Code Generator"):
        logger.info(f"Agent {self.name} is preparing deployment plan.")

        # Convert test_results to string if it's a dict
        test_results_str = json.dumps(test_results, indent=2) if isinstance(test_results, dict) else test_results
        
        prompt = self.PROMPT_TEMPLATE.format(
            test_results=test_results_str,
            project_name=project_name
        )
        
        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            deployment_plan = json.loads(cleaned_rsp)
            
            # Save the deployment plan as JSON
            deployment_filename = os.path.join(experiment_folder, "deployment_plan.json")
            with open(deployment_filename, 'w') as f:
                json.dump(deployment_plan, f, indent=2)
                
            logger.info(f"Agent {self.name} saved deployment plan to {deployment_filename}")
            
            # Create a requirements.txt file
            requirements_txt = os.path.join(experiment_folder, "requirements.txt")
            with open(requirements_txt, 'w') as f:
                f.write("qrcode>=7.4\n")
                f.write("Pillow>=9.0\n")
                
            # Create a simple README.md file
            readme_file = os.path.join(experiment_folder, "README.md")
            with open(readme_file, 'w') as f:
                f.write(f"# {project_name}\n\n")
                f.write("## Installation\n\n")
                f.write("1. Ensure you have Python 3.8+ installed\n")
                f.write("2. Install dependencies: `pip install -r requirements.txt`\n")
                f.write("3. Run the GUI: `python run_qr_generator.py`\n")
                f.write("4. For CLI usage: `python main.py --help`\n\n")
                f.write("## Features\n\n")
                f.write("- Generate QR codes from text input\n")
                f.write("- Customize colors, size, and error correction\n")
                f.write("- Save as PNG or JPEG\n")
                f.write("- Embed logos in QR codes\n")
                f.write("- Both GUI and CLI interfaces\n")
            
            # Copy final files to a "distribution" folder
            dist_folder = os.path.join(experiment_folder, "dist")
            os.makedirs(dist_folder, exist_ok=True)
            
            for filename in ["main.py", "qr_generator.py", "config.py", "utils.py", "gui.py", "run_qr_generator.py", "requirements.txt"]:
                src = os.path.join(experiment_folder, filename)
                if os.path.exists(src):
                    dst = os.path.join(dist_folder, filename)
                    with open(src, 'r') as src_file:
                        content = src_file.read()
                        with open(dst, 'w') as dst_file:
                            dst_file.write(content)
            
            logger.info(f"Deployment completed. Distribution files saved to {dist_folder}")
            
            return deployment_plan, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse deployment plan JSON: {e}\nResponse was: {cleaned_rsp}")
            deployment_filename = os.path.join(experiment_folder, "deployment_plan.txt")
            with open(deployment_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class WaterfallQRGeneratorDeveloper(Role):
    name: str = "QRGeneratorDeveloper"
    profile: str = "WaterfallQRGeneratorDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([Project_manager, Designer, Developer, Tester, Deployer])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        experiment_folder = os.path.join(BASE_WATERFALL_FOLDER, f"experiment_{int(time.time())}")
        os.makedirs(experiment_folder, exist_ok=True)
        
        # Initialize the code manager
        code_manager = CodeManager(experiment_folder)

        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0

        # Initialize data for CSV
        data = {
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        # Phase 1: Requirements - Create Product Requirements Document
        logger.info("Starting Phase 1: Requirements Definition")
        phase_folder = os.path.join(experiment_folder, "1_Requirements")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        write_req_action = Project_manager()
        requirements, input_tokens, output_tokens = await write_req_action.run(phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Phase 1: Requirements completed in {phase_duration:.2f} seconds")

        # Record data for CSV
        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 2: Design - Create Complete System Design
        logger.info("Starting Phase 2: System Design")
        phase_folder = os.path.join(experiment_folder, "2_Design")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        design_action = Designer()
        design, input_tokens, output_tokens = await design_action.run(requirements, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Phase 2: Design completed in {phase_duration:.2f} seconds")

        # Record data for CSV
        data["Phase"].append("Design")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 3: Implementation - Implement the Complete System
        logger.info("Starting Phase 3: Implementation")
        phase_folder = os.path.join(experiment_folder, "3_Implementation")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        implement_action = Developer()
        code_text, input_tokens, output_tokens, updated_files = await implement_action.run(
            design, code_manager, phase_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Update code manager with implemented files
        code_manager.update_files(phase_folder)
        
        # Also save the files to the experiment root for easy access
        code_manager.save_files(experiment_folder)
        
        logger.info(f"Phase 3: Implementation completed in {phase_duration:.2f} seconds. Files created: {list(updated_files.keys())}")

        # Record data for CSV
        data["Phase"].append("Implementation")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 4: Testing - Test the Complete System
        logger.info("Starting Phase 4: Testing")
        phase_folder = os.path.join(experiment_folder, "4_Testing")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        test_action = Tester()
        test_results, input_tokens, output_tokens = await test_action.run(
            requirements, design, code_manager, phase_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Phase 4: Testing completed in {phase_duration:.2f} seconds")

        # Record data for CSV
        data["Phase"].append("Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 5: Deployment - Prepare Deployment Plan and Deploy the System
        logger.info("Starting Phase 5: Deployment")
        phase_folder = os.path.join(experiment_folder, "5_Deployment")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        deploy_action = Deployer()
        project_name = requirements.get('Project Name', 'QR Code Generator') if isinstance(requirements, dict) else 'QR Code Generator'
        deployment_plan, input_tokens, output_tokens = await deploy_action.run(
            test_results, phase_folder, project_name
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info(f"Phase 5: Deployment completed in {phase_duration:.2f} seconds")

        # Record data for CSV
        data["Phase"].append("Deployment")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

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
        csv_filename = os.path.join(experiment_folder, "cost.csv")
        df.to_csv(csv_filename, index=False)
        logger.info(f"Token usage and execution time saved to {csv_filename}")
        
        # Create summary file with token usage
        token_summary = {
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_execution_time": total_execution_time,
        }
        
        with open(os.path.join(experiment_folder, "token_summary.json"), "w") as f:
            json.dump(token_summary, f, indent=2)

        # Create a script to run the application with proper instructions
        run_script_path = os.path.join(experiment_folder, "run_app.py")
        with open(run_script_path, 'w') as f:
            f.write("""\"\"\"
QR Code Generator Runner

This script launches the QR Code Generator application.
Ensure you have installed all required dependencies by running:
pip install -r requirements.txt
\"\"\"

import gui

if __name__ == "__main__":
    gui.main()
""")
        
        # Make the script executable
        os.chmod(run_script_path, 0o755)
        logger.info(f"Created application runner script at {run_script_path}")

        msg = Message(content="Waterfall development process for QR Code Generator completed successfully!", role=self.profile, cause_by=type(deploy_action))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop a QR Code Generator using the Waterfall process"):
    start_time = time.time()
    role = WaterfallQRGeneratorDeveloper()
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