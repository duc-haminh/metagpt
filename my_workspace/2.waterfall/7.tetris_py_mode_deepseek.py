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

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
os.environ['PYGAME_IGNORE_IMPORT_ERRORS'] = '1'

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class FileManager:
    """Manages code files throughout the waterfall process"""
    
    def __init__(self, project_folder):
        self.project_folder = project_folder
        self.files = {
            'tetris.py': '',
            'requirements.txt': 'pygame==2.5.2\n'
        }
        
    def update_files(self, updated_files):
        """Update file contents"""
        for filename, content in updated_files.items():
            if filename in self.files:
                self.files[filename] = content
                
    def save_files(self, phase_folder):
        """Save all current files to the phase folder"""
        for filename, content in self.files.items():
            if content:
                file_path = os.path.join(phase_folder, filename)
                with open(file_path, 'w') as f:
                    f.write(content)
                logger.info(f"Saved {filename} to {file_path}")
    
    def get_file_content(self, filename, max_chars=2000):
        """Get the content of a file with length limitation for context"""
        content = self.files.get(filename, '')
        if len(content) > max_chars:
            return content[:max_chars] + f"\n... (truncated, {len(content) - max_chars} more characters)"
        return content


class RequirementsEngineer(Action):
    PROMPT_TEMPLATE: str = """
    Create a comprehensive Product Requirements Document (PRD) for a Tetris Game in JSON format.
    The document should be extremely detailed and cover all aspects of the game including:
    
    1. Language: English
    2. Programming Language: Python (using Pygame)
    3. Original Requirements: Full specification of all game features
    4. Project Name: "Tetris Clone"
    5. Product Goals: Complete objectives for the game
    6. User Stories: Comprehensive list of all user stories
    7. Competitive Quadrant Chart: Detailed competitive analysis
    8. Requirement Analysis: Thorough technical feasibility analysis
    9. Requirement Pool: Complete prioritized list with ['P0', 'P1', 'P2'] priorities
    10. UI Design: Detailed design including all visual elements and controls
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "WriteRequirements"

    async def run(self, project_folder: str):
        prompt = self.PROMPT_TEMPLATE
        logger.info(f"Agent {self.name} is defining complete requirements.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            prd = json.loads(cleaned_rsp)
            
            requirements_filename = os.path.join(project_folder, "prd.json")
            with open(requirements_filename, 'w') as f:
                json.dump(prd, f, indent=2)
            logger.info(f"Agent {self.name} saved requirements to {requirements_filename}")
            
            requirements_txt_filename = os.path.join(project_folder, "requirements.txt")
            with open(requirements_txt_filename, 'w') as f:
                f.write(json.dumps(prd, indent=2))
            
            return prd, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse PRD JSON: {e}\nResponse was: {cleaned_rsp}")
            requirements_filename = os.path.join(project_folder, "requirements.txt")
            with open(requirements_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class SystemDesigner(Action):
    PROMPT_TEMPLATE: str = """
    Design complete system architecture for {project_name} based on the full Product Requirements Document.
    
    PRD:
    {prd}
    
    Create a comprehensive design document in JSON format covering all aspects including:
    1. Complete architecture description
    2. Detailed class diagram with all classes and methods
    3. Comprehensive data flow diagram
    4. Full pygame setup specifications
    5. Complete game loop implementation
    6. Comprehensive state management
    7. Full requirements mapping
    8. Detailed tetrimino specifications
    9. Complete scoring system
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, project_folder: str):
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            project_name=prd.get('Project Name', 'Tetris Clone') if isinstance(prd, dict) else 'Tetris Clone'
        )
        logger.info(f"Agent {self.name} is designing the complete system")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            design = json.loads(cleaned_rsp)
            
            design_filename = os.path.join(project_folder, "design.json")
            with open(design_filename, 'w') as f:
                json.dump(design, f, indent=2)
            logger.info(f"Agent {self.name} saved design to {design_filename}")
            
            if 'architecture_description' in design:
                arch_filename = os.path.join(project_folder, "architecture.txt")
                with open(arch_filename, 'w') as f:
                    f.write(design['architecture_description'])
            
            return design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse design JSON: {e}\nResponse was: {cleaned_rsp}")
            design_filename = os.path.join(project_folder, "design.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class ImplementationEngineer(Action):
    PROMPT_TEMPLATE: str = """
    Implement the complete {project_name} based on the full design specification.
    
    Design details:
    {design}
    
    Return ONLY the complete content of tetris.py in the following format:
    ```python
    # tetris.py
    <complete_python_implementation>
    ```
    
    If you need to update requirements.txt, include it like this:
    ```text
    # requirements.txt
    <updated_requirements>
    ```
    """

    name: str = "ImplementSystem"

    async def run(self, design: dict, file_manager: FileManager, project_folder: str):
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            design=design_str,
            project_name=design.get('Project Name', 'Tetris Clone') if isinstance(design, dict) else 'Tetris Clone'
        )
        logger.info(f"Agent {self.name} is implementing the complete system")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        updated_files = self.parse_code(rsp)
        file_manager.update_files(updated_files)
        file_manager.save_files(project_folder)
            
        return rsp, input_tokens, output_tokens, updated_files

    @staticmethod
    def parse_code(rsp):
        python_pattern = r"```python(.*?)```"
        requirements_pattern = r"```text(.*?)```"

        python_match = re.search(python_pattern, rsp, re.DOTALL)
        requirements_match = re.search(requirements_pattern, rsp, re.DOTALL)

        updated_files = {}
        
        if python_match:
            python_code = python_match.group(1).strip()
            updated_files["tetris.py"] = python_code
            
        if requirements_match:
            requirements = requirements_match.group(1).strip()
            updated_files["requirements.txt"] = requirements
            
        return updated_files


