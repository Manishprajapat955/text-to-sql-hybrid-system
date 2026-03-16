from transformers import pipeline

# Load trained model
classifier = pipeline('text-classification', model='models/intent_classifier')

# Test questions
test_questions = [
    "Show all employees",
    "How many students passed?",
    "List orders placed after 2024",
    "Show total sales by department",
    "Get customer orders with product details"
]

print("Testing BERT Intent Classifier...")
print("-" * 50)
for question in test_questions:
    result = classifier(question)[0]
    print(f"Question : {question}")
    print(f"Predicted: {result['label']}  (confidence: {round(result['score']*100, 2)}%)")
    print("-" * 50)
