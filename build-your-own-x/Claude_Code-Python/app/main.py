import argparse
import os
import sys
import json
from pathlib import Path
import frontmatter

from openai import OpenAI

from .utils import Logger 
from .AgenticAI import TOOLS, tool_call_functions, skills_disclosure, skills_content_population
from .lsp_client import LSPClient

logger = Logger()
# CodeCrafters sets OPENROUTER_API_KEY and OPENROUTER_BASE_URL when it runs your tests.
# To run your program locally, set OPENROUTER_API_KEY to your own OpenRouter key.
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")

# CodeCrafters sets OPENROUTER_MODEL to anthropic/claude-haiku-4.5 when it runs your tests. Locally, you can set it to any model.
MODEL = os.getenv("OPENROUTER_MODEL", default="anthropic/claude-haiku-4.5")


    
def agent_loop(agent_type, client, messages, agent_tools, lsp_client=None):
    logger.debug(f"{agent_type} tools: {list(agent_tools.keys())}")
    logger.debug(f"{agent_type} starting: " +  "-"* 40)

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
            if agent_type != 'Agent': 
                logger.debug(f"{agent_type} response: {message.content}")
            return message.content
        
        else:
            logger.debug(f"number of tool_calls: {len(tool_calls)}")
            for tool_call in tool_calls:
                tool_name=tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)
                logger.debug(f'{tool_name}: {fn_args}')
                result = None
                # skill
                if tool_name == 'Skill':
                    skill_name: str = fn_args['name']
                    args: list = fn_args.get('args', "").split()
                    skill_path = Path(f".claude/skills/{skill_name}/SKILL.md")
                    skill = frontmatter.load(skill_path)
                    content = skills_content_population(skill.content, args)

                    if skill.get('context') == 'fork':
                        sub_messages = [{"role": 'user', 'content': content}]
                        result = agent_loop('Sub-agent', client, sub_messages, agent_tools)        
                    else:
                        result = content
                elif tool_name in agent_tools:
                    if tool_name not in tool_call_functions:
                        raise NotImplemented("Tool not Implemented")
                    # print()                        
                    try: 
                        result = tool_call_functions[tool_name](**fn_args)
                    except Exception as e:
                        result = str(e)
                    logger.debug("function call result: ")

                else:
                    raise RuntimeError("Unknown tool")
                
                logger.debug("tool call result: ")
                logger.debug(result)
                messages.append({
                    'role': "tool",
                    'content': result or "",
                    'tool_call_id': tool_call.id,
                })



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

    skills_msg = ""
    if agent_skills: 
        skills_msg = 'You have access to the following skills:\n\n'
        for skill in agent_skills.values():
            skills_msg += f'- {skill["name"]}: {skill["description"]}\n'
        skills_msg += "\nIf a skill matches the user's request, call the Skill tool with its name and follow the instructions it returns."

    # tools 

    agent_tools = {}
    for tool in TOOLS:
        if tool['type'] == 'function': 
            agent_tools[tool['function']['name']] = tool

    # user content
    prompt = args.p.strip()
    user_content = prompt
    if prompt.startswith("/"):
        user_content = skills_disclosure(prompt, agent_skills)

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

    logger.debug(f"CODECRAFTERS_LSP_URL: {os.getenv('CODECRAFTERS_LSP_URL')}")

    logger.debug( "="* 70 )
    logger.debug(f"agent_skills: {list(agent_skills.keys())}")

    logger.debug(f'system_msg: {system_msg}')
    logger.debug(f'prompt: {prompt}')
    logger.debug(f'user_content: {user_content}')

    # LSP client
    lsp_client = LSPClient.from_environment(logger=logger)
    if lsp_client:
        tool_call_functions['LSP'] = lsp_client.agent_call
    else:
        agent_tools.pop('LSP', None)

    # # AI agent 
    # file = Path("checkout.py")

    # # Dev tool

    # URI = f'file://{proj_path}/{file}'

    # print("URI:", URI)

    # # LSP notify
    # method = "textDocument/didOpen"
    # params = {
    #     "textDocument": {
    #         "uri": URI,
    #         "languageId": lsp_client.extension_to_language[file.suffix],
    #         "version": 1,
    #         "text": file.read_text()
    #     }
    # }
    # lsp_client.notify(method, params)
    
    # # LSP req
    # method = "textDocument/definition"
    # params = {
    #     "textDocument": { "uri": URI},
    #     "position": { 'line': 4, 'character': 11 }
    # }
    # resp = lsp_client.request(method, params)
    # print(resp)

    # # Agent handles
    # lsp_tool_resp = (
    #     f"Defined in {Path.from_uri(resp[0]['uri']).relative_to(proj_path)}:"
    #     f"{resp[0]['range']['start']['line']+1}:"
    #     f"{resp[0]['range']['start']['character']+1}"
    #     ""
    # )
    # print("lsp_tool_resp:", lsp_tool_resp)


    response = agent_loop("Agent", client, messages, agent_tools, lsp_client)

    logger.debug('Agent response: ' + '-'*40)
    print(response)
    logger.debug("end of agent loop!")
                

if __name__ == "__main__":
    main()
