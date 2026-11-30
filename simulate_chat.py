import argparse
import logging

from agent import process_message, customer_sessions


# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


def parse_arguments():
    """Parse command-line arguments for the chat simulator."""

    parser = argparse.ArgumentParser(
        description="Interactive terminal simulator for the E-Commerce AI Agent."
    )

    parser.add_argument(
        "--customer",
        default="simulator-customer-001",
        help="Customer ID used to maintain an independent chat session."
    )

    return parser.parse_args()


def print_header(customer_name):
    """Display the simulator welcome screen."""

    print("\n" + "=" * 60)
    print("             E-COMMERCE AI AGENT")
    print("                  CHAT SIMULATOR")
    print("=" * 60)
    print(f"Customer ID: {customer_name}")
    print("-" * 60)
    print("Available commands:")
    print("  /help   - Show available commands")
    print("  /clear  - Clear the current conversation history")
    print("  /exit   - End the chat session")
    print("=" * 60)


def print_help():
    """Display available chat commands."""

    print("\nAvailable commands:")
    print("  /help   - Display this help message")
    print("  /clear  - Start a fresh conversation")
    print("  /exit   - Exit the simulator")


def main():
    """Run an interactive terminal session with the AI agent."""

    args = parse_arguments()
    customer_name = args.customer

    print_header(customer_name)

    while True:
        try:
            user_message = input("\nYou: ").strip()

            if not user_message:
                continue

            command = user_message.lower()

            if command == "/exit":
                print("\nChat session ended. Goodbye!")
                break

            if command == "/help":
                print_help()
                continue

            if command == "/clear":
                customer_sessions.pop(customer_name, None)
                print("\nConversation history cleared.")
                continue

            print("\nAgent: ", end="", flush=True)

            response = process_message(
                user_message,
                customer_name
            )

            print(response)

        except KeyboardInterrupt:
            print("\n\nChat session interrupted. Goodbye!")
            break

        except Exception:
            logger.exception("Error processing chat message")
            print("\nSorry, something went wrong. Please try again.")


if __name__ == "__main__":
    main()