import streamlit as st
import json
from pathlib import Path
import random
import string
import time

# --- Configuration ---
DATABASE_FILE = 'database.json'
APP_TITLE = "Simple Streamlit Bank"

# --- Database Management Functions ---

def _load_data():
    """Loads all account data from the JSON file."""
    db_path = Path(DATABASE_FILE)
    if db_path.exists():
        try:
            with open(db_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            st.error(f"Error reading {DATABASE_FILE}. File might be corrupted.")
            return []
    return []

def _update_data(data):
    """Writes the current account data back to the JSON file."""
    try:
        with open(DATABASE_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        st.error(f"Failed to save data: {e}")

def _accountno_generator():
    """Generates a unique 9-character alphanumeric account number."""
    alpha = random.choices(string.ascii_letters, k=5)
    digits = random.choices(string.digits, k=4)
    id_list = alpha + digits
    random.shuffle(id_list)
    return "".join(id_list).upper()

# --- Main Application Logic (Bank Operations) ---

def initialize_session_state():
    """Initializes necessary session state variables."""
    if 'current_view' not in st.session_state:
        st.session_state['current_view'] = 'home'
    if 'bank_data' not in st.session_state:
        # Load data once at the start
        st.session_state['bank_data'] = _load_data()
    if 'user_data' not in st.session_state:
        st.session_state['user_data'] = None

def find_user(acc_no, pin, data):
    """Finds a user in the data list using account number and pin."""
    # Ensure pin is treated as an integer for comparison
    try:
        pin = int(pin)
    except ValueError:
        return None # Pin must be convertible to int

    for user in data:
        if user.get('Account no.') == acc_no and user.get('pin') == pin:
            return user
    return None

def create_account_handler(name, email, phone_no, pin):
    """Handles the account creation process."""
    if len(str(pin)) != 4 or not str(pin).isdigit():
        st.error("PIN must be exactly 4 digits.")
        return False
    if len(str(phone_no)) != 10 or not str(phone_no).isdigit():
        st.error("Phone number must be exactly 10 digits.")
        return False

    new_account = {
        "name": name,
        "email": email,
        "phone no.": int(phone_no),
        "pin": int(pin),
        "Account no.": _accountno_generator(),
        "Balance": 0
    }
    
    st.session_state['bank_data'].append(new_account)
    _update_data(st.session_state['bank_data'])
    st.success(f"Account created successfully for {name}!")
    st.info(f"Please remember your Account Number: **{new_account['Account no.']}**")
    return True

def transaction_handler(acc_no, pin, amount, transaction_type):
    """Handles deposit and withdrawal logic."""
    data = st.session_state['bank_data']
    user = find_user(acc_no, pin, data)

    if not user:
        st.error("Login failed. Invalid Account Number or PIN.")
        return False

    try:
        amount = int(amount)
        if amount <= 0:
            st.warning("Invalid amount. Amount must be positive.")
            return False
        if amount > 10000:
            st.warning("Transaction limit exceeded. Maximum transaction is 10,000.")
            return False
    except ValueError:
        st.error("Please enter a valid number for the amount.")
        return False

    if transaction_type == 'deposit':
        user['Balance'] += amount
        st.success(f"Deposit successful! Credited {amount}. New balance: {user['Balance']}")
    elif transaction_type == 'withdraw':
        if user['Balance'] < amount:
            st.error(f"Insufficient funds. Current balance: {user['Balance']}")
            return False
        user['Balance'] -= amount
        st.success(f"Withdrawal successful! Debited {amount}. New balance: {user['Balance']}")
    
    _update_data(data)
    return True

def update_details_handler(acc_no, pin, new_name, new_email, new_phone_no, new_pin):
    """Handles updating user details."""
    data = st.session_state['bank_data']
    user = find_user(acc_no, pin, data)

    if not user:
        st.error("Login failed. Invalid Account Number or PIN.")
        return False

    # Update fields only if new value is provided and valid
    if new_name:
        user['name'] = new_name
    
    if new_email:
        user['email'] = new_email
    
    if new_phone_no:
        if len(str(new_phone_no)) != 10 or not str(new_phone_no).isdigit():
            st.error("Phone number must be exactly 10 digits. Update failed.")
            return False
        user['phone no.'] = int(new_phone_no)
        
    if new_pin:
        if len(str(new_pin)) != 4 or not str(new_pin).isdigit():
            st.error("PIN must be exactly 4 digits. Update failed.")
            return False
        user['pin'] = int(new_pin)

    _update_data(data)
    st.success("Details updated successfully!")
    return True

def delete_account_handler(acc_no, pin):
    """Handles account deactivation/deletion."""
    data = st.session_state['bank_data']
    
    # We need to find the index to remove it from the list
    index_to_delete = -1
    try:
        pin = int(pin)
        for idx, user in enumerate(data):
            if user.get('Account no.') == acc_no and user.get('pin') == pin:
                index_to_delete = idx
                break
    except ValueError:
        st.error("Invalid PIN format.")
        return False
        
    if index_to_delete == -1:
        st.error("Login failed. Invalid Account Number or PIN.")
        return False
    
    # Perform deletion
    deleted_account = data.pop(index_to_delete)
    _update_data(data)
    st.success(f"Account for {deleted_account['name']} (No. {acc_no}) has been successfully deactivated.")
    return True

# --- Streamlit UI Components ---

def render_home():
    st.title(f"Welcome to the {APP_TITLE}")
    st.markdown("""
    This is a simple banking simulation application. 
    Use the sidebar on the left to navigate through the services.
    
    **Available Services:**
    * **Create Account:** Open a new account.
    * **Deposit Money:** Add funds to your account.
    * **Withdraw Money:** Take funds out of your account.
    * **Account Details:** View your current information and balance.
    * **Update Details:** Change your name, email, phone, or PIN.
    * **Deactivate Account:** Permanently close your account.
    
    ***
    *Note: Data is saved locally in a `database.json` file.*
    """)

def render_create_account():
    st.header("Open a New Account")
    with st.form("create_account_form"):
        name = st.text_input("Full Name", key="c_name")
        email = st.text_input("Email Address", key="c_email")
        phone_no = st.text_input("Phone Number (10 digits)", key="c_phone", max_chars=10)
        pin = st.text_input("4-Digit PIN", type="password", key="c_pin", max_chars=4)
        
        submitted = st.form_submit_button("Create Account")
        if submitted:
            if name and email and phone_no and pin:
                create_account_handler(name, email, phone_no, pin)
            else:
                st.error("Please fill in all fields.")

def render_transaction_form(transaction_type):
    st.header(f"{transaction_type.capitalize()} Money")
    
    with st.form(f"{transaction_type}_form"):
        acc_no = st.text_input("Account Number", key=f"{transaction_type}_acc", max_chars=9)
        pin = st.text_input("PIN", type="password", key=f"{transaction_type}_pin", max_chars=4)
        amount = st.text_input(f"Amount to {transaction_type}", key=f"{transaction_type}_amount")
        
        submitted = st.form_submit_button(f"Submit {transaction_type.capitalize()}")
        if submitted:
            if acc_no and pin and amount:
                transaction_handler(acc_no, pin, amount, transaction_type)
            else:
                st.error("Please fill in all fields.")

def render_details():
    st.header("Account Details")
    
    with st.form("details_form"):
        acc_no = st.text_input("Account Number", key="d_acc", max_chars=9)
        pin = st.text_input("PIN", type="password", key="d_pin", max_chars=4)
        
        submitted = st.form_submit_button("Show Details")
        if submitted:
            user = find_user(acc_no, pin, st.session_state['bank_data'])
            if user:
                st.subheader("Account Information")
                col1, col2 = st.columns(2)
                col1.metric("Name", user['name'])
                col2.metric("Account No.", user['Account no.'])
                col1.metric("Email", user['email'])
                col2.metric("Phone No.", user['phone no.'])
                
                st.markdown("---")
                st.metric("Current Balance", f"₹ {user['Balance']:,.2f}")
            else:
                st.error("Login failed. Invalid Account Number or PIN.")

def render_update_details():
    st.header("Update Account Details")
    
    with st.form("update_form"):
        st.subheader("Current Login")
        acc_no = st.text_input("Account Number", key="u_acc", max_chars=9)
        pin = st.text_input("Current PIN", type="password", key="u_pin", max_chars=4)
        st.markdown("---")
        st.subheader("New Details (Leave blank to keep current value)")
        
        new_name = st.text_input("New Name", key="u_new_name")
        new_email = st.text_input("New Email Address", key="u_new_email")
        new_phone_no = st.text_input("New Phone Number (10 digits)", key="u_new_phone", max_chars=10)
        new_pin = st.text_input("New 4-Digit PIN", type="password", key="u_new_pin", max_chars=4)
        
        submitted = st.form_submit_button("Update Details")
        
        if submitted:
            if acc_no and pin:
                update_details_handler(acc_no, pin, new_name, new_email, new_phone_no, new_pin)
            else:
                st.error("Please enter your Account Number and current PIN to proceed.")
                
def render_delete_account():
    st.header("Deactivate Account")
    st.warning("🚨 This action is permanent and cannot be undone!")
    
    with st.form("delete_form"):
        acc_no = st.text_input("Account Number", key="del_acc", max_chars=9)
        pin = st.text_input("PIN", type="password", key="del_pin", max_chars=4)
        
        # Confirmation step
        confirm_text = st.text_input("Type 'DELETE' to confirm deactivation:", key="del_confirm")

        submitted = st.form_submit_button("Deactivate Account", type="primary")
        
        if submitted:
            if confirm_text == 'DELETE':
                if acc_no and pin:
                    delete_account_handler(acc_no, pin)
                else:
                    st.error("Please enter your Account Number and PIN.")
            else:
                st.error("Please type 'DELETE' correctly in the confirmation box.")

# --- Main App Function ---

def main_app():
    # Setup
    st.set_page_config(page_title=APP_TITLE, layout="centered")
    initialize_session_state()

    # Sidebar Navigation
    st.sidebar.title("Banking Services")
    
    views = {
        'home': "🏡 Home",
        'create': "➕ Create Account",
        'deposit': "💰 Deposit Money",
        'withdraw': "💸 Withdraw Money",
        'details': "💳 Account Details",
        'update': "⚙️ Update Details",
        'delete': "❌ Deactivate Account"
    }

    # Use a radio button for navigation
    selection = st.sidebar.radio(
        "Go to",
        options=list(views.keys()),
        format_func=lambda x: views[x],
        key="sidebar_radio"
    )
    
    st.session_state['current_view'] = selection

    # Main Content Area
    if st.session_state['current_view'] == 'home':
        render_home()
    elif st.session_state['current_view'] == 'create':
        render_create_account()
    elif st.session_state['current_view'] == 'deposit':
        render_transaction_form('deposit')
    elif st.session_state['current_view'] == 'withdraw':
        render_transaction_form('withdraw')
    elif st.session_state['current_view'] == 'details':
        render_details()
    elif st.session_state['current_view'] == 'update':
        render_update_details()
    elif st.session_state['current_view'] == 'delete':
        render_delete_account()

if __name__ == "__main__":
    main_app()

# python -m streamlit run banking_app.py