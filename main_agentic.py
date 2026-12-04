
"""Entry point for the interactive CAD agent."""

from src.agentic_loop import CADAgent


def main():

    print("=" * 50)
    print("AGENTIC CAD ASSISTANT")
    print("=" * 50)

    print("\nType 'exit' to close the program.")
    print("Type 'reset' to start a new CAD session.")

    # Create one persistent agent session.
    agent = CADAgent()

    while True:

        prompt = input("\nDescribe your request:\n> ").strip()

        if not prompt:
            continue

        # Close the program.
        if prompt.lower() in ("exit", "quit"):

            print("\nCAD session ended.")
            break

        # Start a new session.
        if prompt.lower() == "reset":

            agent = CADAgent()

            print("\nNew CAD session started.")
            continue

        try:

            # Reuse the same agent for every user message.
            result = agent.run(prompt)

            print("\nFinal answer:")
            print(result["answer"])

            print("\nAgent status:", result["status"])

            if result.get("model_path"):
                print("\nCAD file:", result["model_path"])

            if result.get("validation"):
                print("\nValidation:", result["validation"])

            print("\nTool execution sequence:")

            for item in result["history"]:
                print(f"- {item['tool']}")

        except Exception as error:

            print("\nError:", error)
            print("Type 'reset' if the session needs to be restarted.")


if __name__ == "__main__":
    main()
