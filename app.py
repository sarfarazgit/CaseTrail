import streamlit as st
import pandas as pd

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Case Trail | Bandwidth & Task Router",
    page_icon="⚡",
    layout="wide"
)

# --- INITIALIZE SESSION STATE (DATABASE IN-MEMORY) ---
if "team" not in st.session_state:
    st.session_state.team = [
        {"id": 1, "Name": "Alex Mercer", "Role": "Senior Analyst", "Max Capacity": 10},
        {"id": 2, "Name": "Sarah Chen", "Role": "Case Specialist", "Max Capacity": 8},
        {"id": 3, "Name": "David Miller", "Role": "Operations Lead", "Max Capacity": 10},
        {"id": 4, "Name": "Elena Rostova", "Role": "Legal Assistant", "Max Capacity": 6},
    ]

if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"Task ID": "TASK-101", "Title": "Contract Audit", "Weight": 3, "Assignee ID": 1, "Status": "In Progress"},
        {"Task ID": "TASK-102", "Title": "IP Infringement Review", "Weight": 4, "Assignee ID": 2, "Status": "In Progress"},
        {"Task ID": "TASK-103", "Title": "Data Privacy Filing", "Weight": 2, "Assignee ID": 2, "Status": "In Progress"},
        {"Task ID": "TASK-104", "Title": "Vendor Onboarding", "Weight": 1, "Assignee ID": 3, "Status": "In Progress"},
    ]


# --- CORE LOGIC: BANDWIDTH CALCULATOR ---
def calculate_bandwidth_df():
    """Calculates active Cases and workload percentage for each team member."""
    team_df = pd.DataFrame(st.session_state.team)
    
    # Calculate active task cases per team member
    active_tasks = [t for t in st.session_state.tasks if t["Status"] == "In Progress"]
    points_map = {}
    for task in active_tasks:
        assignee = task["Assignee ID"]
        points_map[assignee] = points_map.get(assignee, 0) + task["Weight"]

    team_df["Active Cases"] = team_df["id"].map(lambda emp_id: points_map.get(emp_id, 0))
    team_df["Workload (%)"] = ((team_df["Active Cases"] / team_df["Max Capacity"]) * 100).round(1)
    team_df["Available Capacity"] = team_df["Max Capacity"] - team_df["Active Cases"]
    
    return team_df


# --- MAIN HEADER ---
st.title("⚡ Case Trail: Automated Bandwidth & Routing")
st.caption("Eliminates manual status check-ins by auto-routing tasks to team members with the highest open capacity.")
st.divider()

# Get fresh capacity metrics
team_df = calculate_bandwidth_df()

# --- TOP SECTION: LIVE CAPACITY DASHBOARD ---
st.subheader("📊 Live Employee Bandwidth")

# Format display columns
display_df = team_df[["Name", "Role", "Active Cases", "Max Capacity", "Workload (%)", "Available Capacity"]].copy()

# Apply color highlights based on workload
def highlight_load(val):
    if val >= 80:
        return 'background-color: #ff4b4b; color: white;'  # High load / Red
    elif val >= 50:
        return 'background-color: #ffa726; color: black;'  # Medium load / Orange
    else:
        return 'background-color: #2e7d32; color: white;'  # Low load (High B/W) / Green

st.dataframe(
    display_df.style.map(highlight_load, subset=["Workload (%)"]),
    use_container_width=True,
    hide_index=True
)

st.divider()

# --- BOTTOM SECTION: TASK ASSIGNMENT & PROGRESSION ---
col1, col2 = st.columns([1, 1], gap="large")

# --- COLUMN 1: MANAGER TASK ASSIGNMENT ---
with col1:
    st.subheader("🎯 Assign New Task")
    st.markdown("Enter task details below. The system will automatically select the employee with the lowest bandwidth load.")

    with st.form("assign_task_form"):
        task_title = st.text_input("Task Title", value="Q3 Compliance Assessment")
        task_weight = st.slider(
            "Task Complexity Weight (Cases)", 
            min_value=1, 
            max_value=5, 
            value=2,
            help="1 = Light task, 5 = Complex case requiring heavy focus"
        )

        # Identify candidate with lowest Workload (%)
        best_candidate = team_df.sort_values(by=["Workload (%)", "Available Capacity"], ascending=[True, False]).iloc[0]

        st.info(
            f"💡 **Auto-Selected Assignee:** **{best_candidate['Name']}**\n\n"
            f"• Current Workload: **{best_candidate['Workload (%)']}%**\n\n"
            f"• Open Capacity: **{best_candidate['Available Capacity']} cases**"
        )

        submit_button = st.form_submit_button("⚡ Auto-Assign Task On Click", type="primary")

        if submit_button:
            if not task_title.strip():
                st.error("Please enter a valid task title.")
            else:
                new_task_id = f"TASK-{len(st.session_state.tasks) + 101}"
                st.session_state.tasks.append({
                    "Task ID": new_task_id,
                    "Title": task_title,
                    "Weight": task_weight,
                    "Assignee ID": int(best_candidate["id"]),
                    "Status": "In Progress"
                })
                st.success(f"✅ **{new_task_id}** automatically assigned to **{best_candidate['Name']}**!")
                st.rerun()

# --- COLUMN 2: ACTIVE TASKS & COMPLETION ---
with col2:
    st.subheader("🔄 Active Tasks & Progression")
    st.markdown("Marking a task complete immediately restores the assigned employee's bandwidth.")

    active_tasks = [t for t in st.session_state.tasks if t["Status"] == "In Progress"]

    if not active_tasks:
        st.info("No active tasks in progress.")
    else:
        for idx, task in enumerate(active_tasks):
            # Find employee name
            emp_name = team_df.loc[team_df["id"] == task["Assignee ID"], "Name"].values[0]
            
            with st.expander(f"📌 {task['Task ID']} — {task['Title']}", expanded=True):
                c1, c2, c3 = st.columns([2, 2, 2])
                c1.write(f"**Assignee:** {emp_name}")
                c2.write(f"**Weight:** {task['Weight']} case")
                
                if c3.button("✅ Complete", key=f"complete_{task['Task ID']}"):
                    task["Status"] = "Completed"
                    st.toast(f"Task {task['Task ID']} completed! Bandwidth updated.", icon="🎉")
                    st.rerun()