class QualityEngineer(Action):
    PROMPT_TEMPLATE: str = """
    Perform comprehensive testing of {project_name} based on the full Product Requirements Document.
    
    PRD:
    {prd}
    
    Design:
    {design}
    
    Current implementation:
    {file_summary}
    
    Return a complete test report in JSON format covering:
    1. All tests performed
    2. Detailed results
    3. All issues found with severity
    4. Comprehensive recommendations
    5. Full PRD compliance assessment
    6. Complete manual test instructions
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "TestSystem"

    async def run(self, prd: dict, design: dict, file_manager: FileManager, project_folder: str):
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in file_manager.files.items() 
            if content
        ])
        
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            design=design_str,
            file_summary=file_summary,
            project_name=prd.get('Project Name', 'Tetris Clone') if isinstance(prd, dict) else 'Tetris Clone'
        )
        logger.info(f"Agent {self.name} is performing comprehensive testing")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            test_results = json.loads(cleaned_rsp)
            
            test_results_filename = os.path.join(project_folder, "test_results.json")
            with open(test_results_filename, 'w') as f:
                json.dump(test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved test results to {test_results_filename}")
            
            if 'prd_compliance' in test_results:
                summary_filename = os.path.join(project_folder, "test_summary.txt")
                with open(summary_filename, 'w') as f:
                    f.write(f"PRD Compliance: {test_results['prd_compliance']}\n\n")
                    f.write(f"Issues Found: {len(test_results.get('issues_found', []))}\n")
                    f.write(f"Tests Performed: {len(test_results.get('tests_performed', []))}\n")
            
            if 'manual_test_instructions' in test_results:
                test_instructions = os.path.join(project_folder, "manual_test_instructions.txt")
                with open(test_instructions, 'w') as f:
                    f.write("\n".join(test_results['manual_test_instructions']))

            return test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test results JSON: {e}\nResponse was: {cleaned_rsp}")
            test_results_filename = os.path.join(project_folder, "test_results.txt")
            with open(test_results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class DeploymentEngineer(Action):
    name: str = "DeploySystem"

    async def run(self, test_results: dict, file_manager: FileManager, project_folder: str):
        logger.info(f"Agent {self.name} is deploying the system.")

        test_results_str = json.dumps(test_results, indent=2) if isinstance(test_results, dict) else test_results
        
        deployment_filename = os.path.join(project_folder, "deployment_results.txt")
        with open(deployment_filename, "w") as f:
            f.write(test_results_str)
        logger.info(f"Agent {self.name} deployed the system. Results saved to {deployment_filename}")

        # Save all final files
        file_manager.save_files(project_folder)

        # Create run scripts
        run_script = os.path.join(project_folder, "run_game.bat")
        with open(run_script, "w") as f:
            f.write("@echo off\n")
            f.write("pip install -r requirements.txt\n")
            f.write("python tetris.py\n")
        
        if os.name != 'nt':
            run_script_sh = os.path.join(project_folder, "run_game.sh")
            with open(run_script_sh, "w") as f:
                f.write("#!/bin/bash\n")
                f.write("pip install -r requirements.txt\n")
                f.write("python tetris.py\n")
            os.chmod(run_script_sh, 0o755)

        return "Deployment completed successfully!", 0, 0


class WaterfallTetrisDeveloper(Role):
    name: str = "TetrisDev"
    profile: str = "WaterfallTetrisDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([RequirementsEngineer, SystemDesigner, ImplementationEngineer, QualityEngineer, DeploymentEngineer])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        project_folder = os.path.join(BASE_WATERFALL_FOLDER, f"project_{int(time.time())}")
        os.makedirs(project_folder, exist_ok=True)
        
        file_manager = FileManager(project_folder)

        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0

        # Data for CSV
        data = {
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        # Phase 1: Requirements
        start_time = time.time()
        req_engineer = RequirementsEngineer()
        requirements, input_tokens, output_tokens = await req_engineer.run(project_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info("Requirements phase completed")

        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 2: Design
        start_time = time.time()
        designer = SystemDesigner()
        design, input_tokens, output_tokens = await designer.run(requirements, project_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info("Design phase completed")

        data["Phase"].append("Design")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 3: Implementation
        start_time = time.time()
        implementer = ImplementationEngineer()
        implementation, input_tokens, output_tokens, updated_files = await implementer.run(
            design, 
            file_manager,
            project_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info("Implementation phase completed")

        data["Phase"].append("Implementation")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 4: Testing
        start_time = time.time()
        tester = QualityEngineer()
        test_results, input_tokens, output_tokens = await tester.run(
            requirements,
            design,
            file_manager,
            project_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info("Testing phase completed")

        data["Phase"].append("Testing")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Phase 5: Deployment
        start_time = time.time()
        deployer = DeploymentEngineer()
        deployment_result, input_tokens, output_tokens = await deployer.run(
            test_results,
            file_manager,
            project_folder
        )
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration
        logger.info("Deployment phase completed")

        data["Phase"].append("Deployment")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        logger.info(f"Total input tokens used: {total_input_tokens}")
        logger.info(f"Total output tokens generated: {total_output_tokens}")
        logger.info(f"Total execution time: {total_execution_time:.2f} seconds")

        # Save data to CSV
        df = pd.DataFrame(data)
        
        # Add total row
        total_row = {
            "Phase": "Total",
            "Input Tokens": total_input_tokens,
            "Output Tokens": total_output_tokens,
            "Execution Time (s)": total_execution_time
        }
        
        df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)
        
        csv_filename = os.path.join(project_folder, "cost.csv")
        df.to_csv(csv_filename, index=False)
        logger.info(f"Token usage and execution time saved to {csv_filename}")
        
        token_summary = {
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_execution_time": total_execution_time,
        }
        
        with open(os.path.join(project_folder, "token_summary.json"), "w") as f:
            json.dump(token_summary, f, indent=2)

        msg = Message(content="Waterfall process completed successfully! Tetris game is ready.", role=self.profile, cause_by=type(deployer))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop a Tetris clone using Python and Pygame with Waterfall process"):
    start_time = time.time()
    role = WaterfallTetrisDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time:.2f} seconds")
    
    update_product_cost_csv()


def update_product_cost_csv():
    """Update the product_cost.csv file with totals from all projects"""
    product_cost_file = os.path.join(BASE_WATERFALL_FOLDER, "product_cost.csv")
    
    cost_files = []
    for root, dirs, files in os.walk(BASE_WATERFALL_FOLDER):
        if "cost.csv" in files:
            cost_files.append(os.path.join(root, "cost.csv"))
    
    total_rows = []
    for cost_file in cost_files:
        try:
            df = pd.read_csv(cost_file)
            total_row = df[df['Phase'] == 'Total'].iloc[-1]
            total_rows.append(total_row)
        except Exception as e:
            logger.error(f"Error processing {cost_file}: {e}")
    
    if total_rows:
        product_cost_df = pd.DataFrame(total_rows)
        product_cost_df['Timestamp'] = pd.to_datetime('now').strftime('%Y-%m-%d %H:%M:%S')
        product_cost_df = product_cost_df[['Timestamp', 'Phase', 'Input Tokens', 
                                         'Output Tokens', 'Execution Time (s)']]
        product_cost_df.to_csv(product_cost_file, index=False)
        logger.info(f"Updated product cost summary at {product_cost_file}")
    else:
        logger.warning("No cost data found to aggregate")


if __name__ == "__main__":
    fire.Fire(main)