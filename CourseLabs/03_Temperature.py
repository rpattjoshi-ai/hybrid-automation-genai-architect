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

def chat(messages:list, temperature=0,json_mode: bool = False) -> str:
    #Make a request
    
    
    params={
            "model":model,
            "max_tokens":1000,
            "messages":messages,
            "temperature":temperature
             }
    if json_mode:
        params["response_format"] = {"type": "json_object"}
    message = client.chat.completions.create(**params)
    response = message.choices[0].message.content
    return response

messages=[]
add_user_message(messages,"generate a very short event bridge rule.Output valid JSON only.")
#add_assistant_message(messages,"```json") -- not needed coz groq uses response_format
answer=chat(messages,json_mode=True)
print(answer)
###


#add_user_message(messages,"Write a one liner movie idea.")
#answer = chat(messages, temperature=0)
#print(answer)