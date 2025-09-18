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

model_name = "deepseek-chat"
SCRIPT_NAME = os.path.splitext(os.path.basename(__file__))[0]
RESULTS_DIR = f"my_workspace/3.vmodel/result/{model_name}"
BASE_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_vmodel")
os.makedirs(BASE_FOLDER, exist_ok=True)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 and GPT-3.5 use this tokenizer

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class CodeManager:
    """Manages code files through the V-Model development process"""
    
    def __init__(self, experiment_folder):
        self.experiment_folder = experiment_folder
        self.files = {
            'english_learning_app.py': '',
            'requirements.txt': 'flask==3.0.0\nspeechrecognition==3.10.0\npyttsx3==2.90\nnltk==3.8.1'  # Default requirements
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


class RequirementsEngineer(Action):
    PROMPT_TEMPLATE: str = """
    Create a comprehensive Product Requirements Document (PRD) for an English Language Learning App in JSON format.
    The document should include all the following sections:
    
    1. Language: English
    2. Programming Language: Python (using Flask for web interface)
    3. Original Requirements: Detailed description of the app requirements
    4. Project Name: "English Learning Companion"
    5. Product Goals: List of product objectives
    6. User Stories: List of user stories in "As a [role], I want [feature] so that [benefit]" format
    7. Competitive Quadrant Chart: Description of where this product fits in the competitive landscape
    8. Requirement Analysis: Analysis of the requirements including technical feasibility
    9. Requirement Pool: Prioritized list of requirements with ['P0', 'P1', 'P2'] priorities
    10. UI Design draft: High-level description of the UI design
    
    Key features to include:
    - Interactive vocabulary builder with flashcards
    - Grammar exercises with instant feedback
    - Pronunciation practice with speech recognition
    - Conversation practice with AI
    - Progress tracking and analytics
    - Personalized learning paths
    - User authentication system
    - Gamification elements (badges, points)
    - Multi-level difficulty system
    - Cultural notes and real-world usage examples
    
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


class SystemDesigner(Action):
    PROMPT_TEMPLATE: str = """
    Design a complete system architecture for {project_name} based on the entire Product Requirements Document:
    {prd}
    
    Create a comprehensive design document in JSON format with these sections:
    1. architecture_description: Text description of the overall architecture
    2. class_diagram: Mermaid.js syntax for the class diagram
    3. data_flow: Description of data flow between all components
    4. ui_design: Detailed description of all UI components and their behavior
    5. state_management: How all app states are handled
    6. requirements_mapping: How each PRD requirement maps to this implementation
    
    Following the V-Model methodology, your design must be complete and comprehensive, covering:
    - User authentication and profile management system
    - Vocabulary builder module with spaced repetition algorithm
    - Grammar exercise generator with feedback system
    - Speech recognition and pronunciation evaluation
    - Conversation practice module with AI responses
    - Progress tracking and analytics system
    - Gamification engine for rewards and badges
    - Admin interface for content management
    - RESTful API design for future mobile app integration
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, experiment_folder: str):
        # Convert PRD to string if it's a dict
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            project_name=prd.get('Project Name', 'English Learning Companion') if isinstance(prd, dict) else 'English Learning Companion'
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


