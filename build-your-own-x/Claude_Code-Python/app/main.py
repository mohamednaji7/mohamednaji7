import argparse
import os
import sys
import json

from openai import OpenAI

# CodeCrafters sets OPENROUTER_API_KEY and OPENROUTER_BASE_URL when it runs your tests.
# To run your program locally, set OPENROUTER_API_KEY to your own OpenRouter key.
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

# CodeCrafters sets OPENROUTER_MODEL to anthropic/claude-haiku-4.5 when it runs your tests. Locally, you can set it to any model.
MODEL = os.getenv("OPENROUTER_MODEL", default="anthropic/claude-haiku-4.5")

def read_file(file_path):
    with open(file_path) as f:
        content = f.read()
        print(content)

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
]
tool_call_functinos = {
    'read_file': read_file
}

fn_tools_by_name = {}
for tool in TOOLS:
    if tool['type'] == 'function': 
        fn_tools_by_name[tool['function']['name']] = tool

def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. CodeCrafters sets it when you run `codecrafters test` or `codecrafters submit`. To run your program directly, set it to your own OpenRouter key.")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    chat = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": args.p}],
        tools=[fn_tools_by_name['read_file']]
    )

    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    tool_calls = chat.choices[0].message.tool_calls
    if not tool_calls:
        print(chat.choices[0].message.content)
    else:
        for tool_call in tool_calls:
            name=tool_call.function.name
            # print(name)
            if name in fn_tools_by_name:
                fn_args = json.loads(tool_call.function.arguments)
                # print(fn_args)
                tool_call_functinos[name](**fn_args)
                

if __name__ == "__main__":
    main()
