from tools import FUNCTION_NAME_TO_FUNCTION_MAP
import os
import json
from utilities.utils import log

def run_tool(tool_call):
                try:
                    func_name=tool_call.function.name            
    
                   
                    func_args=(json.loads(tool_call.function.arguments)
                          if tool_call.function.arguments
                          else {}  )
    
                    log(f"{func_name} ({func_args})")
               
                    fn=FUNCTION_NAME_TO_FUNCTION_MAP[func_name]        #tool called 
                    result= fn(**func_args)
                    print('result of tool call is ',result)
                except Exception as e:
                    result=f"Error while runnign {func_name} :{e}"
                log(f"  {result}")
                return result
    


