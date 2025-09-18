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

model_name = "gpt-4.1"
SCRIPT_NAME = os.path.splitext(os.path.basename(__file__))[0]
RESULTS_DIR = "my_code/agile/result"
BASE_AGILE_FOLDER = os.path.join(RESULTS_DIR, f"{SCRIPT_NAME}_agile")
os.makedirs(BASE_AGILE_FOLDER, exist_ok=True)

# Initialize tiktoken for token counting
encoding = tiktoken.get_encoding("cl100k_base")  # GPT-4 and GPT-3.5 use this tokenizer

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))

class WriteRequirements(Action):
    PROMPT_TEMPLATE: str = """
    Define requirements for a Finance Management Application:
    - The application should allow users to track income and expenses.
    - Users should be able to categorize transactions (e.g., groceries, utilities, entertainment).
    - The application should provide visualizations (e.g., charts) of financial data.
    - Users should be able to set budgets and receive alerts when they exceed them.
    - The application should support multiple accounts (e.g., savings, checking).
    - The application should generate monthly financial reports.
    - The application should have a user-friendly UI.
    - The application should be implemented using HTML, CSS, and JavaScript.

    Return requirements in a structured format.
    """

    name: str = "WriteRequirements"

    async def run(self, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE
        logger.info(f"Agent {self.name} is defining requirements.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        requirements_filename = os.path.join(experiment_folder, "requirements.txt")
        with open(requirements_filename, "w") as f:
            f.write(rsp)
        logger.info(f"Agent {self.name} saved requirements to {requirements_filename}")

        return rsp, input_tokens, output_tokens


class DesignSystem(Action):
    PROMPT_TEMPLATE: str = """
    Design system architecture for a Finance Management Application based on:
    {requirements}

    Include:
    - High-level architecture (text description).
    - Data flow for transaction tracking, categorization, budget management, and report generation.
    - UI/UX for the application, including dashboards, transaction entry forms, and visualizations.
    - Mechanism to handle multiple accounts and user preferences.

    Return design in a structured format.
    """

    name: str = "DesignSystem"

    async def run(self, requirements: str, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE.format(requirements=requirements)
        logger.info(f"Agent {self.name} is designing the system.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        design_filename = os.path.join(experiment_folder, "system_design.txt")
        with open(design_filename, "w") as f:
            f.write(rsp)
        logger.info(f"Agent {self.name} saved design to {design_filename}")

        return rsp, input_tokens, output_tokens


class ImplementSystem(Action):
    PROMPT_TEMPLATE: str = """
    Implement Finance Management Application based on:
    {design}

    Include:
    - Transaction tracking and categorization logic.
    - Budget management and alert system.
    - Report generation and visualization.
    - User-friendly UI using HTML, CSS, and JavaScript.
    - Support for multiple accounts.

    Return the following files:
    1. `index.html`: The main HTML file for the application.
    2. `style.css`: The CSS file for styling the application.
    3. `script.js`: The JavaScript file for application logic.

    Return the code in the following format:
    ```html
    <!-- index.html -->
    <your_html_code_here>
    ```

    ```css
    /* style.css */
    <your_css_code_here>
    ```

    ```javascript
    // script.js
    <your_javascript_code_here>
    ```
    """

    name: str = "ImplementSystem"

    async def run(self, design: str, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE.format(design=design)
        logger.info(f"Agent {self.name} is implementing the system.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)
        html_code, css_code, js_code = self.parse_code(rsp)

        # Save HTML file
        html_filename = os.path.join(experiment_folder, "index.html")
        with open(html_filename, "w") as f:
            f.write(html_code)
        logger.info(f"Agent {self.name} saved HTML to {html_filename}")

        # Save CSS file
        css_filename = os.path.join(experiment_folder, "style.css")
        with open(css_filename, "w") as f:
            f.write(css_code)
        logger.info(f"Agent {self.name} saved CSS to {css_filename}")

        # Save JavaScript file
        js_filename = os.path.join(experiment_folder, "script.js")
        with open(js_filename, "w") as f:
            f.write(js_code)
        logger.info(f"Agent {self.name} saved JavaScript to {js_filename}")

        return rsp, input_tokens, output_tokens

    @staticmethod
    def parse_code(rsp):
        # Extract HTML, CSS, and JavaScript code from the response
        html_pattern = r"```html(.*?)```"
        css_pattern = r"```css(.*?)```"
        js_pattern = r"```javascript(.*?)```"

        html_match = re.search(html_pattern, rsp, re.DOTALL)
        css_match = re.search(css_pattern, rsp, re.DOTALL)
        js_match = re.search(js_pattern, rsp, re.DOTALL)

        html_code = html_match.group(1).strip() if html_match else ""
        css_code = css_match.group(1).strip() if css_match else ""
        js_code = js_match.group(1).strip() if js_match else ""

        return html_code, css_code, js_code


class TestSystem(Action):
    PROMPT_TEMPLATE: str = """
    Test the following implementation:
    {code_text}

    Ensure:
    - Meets requirements.
    - Free of bugs/errors.
    - Functions as expected in a web browser.

    Return test results.
    """

    name: str = "TestSystem"

    async def run(self, code_text: str, experiment_folder: str):
        prompt = self.PROMPT_TEMPLATE.format(code_text=code_text)
        logger.info(f"Agent {self.name} is testing the system.")

        input_tokens = count_tokens(prompt)
        rsp = await self._aask(prompt)
        output_tokens = count_tokens(rsp)

        test_results_filename = os.path.join(experiment_folder, "test_results.txt")
        with open(test_results_filename, "w") as f:
            f.write("Test Results:\n")

        # Open the application in a web browser for testing
        html_file = os.path.join(experiment_folder, "index.html")
        if os.path.exists(html_file):
            import webbrowser
            webbrowser.open(f"file://{html_file}")
            test_results = "Application opened in web browser for testing."
        else:
            test_results = "Error: HTML file not found."

        with open(test_results_filename, "a") as f:
            f.write(test_results)
        logger.info(f"Agent {self.name} saved test results to {test_results_filename}")

        return test_results, input_tokens, output_tokens


class DeploySystem(Action):
    name: str = "DeploySystem"

    async def run(self, test_results: str, experiment_folder: str):
        logger.info(f"Agent {self.name} is deploying the system.")

        deployment_filename = os.path.join(experiment_folder, "deployment_results.txt")
        with open(deployment_filename, "w") as f:
            f.write(test_results)
        logger.info(f"Agent {self.name} deployed the system. Results saved to {deployment_filename}")

        return "Deployment completed successfully!", 0, 0  # No tokens used in deployment


class AgileFinanceManagementDeveloper(Role):
    name: str = "Alice"
    profile: str = "AgileFinanceManagementDeveloper"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([WriteRequirements, DesignSystem, ImplementSystem, TestSystem, DeploySystem])
        self._set_react_mode(react_mode=RoleReactMode.BY_ORDER.value)

    async def _act(self) -> Message:
        experiment_folder = os.path.join(BASE_AGILE_FOLDER, f"experiment_{int(time.time())}")
        os.makedirs(experiment_folder, exist_ok=True)

        total_input_tokens = 0
        total_output_tokens = 0
        total_execution_time = 0

        # Define sprints
        sprints = [
            {"name": "Sprint 1", "requirements": "Implement basic transaction tracking and categorization."},
            {"name": "Sprint 2", "requirements": "Implement budget management and alert system."},
            {"name": "Sprint 3", "requirements": "Implement report generation and visualization."},
            {"name": "Sprint 4", "requirements": "Implement support for multiple accounts and user-friendly UI."},
        ]

        # Initialize data for CSV
        data = {
            "Sprint": [],
            "Phase": [],
            "Input Tokens": [],
            "Output Tokens": [],
            "Execution Time (s)": []
        }

        for sprint in sprints:
            logger.info(f"Starting {sprint['name']}: {sprint['requirements']}")

            # Phase 1: Requirements Gathering
            start_time = time.time()
            write_req_action = WriteRequirements()
            requirements, input_tokens, output_tokens = await write_req_action.run(experiment_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Requirements phase completed. Requirements:\n{requirements}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Requirements")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 2: System Design
            start_time = time.time()
            design_action = DesignSystem()
            design, input_tokens, output_tokens = await design_action.run(requirements, experiment_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Design phase completed. Design:\n{design}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Design")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 3: Implementation
            start_time = time.time()
            implement_action = ImplementSystem()
            code_text, input_tokens, output_tokens = await implement_action.run(design, experiment_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Implementation phase completed. Code generated.")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Implementation")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 4: Testing
            start_time = time.time()
            test_action = TestSystem()
            test_results, input_tokens, output_tokens = await test_action.run(code_text, experiment_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Testing phase completed. Test results:\n{test_results}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Testing")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            # Phase 5: Deployment
            start_time = time.time()
            deploy_action = DeploySystem()
            deployment_result, input_tokens, output_tokens = await deploy_action.run(test_results, experiment_folder)
            end_time = time.time()
            phase_duration = end_time - start_time
            total_input_tokens += input_tokens
            total_output_tokens += output_tokens
            total_execution_time += phase_duration
            logger.info(f"Deployment phase completed. Result: {deployment_result}")

            # Record data for CSV
            data["Sprint"].append(sprint["name"])
            data["Phase"].append("Deployment")
            data["Input Tokens"].append(input_tokens)
            data["Output Tokens"].append(output_tokens)
            data["Execution Time (s)"].append(phase_duration)

            logger.info(f"{sprint['name']} completed.")

        logger.info(f"Total input tokens used: {total_input_tokens}")
        logger.info(f"Total output tokens generated: {total_output_tokens}")
        logger.info(f"Total execution time: {total_execution_time} seconds")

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

        msg = Message(content="All sprints completed successfully!", role=self.profile, cause_by=type(deploy_action))
        self.rc.memory.add(msg)

        return msg


def main(msg="Develop a Finance Management Application using the Agile process"):
    start_time = time.time()
    role = AgileFinanceManagementDeveloper()
    logger.info(msg)
    result = asyncio.run(role.run(msg))
    end_time = time.time()
    logger.info(result)
    logger.info(f"Total execution time: {end_time - start_time} seconds")


if __name__ == "__main__":
    fire.Fire(main)