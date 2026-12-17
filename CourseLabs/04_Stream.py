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

def chat_stream(messages:list, temperature=1.0) -> str:
    #Make a request
    
    stream = client.chat.completions.create(
        model=model,
        max_tokens=1000,
        messages=messages,
        temperature=temperature,
        stream = True
    )

    response = ""
    for chunk in stream:
        text = chunk.choices[0].delta.content or ""
        print(text,end="")
        response += text

    return response


messages=[]
add_user_message(messages,"Explain the history of mathematics in 4 detailed paragraphs.")
answer = chat_stream(messages)
print(answer)
