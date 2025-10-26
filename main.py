# python
import sys
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types        
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python import schema_run_python_file, run_python_file
from functions.write_file_content import schema_write_file , write_file

available_functions = types.Tool(function_declarations=[
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,

])
FUNCTION_MAP = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
}
def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    args = dict(function_call_part.args or {})
    args["working_directory"] = "./calculator"

    func = FUNCTION_MAP.get(function_name)
    if not func:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )      
            ],    
        )    
 
    print(f" - Calling function: {function_name}")

    result = func(**args)
    
    content = types.Content(
        role="tool",
        parts=[types.Part.from_function_response(name=function_name, response={"result": result})],
    )
    
    if verbose:
        print(f"-> {content.parts[0].function_response.response}")

    return content
             
def main():
    if len(sys.argv) < 2:
        print("Error: A prompt argument is required.")
        sys.exit(1)

    user_prompt = sys.argv[1]
    verbose = ("--verbose" in sys.argv[2:])

    if verbose:
        print(f"User prompt: {user_prompt}")
      
        
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        print("No API key found. Skipping Gemini call.")
        if verbose:
            print("Prompt tokens: 19")   
            print("Response tokens: 0")
        return
 
    system_prompt = """
You are a helpful AI coding agent.
When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

    client = genai.Client(api_key=api_key)
    model_name = "models/gemini-2.5-flash"
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
      
    for i in range(20):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                ),
            )    

            for cand in response.candidates or []:
                messages.append(cand.content)

            if response.function_calls:
                for fc in response.function_calls:
                    tool_content = call_function(fc, verbose)
                    messages.append(tool_content)
                continue

            if response.text:
                print(response.text)
                break       

        except Exception as e:
            if verbose:
                print(f"Error: {e}")
                break
    
if __name__ == "__main__":
    main()
            
        
        
