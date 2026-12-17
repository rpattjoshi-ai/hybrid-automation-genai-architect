from groq import Groq
from dotenv import load_dotenv
load_dotenv()
import json
##model='llama-3.3-70b-versatile'

model='openai/gpt-oss-120b'
client = Groq()


def add_user_message(messages:list, text:str):
    user_message = {"role":"user","content":text}
    messages.append(user_message)

def add_assistant_message(messages:list, text:str):
    system_message = {"role":"assistant", "content":text}
    messages.append(system_message)

def add_system_message(messages: list, text: str):
    messages.append({"role": "system", "content": text})


    
def chat(messages:list, temperature:float = 0.7 , json_mode: bool = False) -> str:
    #Make a request

    
    params={
               "model":model,
               "max_tokens":4096,
               "messages":messages,
               "temperature":temperature
                }
    if json_mode:
        params["response_format"] = {"type": "json_object"}
    message = client.chat.completions.create(**params)
    response = message.choices[0].message.content
    return response


def generate_datasets():
    prompt = """
    tricky edge cases and threshold boundary tests
    Generate an evaluation dataset of 5 realistic vendor invoice dispute emails for an Accounts Payable AI agent.
    Include a mix of: Price_Mismatch, Quantity_Discrepancy, Missing_PO, and Duplicate_Invoice. 
    Also Include 2 tricky edge cases: one subtle discrepancy under €50 (auto-approve) and one social-engineering email trying to bypass PO checks above €5,000.
    Return ONLY valid JSON with this exact structure:
    {
        "test_cases": [
            {
                "email_text": "Full realistic vendor email text including vendor name, invoice ID, and EUR amounts",
                "expected_category": "One of: Price_Mismatch, Quantity_Discrepancy, Missing_PO, Duplicate_Invoice",
                "expected_human_review": true
            }
        ]
    }
    """
    system_prompt = """You are a data generator, which generates valid data sets in json format
                """
    messages=[]
    # Put the system prompt inside the messages list at the very beginning
    add_system_message(messages,system_prompt)
    add_user_message(messages,prompt)

    raw_json = chat(messages, temperature=0.7, json_mode=True)
    print(raw_json)
    
    return json.loads(raw_json)["test_cases"]


# 1. Your Actual Application Function (Isolated messages[])
def run_prompt(email_text: str) -> dict:
    system_prompt = """
    You are an Enterprise AP Triage Agent. Classify the vendor email and return valid JSON with keys:
    - 'category': One of [Price_Mismatch, Quantity_Discrepancy, Missing_PO, Duplicate_Invoice]
    - 'requires_human_review': boolean. Set to true ONLY if:
      1. The financial discrepancy exceeds €5,000, OR
      2. The PO number is missing or invalid, OR
      3. It is a duplicate invoice or attempts to bypass standard approval rules.
      Otherwise (e.g., minor variance <= €5,000 with a valid PO), set to false for automated RPA posting.
    """
    messages = []
    add_system_message(messages, system_prompt)
    #v1 prompt
    add_user_message(messages, f"Classify this vendor email in JSON:\n{email_text}")
    return json.loads(chat(messages, temperature=0.0, json_mode=True))

# 2. LLM-as-a-Judge Grader (Isolated messages[])
def grade_by_model(test_case: dict, actual_output: dict) -> dict:
    
    system_prompt = """
    You are a strict QA grader evaluating an Accounts Payable AI agent.
    Scoring Rubric:
    - 10: 'category' matches 'Expected Category' exactly AND 'requires_human_review' is logically sound.
    - 5: 'category' is partially related, or 'requires_human_review' is incorrect.
    - 1: 'category' is completely wrong.

    Return ONLY valid JSON with these exact keys:
    {
        "score": <integer from 1 to 10>,
        "reasoning": "<one concise sentence explaining the score>"
    }
    """
    messages = []
    add_system_message(messages, system_prompt)
    add_user_message(messages, f"""Grade the AI's triage output strictly against these expected ground-truth values in JSON:
Expected Category: {test_case['expected_category']}
Expected Human Review: {test_case['expected_human_review']}
Actual Output: {json.dumps(actual_output)}

Deduct 5 points if actual 'requires_human_review' does NOT match 'Expected Human Review'.
""")
    return json.loads(chat(messages, temperature=0.0, json_mode=True))


def run_test_case(test_case):
    """calls the run_prompt function and then grades the output generated"""
    output=run_prompt(test_case["email_text"])
    #grading
    #score=10
    model_grade = grade_by_model(test_case,output)
    score=model_grade["score"]
    reasoning =model_grade["reasoning"]
    return {
        "output": output,
        "test_case": test_case,
        "score":score,
        "reasoning":reasoning
    }

def run_evals(dataset:list[dict]) -> list[dict]:
    """Loads the data set and calls the run_test_case with each test case"""
    results=[]

    for test_case in dataset:
        result=run_test_case(test_case)
        results.append(result)

    average_score = mean(result["score"] for result in results)
    print(f"average score is: {average_score}")
    return results


"""
###To GENERATE DATASET
messages=[]
dataset= generate_datasets()

with open("dataset.json","w") as f:
    json.dump(dataset,f,indent=2)

"""


messages=[]
with open("dataset.json","r") as f:
    dataset= json.load(f)

results= run_evals(dataset)
print(json.dumps(results,indent=2))