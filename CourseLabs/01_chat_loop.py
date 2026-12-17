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

def chat(messages:list) -> str:
    #Make a request
    message = client.chat.completions.create(
        model=model,
        max_tokens=1000,
        messages=messages
    )

    response = message.choices[0].message.content
    return response

#make a strating list of messages
messages=[]
add_user_message(messages,"define quantum computing in one sentence.")
#print(messages)

answer=chat(messages)
print(answer)

add_assistant_message(messages,answer)
print(messages)

add_user_message(messages,"write another sentence")

answer =chat(messages)
print(answer)
