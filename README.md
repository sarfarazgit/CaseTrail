Install Dependencies:
Run this in your terminal:
$ pip install streamlit pandas
2. Run app.py and start the app with:
$ streamlit run app.py
###################################

How It Works:

Dynamic Capacity Weighting: Employees have a Max Capacity score (e.g., 10 cases). Each task has a difficulty weight from 1 to 5.

Real-time Calculation: When tasks are added or completed, the application updates every employee's Workload (%) and Available Capacity instantly.

Smart Auto-Routing: When the manager opens the "Assign New Task" form, the system automatically runs a query to find the employee with the lowest Workload (%) and pre-selects them for 1-click assignment.

Instant Capacity Release: Completing a task frees up capacity cases in real time without manual tracking or status meetings.
