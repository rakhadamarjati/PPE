import streamlit as st
import requests

PPED_API_URL = "http://localhost:8000"

st.set_page_config(page_title="PPE Detection Dashboard", layout="wide", page_icon="⛑️" )

if "access_token" not in st.session_state:
    st.session_state["access_token"] = None


def user_login():
    """
    Function to access the login endpoint and then the PPE Detection Dashboard.
    """
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if submitted:
        response = requests.post(
            url=f"{PPED_API_URL}/user_login",
            data={"username": email, "password": password}
        )
        if response.status_code == 200:
            st.success("Login successful!")
            access_token = response.json()["access_token"]
            st.session_state["access_token"] = access_token
    
        else:
            st.error("Login failed!")

def fine_tune():
    """
    Function to access the fine tuning endpoint.
    """
    with st.form("ft_form"):
        run_name = st.text_input("Run Name")
        model_name = st.text_input("Model Name", value="yolov8n.pt")
        epochs = st.number_input("Epochs", min_value=1, value=20)
        device = st.selectbox("Device", ["cpu", "cuda"])
        imgsz = st.number_input("Image Size", min_value=64, value=640)
        patience = st.number_input("Patience", min_value=1, value=5)
        email = st.text_input("User E-mail", key="fine_tune")
        submitted = st.form_submit_button("Start Fine-tuning")
    
    if submitted:
        payload = {
            "run_name": run_name,
            "model_name": model_name,
            "epochs": epochs,
            "device": device,
            "imgsz": imgsz,
            "patience": patience,
            "user_email": email
        }
        
        response = requests.post(url=f"{PPED_API_URL}/fine_tune", json=payload, headers=headers)
        if response.status_code == 201:
            st.info("Fine-tuning in progress...")
            st.markdown(
                body=f"<a href='{response.json()['fine_tuning_results']}'>Click here to view fine-tuning results</a>",
                unsafe_allow_html=True
            )
            st.success("Fine-tuning run successfully completed!")

        else:
            st.error("Fine-tuning failed!")

def detect_ppe():
    """
    Function to access the endpoint that starts PPE detection.
    """
    run_name = st.text_input("Run name for PPE Detection")
    if st.button("Start Detection"):
        payload = {"run_name": run_name}
        response = requests.post(url=f"{PPED_API_URL}/detect_ppe", json=payload, headers=headers)
        if response.status_code == 200:
            st.info(response.json()["detect_ppe"])
        
        else:
            st.error("PPE detection failed!")

def all_ft_runs():
    """
    Function to access the endpoint returning all fine-tuning runs.
    """
    if st.button("Fetch All Fine-tuning Runs"):
        response = requests.get(url=f"{PPED_API_URL}/all_ft_runs", headers=headers)
        if response.status_code == 200:
            st.markdown(
                body=f"<a href='{response.json()['all_runs']}'>Click here to view all fine-tuning runs</a>",
                unsafe_allow_html=True
            )

        else:
            st.error("Could not load runs!")

def delete_run():
    """
    Function to access the endpoint that deletes a fine-tuning run.
    """
    run_name = st.text_input("Run name to be Deleted")
    if st.button("Delete Run"):
        payload = {"run_name": run_name}
        response = requests.delete(url=f"{PPED_API_URL}/delete_run", json=payload, headers=headers)
        if response.status_code == 204:
            st.success(f"Run '{run_name}' deleted successfully.")
        
        else:
            st.error("Run deletion failed!")

def make_user():
    """
    Function to access the endpoint that creates a new user.
    """
    with st.form("create_user"):
        user_email = st.text_input("User E-mail", key="make_user")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Create User")

    if submitted:
        payload = {
            "user_email": user_email,
            "username": username,
            "password": password
        }

        response = requests.post(url=f"{PPED_API_URL}/make_user", json=payload, headers=headers)
        if response.status_code == 201:
            st.success(response.json()["confirmation"])
        
        else:
            st.error("User creation failed!")

def all_users():
    """
    Function to access the endpoint that fetches all users created.
    """
    if st.button("Fetch All Users"):
        response = requests.get(url=f"{PPED_API_URL}/all_users", headers=headers)
        if response.status_code == 200:
            st.markdown(
                body=f"<a href='{response.json()['all_users']}'>Click here to view all users</a>",
                unsafe_allow_html=True
            )

        else:
            st.error("Could not fetch details of users!")

def get_user():
    """
    Function to access the endpoint that fetches a particular user.
    """
    user_email = st.text_input("User E-mail", key="get_user")
    if st.button("Get User"):
        payload = {"user_email": user_email}
        response = requests.post(url=f"{PPED_API_URL}/get_user", json=payload, headers = headers)
        if response.status_code == 200:
            st.markdown(
                body=f"<a href='{response.json()['user_details']}'>Click here to view user details</a>",
                unsafe_allow_html=True
            )
        
        else:
            st.error("Could not fetch user details!")

def update_user():
    """
    Function to access the endpoint that updates the details of a user.
    """
    with st.form("update_user"):
        old_email = st.text_input("Old E-mail")
        new_email = st.text_input("New E-mail")
        new_password = st.text_input("New Password", type="password")
        new_username = st.text_input("New Username")
        submitted = st.form_submit_button("Update User")

        if submitted:
            payload = {
                "old_email": old_email,
                "new_email": new_email,
                "new_password": new_password,
                "new_username": new_username
            }
            response = requests.put(url=f"{PPED_API_URL}/update_user", json=payload, headers=headers)
            if response.status_code == 202:
                st.success("User details updated successfully!")
            
            else:
                st.error(f"User update failed!")

def delete_user():
    """
    Function to access the endpoint that deletes a particular user.
    """
    user_email = st.text_input("User E-mail", key="delete_user")
    if st.button("Delete User"):
        payload = {"user_email": user_email}
        response = requests.delete(url=f"{PPED_API_URL}/delete_user", json=payload, headers=headers)
        if response.status_code == 204:
            st.success("User deleted successfully.")
        
        else:
            st.error("User deletion failed!")


st.title("PPE Detection System")

st.header("🔐 User Login")
user_login()

st.markdown(
        body="<hr style='border: 4px dashed yellow; margin-left: auto; margin-right: auto; width: 100%;'>",
        unsafe_allow_html=True
    )

if st.session_state["access_token"]:
    st.sidebar.success("User Authenticated")
    headers = {"Authorization": f"Bearer {st.session_state['access_token']}"}


    st.header("🔧 Fine-tune YOLO Model", divider="rainbow")
    fine_tune()    

    st.header("🔍 Begin PPE Detection", divider="green")    
    detect_ppe()

    st.header("📋 All Fine-tuning Runs", divider="orange")
    all_ft_runs()
    
    st.header("❌ Delete Fine-tuning Run", divider="red")
    delete_run()
    
    st.markdown(
        body="<hr style='border: 4px dashed limegreen; margin-left: auto; margin-right: auto; width: 100%;'>",
        unsafe_allow_html=True
    )

    st.header("👤 Create a User", divider="blue")
    make_user()

    st.header("👥 All Users", divider="green")    
    all_users()
    
    st.header("🔎 Get User", divider="orange")
    get_user()

    st.header("✏️ Update User", divider="violet")
    update_user()

    st.header("🗑️ Delete User", divider="red")
    delete_user()

else:
    st.info("Please log in to access the dashboard.")