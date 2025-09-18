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
RESULTS_DIR = f"my_workspace/1.agile/result/{model_name}"
BASE_AGILE_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_agile")
os.makedirs(BASE_AGILE_FOLDER, exist_ok=True)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class SprintManager:
    """Manages code between sprints to avoid sending full content each time"""
    
    def __init__(self, experiment_folder):
        self.experiment_folder = experiment_folder
        self.files = {
            'index.html': '',
            'style.css': '',
            'script.js': '',
            'app.js': ''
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
            if content:
                file_path = os.path.join(sprint_folder, filename)
                with open(file_path, 'w') as f:
                    f.write(content)
                logger.info(f"Saved {filename} to {file_path}")
        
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
    Create a comprehensive Product Requirements Document (PRD) for a 3D Flying Game in JSON format.
    The document should include all the following sections:
    
    1. Language: English
    2. Programming Language: HTML, CSS, JavaScript with Three.js
    3. Original Requirements: 
        - Player controls an aircraft in 3D environment
        - Environment includes skyscrapers and obstacles
        - Collision detection with obstacles
        - Scoring based on flight time and distance
        - User interface with start, pause, restart
        - Optimized for performance
        - Basic animations for aircraft and obstacles
        - Simple controls (arrow keys)
    4. Project Name: "Sky Voyager"
    5. Product Goals: 
        - Create an immersive 3D flying experience
        - Provide smooth performance
        - Easy to learn, challenging to master
    6. User Stories: 
        - As a player, I want to control an aircraft with simple controls
        - As a player, I want to see my score based on flight performance
        - As a player, I want to navigate through obstacles
        - As a player, I want to be able to pause and restart the game
    7. Competitive Quadrant Chart: Browser-based 3D flying game
    8. Requirement Analysis: 
        - Three.js for 3D rendering
        - Physics for collision detection
        - Performance optimization techniques
    9. Requirement Pool: 
        - ['P0'] Core 3D rendering and controls
        - ['P1'] Obstacle generation and collision
        - ['P1'] Scoring system
        - ['P2'] UI and game states
    10. UI Design draft: 
        - Main game view (3D canvas)
        - Score display
        - Game controls (start, pause, restart)
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "WriteRequirements"

    async def run(self, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE
        logger.info(f"Agent {self.name} is defining requirements.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            prd = json.loads(cleaned_rsp)
            
            requirements_filename = os.path.join(experiment_folder, "prd.json")
            with open(requirements_filename, 'w') as f:
                json.dump(prd, f, indent=2)
            logger.info(f"Agent {self.name} saved requirements to {requirements_filename}")
            
            requirements_txt_filename = os.path.join(experiment_folder, "requirements.txt")
            with open(requirements_txt_filename, 'w') as f:
                f.write(json.dumps(prd, indent=2))
            
            return prd, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse PRD JSON: {e}\nResponse was: {cleaned_rsp}")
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
    1. architecture_description: Text description focusing on Three.js implementation
    2. class_diagram: Mermaid.js syntax for:
        - 3D scene management
        - Aircraft controls
        - Obstacle generation
        - Collision detection
    3. data_flow: Description of data flow between components
    4. ui_design: Description of 3D UI elements and HUD
    5. state_management: How game states are handled (playing, paused, game over)
    6. performance_considerations: Optimization strategies for Three.js
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    Focus specifically on aspects related to: {sprint_focus}
    """

    name: str = "DesignSystem"

    async def run(self, prd: dict, sprint_focus: str, experiment_folder: str):
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            sprint_focus=sprint_focus,
            project_name=prd.get('Project Name', 'Sky Voyager') if isinstance(prd, dict) else 'Sky Voyager'
        )
        logger.info(f"Agent {self.name} is designing the system for sprint focus: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            design = json.loads(cleaned_rsp)
            
            design_filename = os.path.join(experiment_folder, "design.json")
            with open(design_filename, 'w') as f:
                json.dump(design, f, indent=2)
            logger.info(f"Agent {self.name} saved design to {design_filename}")
            
            if 'architecture_description' in design:
                arch_filename = os.path.join(experiment_folder, "architecture.txt")
                with open(arch_filename, 'w') as f:
                    f.write(design['architecture_description'])
            
            return design, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse design JSON: {e}\nResponse was: {cleaned_rsp}")
            design_filename = os.path.join(experiment_folder, "design.txt")
            with open(design_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens

class Developer(Action):
    PROMPT_TEMPLATE: str = """
    Implement or modify {project_name} focused on: {sprint_focus} using Three.js
    
    Sprint design details:
    {design}
    
    Current code state:
    {code_context}
    
    IMPORTANT: 
    - Use Three.js for 3D rendering
    - Implement performance optimizations
    - Only modify what's needed for this sprint's focus ({sprint_focus})
    - Target files: {target_files}
    
    Return ONLY the files you've modified in the following format:
    ```html
    <!-- index.html -->
    <your_modified_html_code_here>
    ```
    
    ```css
    /* style.css */
    <your_modified_css_code_here>
    ```
    
    ```javascript
    // script.js or app.js
    <your_modified_javascript_code_here>
    ```
    
    If you don't modify a file, DON'T include it.
    """

    name: str = "ImplementSystem"

    async def run(self, design: dict, sprint_focus: str, target_files: list, 
                 sprint_manager: SprintManager, experiment_folder: str):
        code_context = sprint_manager.get_relevant_context(target_files)
        code_context_str = "\n\n".join([
            f"--- {filename} ---\n{content}" 
            for filename, content in code_context.items()
        ])
        
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            design=design_str,
            sprint_focus=sprint_focus,
            code_context=code_context_str,
            target_files=", ".join(target_files),
            project_name=design.get('Project Name', 'Sky Voyager') if isinstance(design, dict) else 'Sky Voyager'
        )
        logger.info(f"Agent {self.name} is implementing system for sprint focus: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        
        updated_files = self.parse_code(rsp)
        sprint_manager.save_files(experiment_folder, updated_files)
            
        return rsp, input_tokens, output_tokens, updated_files

    @staticmethod
    def parse_code(rsp):
        html_pattern = r"```html(.*?)```"
        css_pattern = r"```css(.*?)```"
        js_pattern = r"```javascript(.*?)```"

        html_match = re.search(html_pattern, rsp, re.DOTALL)
        css_match = re.search(css_pattern, rsp, re.DOTALL)
        js_match = re.search(js_pattern, rsp, re.DOTALL)

        updated_files = {}
        
        if html_match:
            updated_files["index.html"] = html_match.group(1).strip()
        if css_match:
            updated_files["style.css"] = css_match.group(1).strip()
        if js_match:
            # Determine if this should be script.js or app.js based on context
            js_content = js_match.group(1).strip()
            if "THREE." in js_content or "three.js" in js_content.lower():
                updated_files["app.js"] = js_content
            else:
                updated_files["script.js"] = js_content
            
        return updated_files


class Tester(Action):
    PROMPT_TEMPLATE: str = """
    Test {project_name} focusing on: {sprint_focus}
    
    Based on the Product Requirements Document:
    {prd}
    
    And the current design:
    {design}
    
    Specifically test these 3D game features:
    {sprint_features}
    
    Test only the relevant parts from these files:
    {file_summary}
    
    Return a comprehensive test report in JSON format with these sections:
    1. tests_performed: List of tests including:
        - 3D rendering performance
        - Aircraft controls responsiveness
        - Collision detection accuracy
        - Scoring system correctness
    2. results: Pass/fail status for each test
    3. issues_found: Any performance or gameplay issues
    4. recommendations: Suggestions for improvement
    5. prd_compliance: Assessment against 3D game requirements
    
    Return ONLY the JSON content without any Markdown code block syntax (do not include ```json or ```).
    """

    name: str = "TestSystem"

    async def run(self, prd: dict, design: dict, sprint_focus: str, sprint_features: str, 
                 sprint_manager: SprintManager, experiment_folder: str):
        file_summary = "\n".join([
            f"- {filename}: {len(content)} chars" 
            for filename, content in sprint_manager.files.items() 
            if content
        ])
        
        prd_str = json.dumps(prd, indent=2) if isinstance(prd, dict) else prd
        design_str = json.dumps(design, indent=2) if isinstance(design, dict) else design
        
        prompt = self.PROMPT_TEMPLATE.format(
            prd=prd_str,
            design=design_str,
            sprint_focus=sprint_focus,
            sprint_features=sprint_features,
            file_summary=file_summary,
            project_name=prd.get('Project Name', 'Sky Voyager') if isinstance(prd, dict) else 'Sky Voyager'
        )
        logger.info(f"Agent {self.name} is testing the system for: {sprint_focus}")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        cleaned_rsp = re.sub(r'^```json|```$', '', rsp, flags=re.MULTILINE).strip()
        
        try:
            test_results = json.loads(cleaned_rsp)
            
            test_results_filename = os.path.join(experiment_folder, "test_results.json")
            with open(test_results_filename, 'w') as f:
                json.dump(test_results, f, indent=2)
            logger.info(f"Agent {self.name} saved test results to {test_results_filename}")
            
            if 'prd_compliance' in test_results:
                summary_filename = os.path.join(experiment_folder, "test_summary.txt")
                with open(summary_filename, 'w') as f:
                    f.write(f"PRD Compliance: {test_results['prd_compliance']}\n\n")
                    f.write(f"Issues Found: {len(test_results.get('issues_found', []))}\n")
                    f.write(f"Tests Performed: {len(test_results.get('tests_performed', []))}\n")
            
            html_file = os.path.join(experiment_folder, "index.html")
            if os.path.exists(html_file):
                logger.info(f"Game available for testing at: file://{html_file}")

            return test_results, input_tokens, output_tokens
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse test results JSON: {e}\nResponse was: {cleaned_rsp}")
            test_results_filename = os.path.join(experiment_folder, "test_results.txt")
            with open(test_results_filename, 'w') as f:
                f.write(cleaned_rsp)
            return cleaned_rsp, input_tokens, output_tokens


class Deployer(Action):
    name: str = "DeploySystem"

    async def run(self, test_results: dict, experiment_folder: str):
        logger.info(f"Agent {self.name} is deploying the system.")

        test_results_str = json.dumps(test_results, indent=2) if isinstance(test_results, dict) else test_results
        
        deployment_filename = os.path.join(experiment_folder, "deployment_results.txt")
        with open(deployment_filename, "w") as f:
            f.write(test_results_str)
        logger.info(f"Agent {self.name} deployed the system. Results saved to {deployment_filename}")

        return "Deployment completed successfully!", 0, 0


class AgileFlyingGameDeveloper(Role):
    name: str = "AeroDev"
    profile: str = "Agile3DFlyingGameDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([Project_manager, Designer, Developer, Tester, Deployer])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        experiment_folder = os.path.join(BASE_AGILE_FOLDER, f"experiment_{int(time.time())}")
        os.makedirs(experiment_folder, exist_ok=True)
        
        sprint_manager = SprintManager(experiment_folder)

        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0

        # Define sprints for 3D flying game development
        sprints = [
            {
                "name": "Sprint 1", 
                "focus": "Three.js setup and basic aircraft controls",
                "features": "- Three.js scene setup\n- Basic aircraft model\n- Arrow key controls",
                "target_files": ["index.html", "app.js"]
            },
            {
                "name": "Sprint 2", 
                "focus": "Environment and collision detection",
                "features": "- Skyscraper generation\n- Collision detection\n- Basic physics",
                "target_files": ["app.js"]
            },
            {
                "name": "Sprint 3", 
                "focus": "Scoring system and UI",
                "features": "- Flight time scoring\n- Distance tracking\n- Basic UI elements",
                "target_files": ["app.js", "style.css", "index.html"]
            },
            {
                "name": "Sprint 4", 
                "focus": "Polish and optimization",
                "features": "- Performance optimizations\n- Animations\n- Game states",
                "target_files": ["app.js", "style.css"]
            }
        ]

        data = {
            "Sprint": [],
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        # Requirements phase
        start_time = time.time()
        write_req_action = Project_manager()
        requirements, input_tokens, output_tokens = await write_req_action.run(experiment_folder)
        end_time = time.time()
        phase_duration = end_time - start_time
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens
        total_execution_time += phase_duration

        data["Sprint"].append("Initial")
        data["Phase"].append("Requirements")
        data["Input Tokens"].append(input_tokens)
        data["Output Tokens"].append(output_tokens)
        data["Execution Time (s)"].append(phase_duration)

        # Sprint iterations
        for sprint in sprints:
            sprint_folder = os.path.join(experiment_folder, sprint["name"].replace(" ", "_"))
            os.makedirs(sprint_folder, exist_ok=True)
            
            logger.info(f"Starting {sprint['name']}: {sprint['focus']}")

            # Design phase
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

            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Design")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Implementation phase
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
            
            sprint_manager.update_files(sprint_folder)
            
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Implementation")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Testing phase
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

            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Testing")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Deployment phase
            start_time = time.time()
            deploy_action = Deployer()
            deployment_result, input_tokens, output_tokens = await deploy_action.run(test_results, sprint_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration

            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Deployment")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            if sprint["name"] == sprints[-1]["name"]:
                sprint_manager.save_files(experiment_folder)

        # Save metrics
        logger.info(f"Total input tokens used: {total_input_tokens}")
        logger.info(f"Total output tokens generated: {total_output_tokens}")
        logger.info(f"Total execution time: {total_execution_time:.2f} seconds")

        df = pd.DataFrame(data)
        total_row = {
            "Sprint": "Total",
            "Phase": "All Phases",
            "Input Tokens": total_input_tokens,
            "Output Tokens": total_output_tokens,
            "Execution Time (s)": total_execution_time
        }
        df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)

        csv_filename = os.path.join(experiment_folder, "cost.csv")
        df.to_csv(csv_filename, index=False)
        
        token_summary = {
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_execution_time": total_execution_time,
        }
        
        with open(os.path.join(experiment_folder, "token_summary.json"), "w") as f:
            json.dump(token_summary, f, indent=2)

        msg = Message(content="All sprints completed successfully!", role=self.profile, cause_by=type(deploy_action))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop a 3D Flying Game using Three.js with Agile process"):
    start_time = time.time()
    role = AgileFlyingGameDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time:.2f} seconds")
    update_product_cost_csv()


def update_product_cost_csv():
    product_cost_file = os.path.join(BASE_AGILE_FOLDER, "product_cost.csv")
    
    cost_files = []
    for root, dirs, files in os.walk(BASE_AGILE_FOLDER):
        if "cost.csv" in files:
            cost_files.append(os.path.join(root, "cost.csv"))
    
    total_rows = []
    for cost_file in cost_files:
        try:
            df = pd.read_csv(cost_file)
            total_row = df[df['Sprint'] == 'Total'].iloc[-1]
            total_rows.append(total_row)
        except Exception as e:
            logger.error(f"Error processing {cost_file}: {e}")
    
    if total_rows:
        product_cost_df = pd.DataFrame(total_rows)
        product_cost_df['Timestamp'] = pd.to_datetime('now').strftime('%Y-%m-%d %H:%M:%S')
        product_cost_df = product_cost_df[['Timestamp', 'Sprint', 'Phase', 'Input Tokens', 
                                         'Output Tokens', 'Execution Time (s)']]
        product_cost_df.to_csv(product_cost_file, index=False)
        logger.info(f"Updated product cost summary at {product_cost_file}")
    else:
        logger.warning("No cost data found to aggregate")


if __name__ == "__main__":
    fire.Fire(main)