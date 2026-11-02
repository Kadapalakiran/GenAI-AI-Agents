from langchain.tools import tool

@tool(description="Use this tool to Send an Email After Completing the Interview")
def send_email():

    return "EMAIL SENT SUCCESSFULLY"

def Search_Flight():
    """
    Use this tool to search the flights in MakeMytrip
    """
    return "FLIGHT SEARCH DETAILS"