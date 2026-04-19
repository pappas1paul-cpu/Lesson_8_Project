import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Input")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("there ain't no key")
    
    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for i in range(20):
        if args.verbose:
            print(f"\n--- Iteration {i+1} ---")

        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt))

        if response.usage_metadata is None:
            raise RuntimeError("no metadata")
        
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        
        if response.function_calls:
            function_results_parts = []
            
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
            
                if not function_call_result.parts:
                    raise RuntimeError("Function call result has no parts")
                
                first_part = function_call_result.parts[0]
                if first_part.function_response is None:
                    raise RuntimeError("Part does not contain a function_response")
                
                if first_part.function_response.response is None:
                    raise RuntimeError("Function response has no data")
                
                function_results_parts.append(first_part)
                
                if args.verbose:
                    print(f"-> {first_part.function_response.response}")

            messages.append(types.Content(role="user", parts=function_results_parts))
            
        else:
           
            print("\nFinal Response:")
            print(response.text)
            return  

    print("\nError: Agent exceeded maximum iterations (20) without reaching a final answer.")
    exit(1)

if __name__ == "__main__":
    main()