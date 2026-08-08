import json
import uuid
from agent.models import AgentRequest
from agent.runtime import AgentRuntime

def main():
    # 1. Instantiate the main runtime (the "manager")
    runtime = AgentRuntime()

    print("==================================================")
    print(" Python Agent Toolcalling - Interactive Test")
    print("==================================================")
    print("Try asking about the weather in London or New York,")
    print("asking for an exchange rate, or doing some math!")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("You: ")
        except (KeyboardInterrupt, EOFError):
            break
            
        if user_input.strip().lower() in ['exit', 'quit']:
            break
            
        if not user_input.strip():
            continue

        # 2. Create the request
        request = AgentRequest(
            request_id=f"req-{uuid.uuid4().hex[:6]}",
            user_message=user_input
        )

        # 3. Handle the request
        response = runtime.handle(request)

        # 4. View the result and the structured execution trace
        print(f"\n[AgentResponse]")
        print(f"Success: {response.success}")
        print(f"Message: {response.message}")
        print("\n[Execution Trace]")
        print(json.dumps(response.trace.model_dump(), indent=2))
        print("-" * 50 + "\n")

if __name__ == "__main__":
    main()
