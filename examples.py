"""
Example usage of the LangGraph Research to PDF Pipeline

This script demonstrates different ways to use the research pipeline.
"""

from agent_graph import run_research_pipeline


def example_1_basic():
    """Basic usage - single topic research"""
    print("Example 1: Basic Usage")
    print("-" * 60)
    
    topic = "The Future of Renewable Energy"
    result = run_research_pipeline(topic)
    
    print(f"\n✓ Research completed")
    print(f"✓ PDF generated: {result['pdf_path']}\n")


def example_2_multiple_topics():
    """Research multiple topics sequentially"""
    print("\nExample 2: Multiple Topics")
    print("-" * 60)
    
    topics = [
        "Impact of AI on Education",
        "Blockchain Technology in Supply Chain",
        "Mental Health in Remote Work"
    ]
    
    for i, topic in enumerate(topics, 1):
        print(f"\nProcessing topic {i}/{len(topics)}: {topic}")
        result = run_research_pipeline(topic)
        print(f"✓ PDF saved: {result['pdf_path']}")


def example_3_custom_analysis():
    """Get research data for custom analysis"""
    print("\nExample 3: Custom Analysis")
    print("-" * 60)
    
    topic = "Climate Change Solutions"
    result = run_research_pipeline(topic)
    
    # Access intermediate results
    print("\n--- Search Results Summary ---")
    print(result['search_results'][:300] + "...\n")
    
    print("--- Report Preview ---")
    print(result['formatted_report'][:300] + "...\n")
    
    print(f"✓ Full PDF available at: {result['pdf_path']}")


def example_4_technical_topics():
    """Research technical/scientific topics"""
    print("\nExample 4: Technical Research")
    print("-" * 60)
    
    topics = [
        "Quantum Computing Applications in Drug Discovery",
        "CRISPR Gene Editing Recent Advances",
        "Neural Networks vs Traditional Machine Learning"
    ]
    
    for topic in topics:
        print(f"\nResearching: {topic}")
        result = run_research_pipeline(topic)
        print(f"✓ Completed: {result['pdf_path']}")


def interactive_mode():
    """Interactive mode - user enters topics"""
    print("\nInteractive Mode")
    print("-" * 60)
    print("Enter topics to research (type 'quit' to exit)\n")
    
    while True:
        topic = input("Enter a topic: ").strip()
        
        if topic.lower() in ['quit', 'exit', 'q']:
            print("\nExiting interactive mode. Goodbye!")
            break
        
        if not topic:
            print("Please enter a valid topic.\n")
            continue
        
        try:
            result = run_research_pipeline(topic)
            print(f"\n✓ Success! PDF saved to: {result['pdf_path']}\n")
        except Exception as e:
            print(f"\n✗ Error: {e}\n")


if __name__ == "__main__":
    print("=" * 60)
    print("LangGraph Research Pipeline - Examples")
    print("=" * 60)
    
    # Choose which example to run
    print("\nAvailable examples:")
    print("1. Basic single topic research")
    print("2. Multiple topics batch processing")
    print("3. Custom analysis with intermediate results")
    print("4. Technical/scientific topics")
    print("5. Interactive mode")
    print("6. Run all examples")
    
    choice = input("\nSelect an example (1-6): ").strip()
    
    examples = {
        '1': example_1_basic,
        '2': example_2_multiple_topics,
        '3': example_3_custom_analysis,
        '4': example_4_technical_topics,
        '5': interactive_mode,
    }
    
    if choice == '6':
        # Run all non-interactive examples
        example_1_basic()
        example_2_multiple_topics()
        example_3_custom_analysis()
        example_4_technical_topics()
    elif choice in examples:
        examples[choice]()
    else:
        print("Invalid choice. Running basic example...")
        example_1_basic()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