class AcceptanceTester(Action):
    PROMPT_TEMPLATE: str = """
    Create comprehensive acceptance test cases for the {project_name} based on the Product Requirements Document:
    {prd}
    
    Following the V-Model methodology, these acceptance tests should directly verify the requirements specified in the PRD.
    
    Create a detailed acceptance test plan in JSON format with these sections:
    1. test_cases: List of test cases with descriptions and expected results
    2. requirements_coverage: Mapping of each requirement to test cases
    3. pass_criteria: Criteria for determining if the system passes acceptance testing
    4. test_environment: Description of the required test environment
    5. test_data: Description of any required test data
    
    Focus on testing:
    - User registration and authentication flows
    - Vocabulary learning module functionality
    - Grammar exercise generation and feedback
    - Speech recognition accuracy and pronunciation evaluation
    - Conversation practice with AI
    - Progress tracking and reporting
    - Gamification features
    - Performance under load
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "CreateAcceptanceTests"

    async def run(self, prd: dict, experiment_folder: str):
        # Convert PRD to string if it's a dict
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            project_name=prd.get('Project Name', 'English Learning Companion') if isinstance(prd, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is creating acceptance test cases.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            acceptance_tests = json.loads(cleaned_rsp)
            
            # Save the acceptance tests as JSON
            tests_filename = os.path.join(experiment_folder, "acceptance_tests.json")
            with open(tests_filename, 'w') as f:
                json.dump(acceptance_tests, f, indent=2)
            logger.info(f"Agent {self.name} saved acceptance tests to {tests_filename}")
            
            return acceptance_tests, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse acceptance tests JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            tests_filename = os.path.join(experiment_folder, "acceptance_tests.txt")
            with open(tests_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class HighLevelDesigner(Action):
    PROMPT_TEMPLATE: str = """
    Create a high-level design for {project_name} based on the system architecture:
    {design}
    
    Following the V-Model methodology, this high-level design should focus on:
    - Major components and their interactions
    - Data flow between components
    - High-level algorithms
    - System interfaces
    
    Return the high-level design in JSON format with these sections:
    1. component_diagram: Mermaid.js syntax for component diagram
    2. component_interactions: Description of how components interact
    3. data_flow: Detailed data flow description
    4. algorithms: High-level algorithms for key functions
    5. interfaces: Description of system interfaces
    
    Key components to include:
    - User management service
    - Content delivery engine
    - Exercise generator
    - Speech processing module
    - Conversation AI engine
    - Analytics and reporting
    - Gamification service
    - Admin console
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "CreateHighLevelDesign"

    async def run(self, design: dict, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            design=design_str,
            project_name=design.get('Project Name', 'English Learning Companion') if isinstance(design, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is creating high-level design.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            high_level_design = json.loads(cleaned_rsp)
            
            # Save the high-level design as JSON
            design_filename = os.path.join(experiment_folder, "high_level_design.json")
            with open(design_filename, 'w') as f:
                json.dump(high_level_design, f, indent=2)
            logger.info(f"Agent {self.name} saved high-level design to {design_filename}")
            
            return high_level_design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse high-level design JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            design_filename = os.path.join(experiment_folder, "high_level_design.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class SystemIntegrationTester(Action):
    PROMPT_TEMPLATE: str = """
    Create system integration test cases for {project_name} based on the high-level design:
    {high_level_design}
    
    Following the V-Model methodology, these tests should verify the integration of all system components.
    
    Create a detailed integration test plan in JSON format with these sections:
    1. test_cases: List of integration test cases
    2. component_coverage: Mapping of components to test cases
    3. pass_criteria: Criteria for successful integration
    4. test_environment: Required environment for integration testing
    5. test_data: Required test data for integration testing
    
    Focus on testing interactions between:
    - User management and content delivery
    - Exercise generator and speech processing
    - Conversation AI and analytics
    - Gamification service and all other modules
    - Frontend and backend services
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "CreateIntegrationTests"

    async def run(self, high_level_design: dict, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(high_level_design, indent=2) if isinstance(high_level_design, dict) else high_level_design
        
        prompt = self.PROMPT_TEMPLATE.format(
            high_level_design=design_str,
            project_name=high_level_design.get('Project Name', 'English Learning Companion') if isinstance(high_level_design, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is creating integration test cases.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            integration_tests = json.loads(cleaned_rsp)
            
            # Save the integration tests as JSON
            tests_filename = os.path.join(experiment_folder, "integration_tests.json")
            with open(tests_filename, 'w') as f:
                json.dump(integration_tests, f, indent=2)
            logger.info(f"Agent {self.name} saved integration tests to {tests_filename}")
            
            return integration_tests, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse integration tests JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            tests_filename = os.path.join(experiment_folder, "integration_tests.txt")
            with open(tests_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class DetailedDesigner(Action):
    PROMPT_TEMPLATE: str = """
    Create a detailed design for {project_name} based on the high-level design:
    {high_level_design}
    
    Following the V-Model methodology, this detailed design should focus on:
    - Detailed component specifications
    - Detailed algorithms
    - Detailed data structures
    - Detailed interfaces
    
    Return the detailed design in JSON format with these sections:
    1. component_specs: Detailed specifications for each component
    2. detailed_algorithms: Detailed algorithms for all functions
    3. data_structures: Detailed data structures
    4. detailed_interfaces: Detailed interface specifications
    
    Include detailed specifications for:
    - User authentication flow and security
    - Vocabulary spaced repetition algorithm
    - Grammar exercise generation logic
    - Speech recognition integration
    - AI conversation response generation
    - Progress tracking calculations
    - Gamification rules engine
    - Database schema design
    - API endpoint specifications
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "CreateDetailedDesign"

    async def run(self, high_level_design: dict, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(high_level_design, indent=2) if isinstance(high_level_design, dict) else high_level_design
        
        prompt = self.PROMPT_TEMPLATE.format(
            high_level_design=design_str,
            project_name=high_level_design.get('Project Name', 'English Learning Companion') if isinstance(high_level_design, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is creating detailed design.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            detailed_design = json.loads(cleaned_rsp)
            
            # Save the detailed design as JSON
            design_filename = os.path.join(experiment_folder, "detailed_design.json")
            with open(design_filename, 'w') as f:
                json.dump(detailed_design, f, indent=2)
            logger.info(f"Agent {self.name} saved detailed design to {design_filename}")
            
            return detailed_design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse detailed design JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            design_filename = os.path.join(experiment_folder, "detailed_design.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class UnitTester(Action):
    PROMPT_TEMPLATE: str = """
    Create unit test cases for {project_name} based on the detailed design:
    {detailed_design}
    
    Following the V-Model methodology, these unit tests should verify individual components.
    
    Create a detailed unit test plan in JSON format with these sections:
    1. test_cases: List of unit test cases
    2. component_coverage: Mapping of components to test cases
    3. pass_criteria: Criteria for successful unit testing
    4. test_environment: Required environment for unit testing
    5. test_data: Required test data for unit testing
    
    Include unit tests for:
    - User authentication functions
    - Vocabulary learning algorithms
    - Grammar exercise generation
    - Speech recognition wrapper
    - AI response generation
    - Progress tracking calculations
    - Gamification rules
    - Database access layer
    - API endpoint handlers
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "CreateUnitTests"

    async def run(self, detailed_design: dict, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(detailed_design, indent=2) if isinstance(detailed_design, dict) else detailed_design
        
        prompt = self.PROMPT_TEMPLATE.format(
            detailed_design=design_str,
            project_name=detailed_design.get('Project Name', 'English Learning Companion') if isinstance(detailed_design, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is creating unit test cases.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            unit_tests = json.loads(cleaned_rsp)
            
            # Save the unit tests as JSON
            tests_filename = os.path.join(experiment_folder, "unit_tests.json")
            with open(tests_filename, 'w') as f:
                json.dump(unit_tests, f, indent=2)
            logger.info(f"Agent {self.name} saved unit tests to {tests_filename}")
            
            return unit_tests, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse unit tests JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            tests_filename = os.path.join(experiment_folder, "unit_tests.txt")
            with open(tests_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Developer(Action):
    PROMPT_TEMPLATE: str = """
    Implement the complete {project_name} according to the detailed design:
    {detailed_design}
    
    Following the V-Model methodology, you must implement the entire system according to the specifications.
    
    Create a Python file (english_learning_app.py) using Flask that implements:
    - User authentication system
    - Vocabulary learning module with flashcards
    - Grammar exercise generator
    - Speech recognition for pronunciation practice
    - Simple AI conversation partner
    - Progress tracking dashboard
    - Gamification elements (points, badges)
    - Admin interface
    
    Also create appropriate HTML templates for the web interface.
    
    Return the complete code in the following format:
    ```python
    # english_learning_app.py
    <your_complete_python_code_here>
    ```
    
    Also include a requirements.txt file with the necessary dependencies:
    ```text
    # requirements.txt
    flask==3.0.0
    speechrecognition==3.10.0
    pyttsx3==2.90
    nltk==3.8.1
    ```
    
    Make sure to implement ALL features completely as per the design document.
    """

    name: str = "ImplementSystem"

    async def run(self, detailed_design: dict, code_manager: CodeManager, experiment_folder: str):
        # Convert design to string if it's a dict
        design_str = json.dumps(detailed_design, indent=2) if isinstance(detailed_design, dict) else detailed_design
        
        prompt = self.PROMPT_TEMPLATE.format(
            detailed_design=design_str,
            project_name=detailed_design.get('Project Name', 'English Learning Companion') if isinstance(detailed_design, dict) else 'English Learning Companion'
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
        # Extract Python code and requirements from the response
        python_pattern = r"```python(.*?)```"
        requirements_pattern = r"```text(.*?)```"

        python_match = re.search(python_pattern, rsp, re.DOTALL)
        requirements_match = re.search(requirements_pattern, rsp, re.DOTALL)

        updated_files = {}
        
        if python_match:
            python_code = python_match.group(1).strip()
            updated_files["english_learning_app.py"] = python_code
            
        if requirements_match:
            requirements_content = requirements_match.group(1).strip()
            updated_files["requirements.txt"] = requirements_content
            
        return updated_files


class UnitTestExecutor(Action):
    PROMPT_TEMPLATE: str = """
    Execute unit tests for {project_name} based on the implementation and unit test plan.
    
    Implementation files:
    {file_summary}
    
    Unit test plan:
    {unit_tests}
    
    Following the V-Model methodology, execute all unit tests and report results.
    
    Return a detailed unit test execution report in JSON format with these sections:
    1. tests_executed: List of tests executed with results
    2. pass_fail_summary: Summary of passed/failed tests
    3. issues_found: Detailed description of any issues found
    4. recommendations: Recommendations for fixing any issues
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "ExecuteUnitTests"

    async def run(self, unit_tests: dict, code_manager: CodeManager, experiment_folder: str):
        # Create a summary of files instead of sending full content
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in code_manager.files.items() 
            if content
        ])
        
        # Convert unit tests to string if it's a dict
        unit_tests_str = json.dumps(unit_tests, indent=2) if isinstance(unit_tests, dict) else unit_tests
        
        prompt = self.PROMPT_TEMPLATE.format(
            unit_tests=unit_tests_str,
            file_summary=file_summary,
            project_name=unit_tests.get('Project Name', 'English Learning Companion') if isinstance(unit_tests, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is executing unit tests.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            unit_test_results = json.loads(cleaned_rsp)
            
            # Save the unit test results as JSON
            results_filename = os.path.join(experiment_folder, "unit_test_results.json")
            with open(results_filename, 'w') as f:
                json.dump(unit_test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved unit test results to {results_filename}")
            
            return unit_test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse unit test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            results_filename = os.path.join(experiment_folder, "unit_test_results.txt")
            with open(results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class IntegrationTestExecutor(Action):
    PROMPT_TEMPLATE: str = """
    Execute integration tests for {project_name} based on the implementation and integration test plan.
    
    Implementation files:
    {file_summary}
    
    Integration test plan:
    {integration_tests}
    
    Following the V-Model methodology, execute all integration tests and report results.
    
    Return a detailed integration test execution report in JSON format with these sections:
    1. tests_executed: List of tests executed with results
    2. pass_fail_summary: Summary of passed/failed tests
    3. issues_found: Detailed description of any issues found
    4. recommendations: Recommendations for fixing any issues
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "ExecuteIntegrationTests"

    async def run(self, integration_tests: dict, code_manager: CodeManager, experiment_folder: str):
        # Create a summary of files instead of sending full content
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in code_manager.files.items() 
            if content
        ])
        
        # Convert integration tests to string if it's a dict
        integration_tests_str = json.dumps(integration_tests, indent=2) if isinstance(integration_tests, dict) else integration_tests
        
        prompt = self.PROMPT_TEMPLATE.format(
            integration_tests=integration_tests_str,
            file_summary=file_summary,
            project_name=integration_tests.get('Project Name', 'English Learning Companion') if isinstance(integration_tests, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is executing integration tests.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            integration_test_results = json.loads(cleaned_rsp)
            
            # Save the integration test results as JSON
            results_filename = os.path.join(experiment_folder, "integration_test_results.json")
            with open(results_filename, 'w') as f:
                json.dump(integration_test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved integration test results to {results_filename}")
            
            return integration_test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse integration test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            results_filename = os.path.join(experiment_folder, "integration_test_results.txt")
            with open(results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class AcceptanceTestExecutor(Action):
    PROMPT_TEMPLATE: str = """
    Execute acceptance tests for {project_name} based on the implementation and acceptance test plan.
    
    Implementation files:
    {file_summary}
    
    Acceptance test plan:
    {acceptance_tests}
    
    Following the V-Model methodology, execute all acceptance tests and report results.
    
    Return a detailed acceptance test execution report in JSON format with these sections:
    1. tests_executed: List of tests executed with results
    2. pass_fail_summary: Summary of passed/failed tests
    3. requirements_verified: Mapping of requirements to verification status
    4. issues_found: Detailed description of any issues found
    5. recommendations: Recommendations for fixing any issues
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "ExecuteAcceptanceTests"

    async def run(self, acceptance_tests: dict, code_manager: CodeManager, experiment_folder: str):
        # Create a summary of files instead of sending full content
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in code_manager.files.items() 
            if content
        ])
        
        # Convert acceptance tests to string if it's a dict
        acceptance_tests_str = json.dumps(acceptance_tests, indent=2) if isinstance(acceptance_tests, dict) else acceptance_tests
        
        prompt = self.PROMPT_TEMPLATE.format(
            acceptance_tests=acceptance_tests_str,
            file_summary=file_summary,
            project_name=acceptance_tests.get('Project Name', 'English Learning Companion') if isinstance(acceptance_tests, dict) else 'English Learning Companion'
        )
        logger.info(f"Agent {self.name} is executing acceptance tests.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        # Clean the response by removing Markdown code block syntax if present
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            # Validate the JSON response
            acceptance_test_results = json.loads(cleaned_rsp)
            
            # Save the acceptance test results as JSON
            results_filename = os.path.join(experiment_folder, "acceptance_test_results.json")
            with open(results_filename, 'w') as f:
                json.dump(acceptance_test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved acceptance test results to {results_filename}")
            
            # Run the app for testing
            app_file = os.path.join(experiment_folder, "english_learning_app.py")
            if os.path.exists(app_file):
                logger.info(f"App available for testing at: {app_file}")
                # Install dependencies first
                requirements_file = os.path.join(experiment_folder, "requirements.txt")
                if os.path.exists(requirements_file):
                    try:
                        subprocess.run(["pip", "install", "-r", requirements_file], check=True)
                        logger.info("Dependencies installed successfully")
                        # Install NLTK data
                        subprocess.run(["python", "-m", "nltk.downloader", "popular"], check=True)
                    except subprocess.CalledProcessError as e:
                        logger.error(f"Failed to install dependencies: {e}")

            return acceptance_test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse acceptance test results JSON: {e}\nResponse was: {cleaned_rsp}")
            # Fallback to saving the raw response
            results_filename = os.path.join(experiment_folder, "acceptance_test_results.txt")
            with open(results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Deployer(Action):
    PROMPT_TEMPLATE: str = """
    Prepare a comprehensive deployment plan for the {project_name}.
    
    Based on the test results:
    {test_results}
    
    Following the V-Model methodology, create a thorough deployment document that includes:
    1. deployment_checklist: List of items to verify before deployment
    2. deployment_process: Step-by-step process for deployment
    3. rollback_plan: Steps to take if deployment issues occur
    4. maintenance_plan: Plan for ongoing maintenance
    5. user_documentation: Basic instructions for users
    
    Include specific instructions for:
    - Python environment setup
    - Flask application deployment
    - Required system dependencies
    - Configuration for production
    - Scaling considerations
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DeploySystem"

    async def run(self, test_results: dict, experiment_folder: str, project_name: str = "English Learning Companion"):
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
            
            # Copy final files to a "production" folder
            production_folder = os.path.join(experiment_folder, "production")
            os.makedirs(production_folder, exist_ok=True)
            
            for filename in ["english_learning_app.py", "requirements.txt"]:
                src = os.path.join(experiment_folder, filename)
                if os.path.exists(src):
                    dst = os.path.join(production_folder, filename)
                    with open(src, 'r') as src_file:
                        content = src_file.read()
                        with open(dst, 'w') as dst_file:
                            dst_file.write(content)
            
            logger.info(f"Deployment completed. Production files saved to {production_folder}")
            
            return deployment_plan, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse deployment plan JSON: {e}\nResponse was: {cleaned_rsp}")
            deployment_filename = os.path.join(experiment_folder, "deployment_plan.txt")
            with open(deployment_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class VModelEnglishLearningDeveloper(Role):
    name: str = "Alice"
    profile: str = "VModelEnglishLearningDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([
            RequirementsEngineer, 
            AcceptanceTester,
            SystemDesigner,
            SystemIntegrationTester,
            HighLevelDesigner,
            DetailedDesigner,
            UnitTester,
            Developer,
            UnitTestExecutor,
            IntegrationTestExecutor,
            AcceptanceTestExecutor,
            Deployer
        ])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        experiment_folder = os.path.join(BASE_FOLDER, f"experiment_{int(time.time())}")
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

        # ==============================================
        # Requirements Phase (left side of V-Model)
        # ==============================================
        logger.info("Starting Requirements Phase")
        phase_folder = os.path.join(experiment_folder, "1_Requirements")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        req_engineer = RequirementsEngineer()
        requirements, input_tokens, output_tokens = await req_engineer.run(phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Acceptance Test Planning (right side of V-Model)
        # ==============================================
        logger.info("Starting Acceptance Test Planning")
        phase_folder = os.path.join(experiment_folder, "2_Acceptance_Test_Planning")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        acceptance_tester = AcceptanceTester()
        acceptance_tests, input_tokens, output_tokens = await acceptance_tester.run(requirements, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Acceptance Test Planning")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # System Design Phase (left side of V-Model)
        # ==============================================
        logger.info("Starting System Design Phase")
        phase_folder = os.path.join(experiment_folder, "3_System_Design")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        system_designer = SystemDesigner()
        system_design, input_tokens, output_tokens = await system_designer.run(requirements, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("System Design")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Integration Test Planning (right side of V-Model)
        # ==============================================
        logger.info("Starting Integration Test Planning")
        phase_folder = os.path.join(experiment_folder, "4_Integration_Test_Planning")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        integration_tester = SystemIntegrationTester()
        integration_tests, input_tokens, output_tokens = await integration_tester.run(system_design, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Integration Test Planning")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # High-Level Design Phase (left side of V-Model)
        # ==============================================
        logger.info("Starting High-Level Design Phase")
        phase_folder = os.path.join(experiment_folder, "5_High_Level_Design")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        high_level_designer = HighLevelDesigner()
        high_level_design, input_tokens, output_tokens = await high_level_designer.run(system_design, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("High-Level Design")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Detailed Design Phase (left side of V-Model)
        # ==============================================
        logger.info("Starting Detailed Design Phase")
        phase_folder = os.path.join(experiment_folder, "6_Detailed_Design")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        detailed_designer = DetailedDesigner()
        detailed_design, input_tokens, output_tokens = await detailed_designer.run(high_level_design, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Detailed Design")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Unit Test Planning (right side of V-Model)
        # ==============================================
        logger.info("Starting Unit Test Planning")
        phase_folder = os.path.join(experiment_folder, "7_Unit_Test_Planning")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        unit_tester = UnitTester()
        unit_tests, input_tokens, output_tokens = await unit_tester.run(detailed_design, phase_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Unit Test Planning")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Implementation Phase (bottom of V-Model)
        # ==============================================
        logger.info("Starting Implementation Phase")
        phase_folder = os.path.join(experiment_folder, "8_Implementation")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        developer = Developer()
        code_text, input_tokens, output_tokens, updated_files = await developer.run(
            detailed_design, code_manager, phase_folder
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
        
        # Record data for CSV
        data["Phase"].append("Implementation")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Unit Testing Phase (right side of V-Model)
        # ==============================================
        logger.info("Starting Unit Testing Phase")
        phase_folder = os.path.join(experiment_folder, "9_Unit_Testing")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        unit_test_executor = UnitTestExecutor()
        unit_test_results, input_tokens, output_tokens = await unit_test_executor.run(
            unit_tests, code_manager, phase_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Unit Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Integration Testing Phase (right side of V-Model)
        # ==============================================
        logger.info("Starting Integration Testing Phase")
        phase_folder = os.path.join(experiment_folder, "10_Integration_Testing")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        integration_test_executor = IntegrationTestExecutor()
        integration_test_results, input_tokens, output_tokens = await integration_test_executor.run(
            integration_tests, code_manager, phase_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Integration Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Acceptance Testing Phase (right side of V-Model)
        # ==============================================
        logger.info("Starting Acceptance Testing Phase")
        phase_folder = os.path.join(experiment_folder, "11_Acceptance_Testing")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        acceptance_test_executor = AcceptanceTestExecutor()
        acceptance_test_results, input_tokens, output_tokens = await acceptance_test_executor.run(
            acceptance_tests, code_manager, phase_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
        # Record data for CSV
        data["Phase"].append("Acceptance Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # ==============================================
        # Deployment Phase
        # ==============================================
        logger.info("Starting Deployment Phase")
        phase_folder = os.path.join(experiment_folder, "12_Deployment")
        os.makedirs(phase_folder, exist_ok=True)
        
        start_time = time.time()
        deployer = Deployer()
        project_name = requirements.get('Project Name', 'English Learning Companion') if isinstance(requirements, dict) else 'English Learning Companion'
        deployment_plan, input_tokens, output_tokens = await deployer.run(
            acceptance_test_results, phase_folder, project_name
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        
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

        msg = Message(content="V-Model development process completed successfully!", role=self.profile, cause_by=type(deployer))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop an English Language Learning App using the V-Model process"):
    start_time = time.time()
    role = VModelEnglishLearningDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time:.2f} seconds")
    
    # Create or update product_cost.csv with the totals from this run
    update_product_cost_csv()


def update_product_cost_csv():
    """Update the product_cost.csv file with totals from all experiments"""
    product_cost_file = os.path.join(BASE_FOLDER, "product_cost.csv")
    
    # Find all cost.csv files in experiment folders
    cost_files = []
    for root, dirs, files in os.walk(BASE_FOLDER):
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