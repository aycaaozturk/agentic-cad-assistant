
"""Entry point for the CAD-Agent prototype."""

from src.agent import run_agent


def main():

    print("=" * 50)
    print("AI CAD AGENT")
    print("=" * 50)

    # Get natural language input
    prompt = input("\nDescribe your CAD part:\n> ")

    try:

        result = run_agent(prompt)

        if result["status"] == "missing_requirements":

            print("\nMissing design requirements:")

            for field in result["missing"]:
                print(f"- {field}")

            return

        # Display validation results
        print("\nValidation results:")

        for name, passed in result["validation"]["checks"].items():

            status = "PASS" if passed else "FAIL"

            print(f"{name}: {status}")

        print("\nOverall result:", result["status"])

        print(f"CAD file: {result['model_path']}")

    except Exception as error:

        print(f"\nError: {error}")


if __name__ == "__main__":
    main()
