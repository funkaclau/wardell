from wardell.application import Wardell


def run_conversation(assistant, conversation):
    print(f"\nWardell — Conversation #{conversation.conversation_id}")
    print("Type 'exit' or 'quit' to return to the menu.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ("exit", "quit"):
            print("\nReturning to menu...\n")
            break

        if not user_input:
            continue

        try:
            answer = assistant.ask(conversation, user_input)
            print(f"\nWardell: {answer}\n")

        except Exception as error:
            print(f"\nError: {error}\n")


def main():
    assistant = Wardell()

    while True:
        print("\n========== WARDELL ==========")
        print("1. Start a new conversation")
        print("2. Continue an existing conversation")
        print("3. Exit")
        print("=============================")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            conversation = assistant.new_conversation()
            run_conversation(assistant, conversation)

        elif choice == "2":
            conversations = assistant.list_conversations()

            if not conversations:
                print("\nNo saved conversations found.\n")
                continue

            print("\nSaved conversations:")

            for item in conversations:
                preview = item["first_message"] or "(empty conversation)"

                if len(preview) > 60:
                    preview = preview[:57] + "..."

                print(
                    f"\n#{item['id']} | {item['created_at']}"
                    f"\n  {preview}"
                )

            conversation_id = input(
                "\nEnter conversation ID (or 'cancel'): "
            ).strip()

            if conversation_id.lower() == "cancel":
                continue

            try:
                conversation_id = int(conversation_id)
            except ValueError:
                print("\nInvalid conversation ID.\n")
                continue

            try:
                conversation = assistant.get_conversation(
                    conversation_id
                )
                run_conversation(assistant, conversation)

            except ValueError as error:
                print(f"\n{error}\n")

        elif choice == "3":
            print("\nWardell shutting down. Goodbye!")
            break

        else:
            print("\nInvalid option. Try again.")


if __name__ == "__main__":
    main()  