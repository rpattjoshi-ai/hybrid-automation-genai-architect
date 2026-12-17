from groq import Groq
from dotenv import load_dotenv
load_dotenv()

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

    
def chat(messages:list) -> str:
    #Make a request
    
    message = client.chat.completions.create(
        model=model,
        max_tokens=1000,
        messages=messages
    )

    response = message.choices[0].message.content
    return response

messages=[]
system_prompt = """You are a Patient Math Tutor. 
            Do not directly answer a student's question.
            guide them the step by step process to solve.
            """
# Put the system prompt inside the messages list at the very beginning
add_system_message(messages,system_prompt)

add_user_message(messages,"what is 5+2*2 ?")
answer = chat(messages)
print(answer)