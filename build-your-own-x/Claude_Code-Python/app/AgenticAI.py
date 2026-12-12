import subprocess
import re
from pathlib import Path 
import frontmatter 
import os 

def read_file(file_path):
    with open(file_path) as f:
        content = f.read()
        return content
def write_file(file_path, content):
    with open(file_path, 'w') as f:
        f.write(content)
    return f"Wrote {len(content)} characters to {file_path}"

def bash(command):
    res = subprocess.run(command, shell=True, capture_output=True, text=True)
    stdout = res.stdout.strip()
    stderr = res.stderr.strip()
    output = f"Exit code: {res.returncode}"
    if stdout:
        output += f"\nstdout:\n{stdout}"
    if stderr:
        output += f"\nstderr:\n{stderr}"
    return output


def skills_content_population(content, skill_args=None):
    if skill_args:
        for i, arg in enumerate(skill_args):
            content = content.replace(f"${i}", arg)
            content = content.replace(f"$ARGUMENTS[{i}]", arg)
        content = content.replace("$ARGUMENTS", " ".join(skill_args))

    # replace other args with empty string (None)
    content = re.sub(r'\$\d+', '', content)
    content = re.sub(r'\$ARGUMENTS\[\d+\]', '', content)
    content = content.replace("$ARGUMENTS", "")
    return content




def LSP(lsp_client, operation, filePath, line, character):
    proj_path = os.getcwd()

    URI = f'file://{proj_path}/{filePath}'

    if operation == "goToDefinition":
        method = "textDocument/definition"
        params = {
            "textDocument": { "uri": URI},
            "position": { 'line': line-1, 'character': character-1 }
        }

        resp = lsp_client.request(method, params)

        # Agent handles
        lsp_tool_resp = (
            f"Defined in {Path.from_uri(resp[0]['uri']).relative_to(proj_path)}:"
            f"{resp[0]['range']['start']['line']+1}:"
            f"{resp[0]['range']['start']['character']+1}"
            ""
        )

        return lsp_tool_resp

    return f"{operation} is not implemented yet"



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
    },
    {
        "type": "function",
        "function": {
            "name": "Skill",
            "description": "Load a skill's instructions into the conversation",
            "parameters": {
                "type": "object",
                "required": ["name"],
                "properties": {
                    "name": { "type": "string", "description": "The name of the skill to use" },
                    "args": { "type": "string", "description": "Optional arguments for the skill" }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "LSP",
            "description": "Returns the file, line, and character where a symbol is defined.",
            "parameters": {
                "type": "object",
                "properties": {
                    "operation": {
                    "type": "string",
                    "enum": ["goToDefinition"]
                    },
                    "filePath": {
                    "type": "string",
                    "description": "Absolute path, or a path relative to the agent's current working directory."
                    },
                    "line": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "1-based line number of the symbol."
                    },
                    "character": {
                    "type": "integer",
                    "minimum": 1,
                    "description": "1-based character offset in UTF-16 code units (same as character count for ASCII)."
                    }
                },
                "required": ["operation", "filePath", "line", "character"]
            }
        }
    }
]


def skills_disclosure(prompt, agent_skills):
    # skills disclosure
    # skill line must starts with /
    #  an edge case if the first /{sn} is not in the skills 
    user_content = ""
    prompt_lines = prompt.split("\n")
    skill_line = prompt_lines[0]
    skill_parts = skill_line.split()
    args_idx = -1
    for i, part in enumerate(skill_parts) :
        if part.startswith("/"):
            sn = part[1: ]
            if sn in agent_skills:
                skill = agent_skills[sn]
                skill_dir = f".claude/skills/{sn}"
#                 user_content += f"""Skill: {sn}
# Base directory for this skill: {skill_dir}
# Your tools run from the project root, so prefix every relative path in this skill with the base directory.
# For example, `scripts/foo.sh` becomes `{skill_dir}/scripts/foo.sh`.

# {skill.content}
# """
                user_content += f"""Your tools run from the project root, so prefix any relative path in the following instructions with {skill_dir}.

{skill.content}

"""
            else:
                args_idx = i
                break
        else:
            args_idx = i 
            break

    # either there an arguments or not
    # args_idx is not 0, could be -1 (edge case), or -1 if no args at all 
    skill_args = None
    if args_idx > 0:
        skill_args = skill_parts[args_idx: ]
    user_content = skills_content_population(user_content, skill_args)


    # concatenate the prompt body
    prompt_body = "\n".join(prompt_lines[1:]) if len(prompt_lines) > 1 else ""
    user_content += "\n"
    user_content += prompt_body

    return user_content

tool_call_functions = {
    'read_file': read_file,
    'write_file': write_file,
    'bash': bash,
    'LSP': LSP,
}