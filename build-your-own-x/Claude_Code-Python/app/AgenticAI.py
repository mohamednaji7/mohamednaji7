import subprocess

def read_file(file_path):
    with open(file_path) as f:
        content = f.read()
        return content
def write_file(file_path, content):
    with open(file_path, 'w') as f:
        f.write(content)
    return f"Wrote {len(content)} characters to {file_path}"

def bash(command):
    res = subprocess.run(command.split(), capture_output=True, text=True)
    if res.returncode==0:
        return res.stdout
    else:
        return res.stderr
    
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
    },
    {
        'type': 'function',
        'function': {
            'name': 'bash',
            'description': 'Execute a shell command',
            'parameters': {
                'type': 'object',
                'required': ['command'],
                'properties': {
                    'command':{
                        'description': 'The command to execute',
                        'type': 'string'
                    }

                }
            }
        }
    }
]
tool_call_functions = {
    'read_file': read_file,
    'write_file': write_file,
    'bash': bash,
}