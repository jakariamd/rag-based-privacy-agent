import requests
import json
import time
import os

# Configuration
API_URL = "http://localhost:6000/classify"
TEST_FILE = os.path.join(os.path.dirname(__file__), "data", "test_examples.json")
RESULT_FILE = os.path.join(os.path.dirname(__file__), "data", "test_results.json")

def load_test_examples(filepath):
    with open(filepath, "r") as f:
        data = json.load(f)
    return data["test_examples"]

def save_results(results, filepath):
    with open(filepath, "w") as f:
        json.dump(results, f, indent=2)

def test_intent_classification(api_url, test_examples):
    correct = 0
    total = len(test_examples)
    times = []
    results = []

    for example in test_examples:
        user_input = example.get("user_input", "")
        expected_intent = example["intent"]
        payload = {"user_input": user_input}

        start = time.time()
        try:
            response = requests.post(api_url, json=payload, timeout=10)
            elapsed = time.time() - start
            times.append(elapsed)
            if response.status_code == 200:
                result = response.json()
                predicted = result.get("intent")
                # If predicted is a list/tuple, extract the first element
                if isinstance(predicted, (list, tuple)):
                    predicted_intent = predicted[0]
                else:
                    predicted_intent = predicted
                is_correct = predicted_intent == expected_intent
                if is_correct:
                    correct += 1
                results.append({
                    "user_input": user_input,
                    "expected": expected_intent,
                    "predicted": predicted,
                    "correct": is_correct,
                    "time": elapsed
                })
            else:
                results.append({
                    "user_input": user_input,
                    "expected": expected_intent,
                    "predicted": None,
                    "correct": False,
                    "time": elapsed,
                    "error": f"HTTP {response.status_code}"
                })
        except Exception as e:
            times.append(time.time() - start)
            results.append({
                "user_input": user_input,
                "expected": expected_intent,
                "predicted": None,
                "correct": False,
                "time": times[-1],
                "error": str(e)
            })

    accuracy = correct / total if total > 0 else 0
    avg_time = sum(times) / len(times) if times else 0
    summary = {
        "total_examples": total,
        "correct_predictions": correct,
        "accuracy": accuracy,
        "average_response_time": avg_time,
        "results": results
    }
    print(f"Total examples: {total}")
    print(f"Correct predictions: {correct}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Average response time: {avg_time:.3f} seconds")
    print("\nDetailed Results:")
    for r in results:
        print(f"- Input: {r['user_input']}\n  Expected: {r['expected']}\n  Predicted: {r['predicted']}\n  Correct: {r['correct']}\n  Time: {r['time']:.3f}s")
        if "error" in r:
            print(f"  Error: {r['error']}")
    save_results(summary, RESULT_FILE)
    print(f"\nTest results saved to {RESULT_FILE}")
    return results

if __name__ == "__main__":
    test_examples = load_test_examples(TEST_FILE)
    test_intent_classification(API_URL, test_examples)