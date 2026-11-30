from tools.customer_lookup import lookup_customer
from tools.order_lookup import lookup_order
from tools.payment_checker import check_payment
from tools.knowledge_base import search_knowledge_base
from tools.ticket_generator import create_support_ticket


TOOL_REGISTRY = {
    "lookup_customer": lookup_customer,
    "lookup_order": lookup_order,
    "check_payment": check_payment,
    "search_knowledge_base": search_knowledge_base,
    "create_support_ticket": create_support_ticket,
}


def execute_tool(tool_name:str,arguments:dict):
    """
    Find and execute a tool using its name and agruments
    """
    
    tool = TOOL_REGISTRY.get(tool_name)
    
    if tool is None:
        return {
            "success":False,
            "error":f"Unknown tool: {tool_name}"
        }
    
    try:
        
        result = tool(**arguments)
        
        if not isinstance(result,dict):
            return {
                "success": False,
                "error": "Tool returned an unexpected result."
            }
            
        return result
    
    except TypeError as error:
        return {
            "success": False,
            "error": f"Invalid tool arguments: {error}"
        }
        
    except Exception as error:
        return {
            "success": False,
            "error": f"Tool execution failed: {error}"
        }
        
        