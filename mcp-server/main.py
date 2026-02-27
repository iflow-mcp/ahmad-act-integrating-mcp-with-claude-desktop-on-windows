from mcp.server.fastmcp import FastMCP
from typing import List
from datetime import datetime

# In-memory mock database
# In-memory mock database with 5 sample employees
employee_leaves = {
    "E1": {"balance": 18, "history": ["2024-12-25", "2025-01-01"]},
    "E2": {"balance": 20, "history": []},
    "E3": {"balance": 15, "history": ["2025-03-15", "2025-03-18"]},
    "E4": {"balance": 10, "history": ["2025-02-14", "2025-04-10", "2025-05-05"]},
    "E5": {"balance": 5, "history": ["2025-01-15", "2025-03-01", "2025-04-01", "2025-05-01", "2025-05-15"]}
}

# Create MCP server
mcp = FastMCP("LeaveManager")

# 1. Check Leave Balance
@mcp.tool()
def get_leave_balance(employee_id: str) -> str:
    """Check how many leave days are left for the employee"""
    data = employee_leaves.get(employee_id)
    if data:
        return f"{employee_id} has {data['balance']} leave days remaining."
    return "Employee ID not found."

# 2. Apply for Leave
@mcp.tool()
def apply_leave(employee_id: str, leave_dates: List[str]) -> str:
    """Apply for leave on specified dates"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."

    requested_days = len(leave_dates)
    available_balance = employee_leaves[employee_id]["balance"]

    if available_balance < requested_days:
        return f"Insufficient leave balance. Requested {requested_days}, but only {available_balance} available."

    employee_leaves[employee_id]["balance"] -= requested_days
    employee_leaves[employee_id]["history"].extend(leave_dates)

    return f"Leave applied for {requested_days} day(s). Remaining balance: {employee_leaves[employee_id]['balance']}."

# 3. Get Leave History
@mcp.tool()
def get_leave_history(employee_id: str) -> str:
    """Retrieve leave history of an employee"""
    data = employee_leaves.get(employee_id)
    if data:
        history = ', '.join(data['history']) if data['history'] else "No leaves taken."
        return f"Leave history for {employee_id}: {history}"
    return "Employee ID not found."

# 4. Cancel Leave
@mcp.tool()
def cancel_leave(employee_id: str, cancel_dates: List[str]) -> str:
    """Cancel previously applied leave dates"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."

    history = employee_leaves[employee_id]["history"]
    cancelled = [date for date in cancel_dates if date in history]

    if not cancelled:
        return "None of the specified dates were found in leave history."

    for date in cancelled:
        history.remove(date)
        employee_leaves[employee_id]["balance"] += 1

    return f"Cancelled {len(cancelled)} day(s). New balance: {employee_leaves[employee_id]['balance']}."

# 5. Check if a Date is on Leave
@mcp.tool()
def is_on_leave(employee_id: str, date: str) -> str:
    """Check if an employee is on leave for a specific date"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."
    return "Yes" if date in employee_leaves[employee_id]["history"] else "No"

# 6. Total Leaves Taken
@mcp.tool()
def total_leaves_taken(employee_id: str) -> str:
    """Get the total number of leave days taken by the employee"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."
    return f"{employee_id} has taken {len(employee_leaves[employee_id]['history'])} leave day(s)."

# 7. Set Leave Balance
@mcp.tool()
def set_leave_balance(employee_id: str, new_balance: int) -> str:
    """Set a new leave balance for an employee (admin use)"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."
    employee_leaves[employee_id]["balance"] = new_balance
    return f"{employee_id}'s leave balance updated to {new_balance} day(s)."

# 8. Add New Employee
@mcp.tool()
def add_employee(employee_id: str, initial_balance: int = 20) -> str:
    """Add a new employee to the leave management system"""
    if employee_id in employee_leaves:
        return "Employee ID already exists."
    employee_leaves[employee_id] = {"balance": initial_balance, "history": []}
    return f"Employee {employee_id} added with {initial_balance} leave day(s)."

# 9. Remove Employee
@mcp.tool()
def remove_employee(employee_id: str) -> str:
    """Remove an employee from the system"""
    if employee_id not in employee_leaves:
        return "Employee ID not found."
    del employee_leaves[employee_id]
    return f"Employee {employee_id} removed from system."

# 10. List All Employees
@mcp.tool()
def list_all_employees() -> str:
    """List all employee IDs currently in the system"""
    return "Employees: " + ", ".join(employee_leaves.keys())

# Greeting Resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}! How can I assist you with leave management today?"

def main():
    """Entry point for the MCP server"""
    mcp.run()

if __name__ == "__main__":
    main()