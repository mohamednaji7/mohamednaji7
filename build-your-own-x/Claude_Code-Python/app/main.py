import argparse
import os
import sys
import json
from pathlib import Path
import frontmatter
import re

from openai import OpenAI
from .utils import Logger 
from .AgenticAI import TOOLS, tool_call_functions

logger = Logger()
# CodeCrafters sets OPENROUTER_API_KEY and OPENROUTER_BASE_URL when it runs your tests.
# To run your program locally, set OPENROUTER_API_KEY to your own OpenRouter key.
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

# CodeCrafters sets OPENROUTER_MODEL to anthropic/claude-haiku-4.5 when it runs your tests. Locally, you can set it to any model.
MODEL = os.getenv("OPENROUTER_MODEL", default="anthropic/claude-haiku-4.5")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. CodeCrafters sets it when you run `codecrafters test` or `codecrafters submit`. To run your program directly, set it to your own OpenRouter key.")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    # skills 
    agent_skills = {}
    skills_path = Path(".claude/skills")
    for p in skills_path.glob("*/SKILL.md"):
        skill = frontmatter.load(p)
        agent_skills[skill['name']] = skill

    skills_msg = 'You have access to the following skills:\n\n'
    for skill in agent_skills.values():
        skills_msg += f'- {skill["name"]}: {skill["description"]}\n'

    # tools 

    agent_tools = {}
    for tool in TOOLS:
        if tool['type'] == 'function': 
            agent_tools[tool['function']['name']] = tool

    # user content
    prompt = args.p.strip()
    user_content = prompt

    # skills disclosure
    # skill line must starts with /
    #  an edge case if the first /{sn} is not in the skills 
    if prompt.startswith("/"):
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
                    user_content += f"""Skill: {sn}
Base directory for this skill: {skill_dir}
Your tools run from the project root, so prefix every relative path in this skill with the base directory.
For example, `scripts/foo.sh` becomes `{skill_dir}/scripts/foo.sh`.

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
        if args_idx > 0:
            skill_args = skill_parts[args_idx: ]
            for i, arg in enumerate(skill_args):
                user_content = user_content.replace(f"${i}", arg)
                user_content = user_content.replace(f"$ARGUMENTS[{i}]", arg)
            user_content = user_content.replace("$ARGUMENTS", " ".join(skill_args))

        # replace other args with empty string (None)
        user_content = re.sub(r'\$\d+', '', user_content)
        user_content = re.sub(r'\$ARGUMENTS\[\d+\]', '', user_content)
        user_content = user_content.replace("$ARGUMENTS", "")


        # concatenate the prompt body
        prompt_body = "\n".join(prompt_lines[1:]) if len(prompt_lines) > 1 else ""
        user_content += "\n"
        user_content += prompt_body

    # initial history
    messages = []
    system_msg = skills_msg
    messages.append({"role": "system", "content": system_msg})
    messages.append({"role": "user", "content": user_content})
        

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    logger.debug("Logs from your program will appear here!")
    logger.debug(f"BASE_URL: {BASE_URL}")
    logger.debug(f"API_KEY: {API_KEY[:5]}")
    logger.debug(f"MODEL: {MODEL}")

    logger.debug( "="* 70 )
    logger.debug(f'Agent starting...')
    logger.debug(f"agent_tools: {list(agent_tools.keys())}")
    logger.debug(f"agent_skills: {list(agent_skills.keys())}")

    logger.debug(f'system_msg: {system_msg}')
    logger.debug(f'prompt: {prompt}')
    logger.debug(f'user_content: {user_content}')
    # logger.debug('messages')
    # logger.debug(messages)
    logger.debug( "-"* 70 )


    while True:
        chat = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=list(agent_tools.values())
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
                if name in agent_tools:
                    if name not in tool_call_functions:
                        raise NotImplemented("Tool not Implemented")
                    # print()
                    try: 
                        result = tool_call_functions[name](**fn_args)
                    except Exception as e:
                        result = str(e)
                    logger.debug("function call result: ")
                    logger.debug(result)

                    messages.append({
                        'role': "tool",
                        'content': result or "",
                        'tool_call_id': tool_call.id,
                    })
                else:
                    raise RuntimeError("Unknown tool")
    logger.debug('End of agent loop')

                

if __name__ == "__main__":
    main()
