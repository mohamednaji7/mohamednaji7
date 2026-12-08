import argparse
import os
import sys
import json

from openai import OpenAI
from .utils import Logger 

logger = Logger()
# CodeCrafters sets OPENROUTER_API_KEY and OPENROUTER_BASE_URL when it runs your tests.
# To run your program locally, set OPENROUTER_API_KEY to your own OpenRouter key.
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

# CodeCrafters sets OPENROUTER_MODEL to anthropic/claude-haiku-4.5 when it runs your tests. Locally, you can set it to any model.
MODEL = os.getenv("OPENROUTER_MODEL", default="anthropic/claude-haiku-4.5")

def read_file(file_path):
    with open(file_path) as f:
        content = f.read()
        return content
def write_file(file_path, content):
    with open(file_path, 'w') as f:
        f.write(content)
    return f"Wrote {len(content)} characters to {file_path}"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            'description': 'Read and return the content of a file',
            'parameters': {
                'type': 'object',
                'properties': {
                    'file_path': {
                        'type': 'string',
                        'description': "the path of the file to read"                        
                    }
                },
                'required': ['file_path']
            }
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file",
            "parameters": {
            "type": "object",
            "required": ["file_path", "content"],
            "properties": {
                "file_path": {
                "type": "string",
                "description": "The path of the file to write to"
                },
                "content": {
                "type": "string",
                "description": "The content to write to the file"
                }
            }
            }
        }
    }
]
tool_call_functinos = {
    'read_file': read_file,
    'write_file': write_file,
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. CodeCrafters sets it when you run `codecrafters test` or `codecrafters submit`. To run your program directly, set it to your own OpenRouter key.")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    agent_tools = TOOLS


    agent_tools_by_name = {}
    for tool in agent_tools:
        if tool['type'] == 'function': 
            agent_tools_by_name[tool['function']['name']] = tool

    messages = [{"role": "user", "content": args.p}]

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    logger.debug("Logs from your program will appear here!")
    logger.debug(f"BASE_URL: {BASE_URL}")
    logger.debug(f"API_KEY: {API_KEY[:5]}")
    logger.debug(f"MODEL: {MODEL}")

    while True:
        chat = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=agent_tools
        )

        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")


        message = chat.choices[0].message
        tool_calls = chat.choices[0].message.tool_calls
        messages.append({
            "role": 'assistant',
            'content': message.content,
            'tool_calls': tool_calls
        })
        if not tool_calls:
            print(message.content)
            break
        else:
            logger.debug(f"number of tool_calls: {len(tool_calls)}")
            for tool_call in tool_calls:
                name=tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)
                logger.debug(f'{name}: {fn_args}')
                if name in agent_tools_by_name:
                    if name not in tool_call_functinos:
                        raise NotImplemented("Tool not Implemented")
                    # print()
                    result = tool_call_functinos[name](**fn_args)
                    messages.append({
                        'role': "tool",
                        'content': result or "",
                        'tool_call_id': tool_call.id,
                    })
                else:
                    raise RuntimeError("Unknown tool")
        

                

if __name__ == "__main__":
    main()
