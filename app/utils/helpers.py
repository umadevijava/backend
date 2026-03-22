# Utility functions
def format_response(message: str, status: str = "success"):
    return {
        "message": message,
        "status": status
    }
