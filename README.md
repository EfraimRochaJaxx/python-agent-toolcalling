# Python Agent Toolcalling

A deterministic Python agent runtime demonstrating tool calling architecture, structured inputs/outputs, validation, execution, error handling, and testing.

## Problem

Agentic systems need a reliable boundary between model-generated tool calls and actual software execution. Often, LLMs output invalid JSON, hallucinate tool names, or provide arguments of the wrong type. 

This project demonstrates how to build a robust, deterministic execution layer that safely handles these edge cases without crashing, and produces structured traces for every action.

## Architecture

```mermaid
graph TD
    A[User Request] --> B[Agent Router]
    B --> C[Tool Selection]
    C --> D[Argument Validation]
    D --> E[Tool Execution]
    E --> F[Result Validation]
    F --> G[Execution Trace]
    G --> H[Agent Response]
```

## Example

**User:**
"Calculate 10 multiplied by 5."

**Structured Tool Call:**
```json
{
    "tool_name": "calculate",
    "arguments": {
        "operation": "multiply",
        "a": 10,
        "b": 5
    }
}
```

**Execution Result:**
```json
{
    "result": 50
}
```
## Quick Start (Installation)

To run this project locally, clone the repository and install the dependencies (we recommend using a virtual environment):

```bash
python -m venv .venv

# On Windows:
.\.venv\Scripts\activate
# On Linux/Mac:
source .venv/bin/activate

pip install -e .
```

## How to Run and Alter Inputs

To use this project, you just need a standard Python script that sends a message to the **`AgentRuntime`**. 

Think of the `AgentRuntime` as the "manager" of the process. You hand it a simple text message (like *"What's the weather?"*), and it automatically:
1. Decides which tool to use (Routing).
2. Checks if the data is correct (Validation).
3. Runs the tool (Execution).
4. Hands you back the final result and a log of what happened (the Trace).

Here is a simple example showing exactly how you start the manager and give it an input to process (you can find this in `run.py`):

```python
import json
import uuid
from agent.models import AgentRequest
from agent.runtime import AgentRuntime

def main():
    # 1. Instantiate the main runtime (the "manager")
    runtime = AgentRuntime()

    print("Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")
        if user_input.strip().lower() == 'exit':
            break
            
        # 2. Create the request (this is where you alter the inputs!)
        request = AgentRequest(
            request_id=f"req-{uuid.uuid4().hex[:6]}",
            user_message=user_input
        )

        # 3. Handle the request
        response = runtime.handle(request)

        # 4. View the result and the structured execution trace
        print(f"\nSuccess: {response.success}")
        print(f"Message: {response.message}")
        print(json.dumps(response.trace.model_dump(), indent=2))
        print("-" * 50 + "\n")

if __name__ == "__main__":
    main()
```

If you want to test how the runtime handles invalid data or different tools, simply run `python run.py` and interact with the terminal! 

### Supported Test Commands

**Note: The deterministic router currently supports a limited set of explicitly defined patterns.**

Because this project uses a simplified, deterministic string-matching router (instead of a real LLM), it expects specific keywords to trigger the tools. Try these exact phrases in your terminal:

- **Calculator**: `"Calculate 10 + 5"`, `"Multiply 10 and 5"`, `"Divide 20 by 4"`
- **Weather**: `"What's the weather in London?"`, `"Weather in New York in fahrenheit"`
- **Exchange Rate**: `"What is the exchange rate from USD to BRL?"`, `"EUR to USD"`

## Design Principles

- **Deterministic execution**: The runtime is entirely deterministic. The same input produces the same deterministic execution result.
- **Strict validation before execution**: Tools are never executed with malformed data.
- **Structured errors**: Errors are caught and returned as structured data, never crashing the main runtime.
- **Isolated tools**: Tools are registered via a ToolRegistry and executed via a ToolExecutor.
- **Registry-based architecture**: Prevents duplicate tools and ensures tools are safely retrieved.
- **Execution tracing**: Every step is logged in a structured `ExecutionTrace` object.
- **Separation of routing and execution**: The "brain" (Router) is completely decoupled from the "hands" (Executor).

## Why No LLM?

This project intentionally does NOT depend on an external LLM (like OpenAI or Anthropic).

The `AgentRouter` represents the integration boundary where a real model with native tool calling could later be plugged in. By mocking the LLM's routing behavior deterministically, we can test the *actual execution mechanics* reliably.

This makes the core runtime deterministic, extremely fast to test, and easy to understand.

## Limitations

- **Deterministic routing**: The router uses simple string matching rather than semantic understanding.
- **Limited parsing**: Natural language parsing for numbers is intentionally basic. For example, if you ask `"calculate 10 + 57 * 156"`, the simple router will only extract the first two numbers (`10` and `57`) and perform a single operation, ignoring the rest. A real LLM would understand the expression and could perform **Tool Chaining** (breaking it down into multiple separate `calculate` tool calls) to solve the math correctly.
- **Mock tools**: Tools like `get_weather` and `get_exchange_rate` return static mock data and do not hit live APIs.
- **No semantic reasoning**: There is no actual AI reasoning happening; it's a structural demonstration of how the execution layer works *beneath* the AI.

## Relationship to Agent Evaluation Lab

**Agent Evaluation Lab** asks: "Did the agent behave correctly?"
**Python Agent Toolcalling** asks: "How does the agent safely execute tools?"

The execution traces generated by this project's runtime conceptually serve as the *inputs* to an evaluation system like Agent Evaluation Lab. A trace contains exactly what tools were chosen, what inputs were generated, and what errors occurred, which an evaluator can then grade.

## Future Extensions

While this is a minimal demonstration, a production system would extend this architecture with:
- Real LLM tool calling integration (e.g., A production LLM with native tool-calling support)
- Streaming support for tool execution progress
- Retries for transient tool failures
- Timeouts for long-running tools
- Sandboxed execution (e.g., Docker, WebAssembly)
- Persistent traces in a database
- OpenTelemetry integration
- Real external APIs
- Multi-step tool chains and agent trajectories
