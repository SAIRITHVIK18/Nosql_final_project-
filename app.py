import streamlit as st
from auth import init_authenticator, get_user_role
from database import Database
import pandas as pd
from datetime import datetime
from utils import (
    validate_employee_data, validate_project_data,
    create_employee_chart, create_salary_chart, create_project_status_chart,
    export_to_csv, export_to_pdf, create_org_graph, visualize_org_graph
)

# Page config
st.set_page_config(
    page_title="MIS System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database and authenticator
db = Database()
authenticator, config = init_authenticator()

# Authentication
try:
    authenticator.login(location='main')
except Exception as e:
    st.error(f"Authentication error: {e}")

if st.session_state.get("authentication_status") == False:
    st.error('Username/Password is incorrect')
    
    # Registration option
    with st.expander("Don't have an account? Register here"):
        try:
            if authenticator.register_user(location='main'):
                from auth import save_config
                save_config(config)
                st.success('User registered successfully')
                st.info('Please login with your new credentials')
        except Exception as e:
            st.error(f"Registration error: {e}")
            
elif st.session_state.get("authentication_status") == None:
    st.warning('Please enter your username and password')
    
    # Registration option
    with st.expander("Don't have an account? Register here"):
        try:
            if authenticator.register_user(location='main'):
                from auth import save_config
                save_config(config)
                st.success('User registered successfully')
                st.info('Please login with your new credentials')
        except Exception as e:
            st.error(f"Registration error: {e}")
elif st.session_state.get("authentication_status"):
    # Get user info from session state
    name = st.session_state.get("name")
    username = st.session_state.get("username")
    
    # Get user role
    user_role = get_user_role(username, config)
    
    # Sidebar
    authenticator.logout(location='sidebar')
    st.sidebar.title(f"Welcome {name}")
    st.sidebar.write(f"Role: {user_role}")
    
    # Navigation
    menu = ["Dashboard", "Employees", "Projects", "Organization Graph", "Reports"]
    choice = st.sidebar.selectbox("Menu", menu)
    
    # Dashboard
    if choice == "Dashboard":
        st.title("📊 Dashboard")
        
        # Metrics
        metrics = db.get_dashboard_metrics()
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Employees", metrics['total_employees'])
        with col2:
            st.metric("Total Projects", metrics['total_projects'])
        with col3:
            st.metric("Active Projects", metrics['active_projects'])
        with col4:
            st.metric("Departments", metrics['departments'])
        
        # Charts
        st.subheader("Employee Distribution")
        employees = db.get_employees()
        if employees:
            st.plotly_chart(create_employee_chart(employees), use_container_width=True)
        
        st.subheader("Project Status")
        projects = db.get_projects()
        if projects:
            st.plotly_chart(create_project_status_chart(projects), use_container_width=True)
    
    # Employees
    elif choice == "Employees":
        st.title("👥 Employee Management")
        
        tab1, tab2, tab3 = st.tabs(["View Employees", "Add Employee", "Update/Delete"])
        
        with tab1:
            employees = db.get_employees()
            if employees:
                df = pd.DataFrame(employees)
                st.dataframe(df, use_container_width=True)
                
                # Export options
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Export to CSV"):
                        csv = export_to_csv(df)
                        st.download_button("Download CSV", csv, "employees.csv", "text/csv")
                with col2:
                    if st.button("Export to PDF"):
                        pdf = export_to_pdf(df, "Employees Report")
                        st.download_button("Download PDF", pdf, "employees.pdf", "application/pdf")
            else:
                st.info("No employees found")
        
        with tab2:
            if user_role in ["admin", "manager"]:
                with st.form("add_employee"):
                    employee_id = st.text_input("Employee ID")
                    name = st.text_input("Name")
                    department = st.text_input("Department")
                    position = st.text_input("Position")
                    salary = st.number_input("Salary", min_value=0)
                    hire_date = st.date_input("Hire Date")
                    
                    if st.form_submit_button("Add Employee"):
                        employee_data = {
                            "employee_id": employee_id,
                            "name": name,
                            "department": department,
                            "position": position,
                            "salary": salary,
                            "hire_date": hire_date.isoformat()
                        }
                        
                        is_valid, msg = validate_employee_data(employee_data)
                        if is_valid:
                            success, result = db.create_employee(employee_data)
                            if success:
                                st.success("Employee added successfully!")
                            else:
                                st.error(f"Error: {result}")
                        else:
                            st.error(msg)
            else:
                st.warning("You don't have permission to add employees")
        
        with tab3:
            if user_role in ["admin", "manager"]:
                employees = db.get_employees()
                if employees:
                    employee_ids = [emp['employee_id'] for emp in employees]
                    selected_id = st.selectbox("Select Employee", employee_ids)
                    
                    selected_emp = next((emp for emp in employees if emp['employee_id'] == selected_id), None)
                    
                    if selected_emp:
                        with st.form("update_employee"):
                            name = st.text_input("Name", value=selected_emp['name'])
                            department = st.text_input("Department", value=selected_emp['department'])
                            position = st.text_input("Position", value=selected_emp['position'])
                            salary = st.number_input("Salary", value=selected_emp['salary'])
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.form_submit_button("Update"):
                                    update_data = {
                                        "name": name,
                                        "department": department,
                                        "position": position,
                                        "salary": salary
                                    }
                                    success, result = db.update_employee(selected_id, update_data)
                                    if success:
                                        st.success("Employee updated!")
                                    else:
                                        st.error(f"Error: {result}")
                            
                            with col2:
                                if st.form_submit_button("Delete"):
                                    success, result = db.delete_employee(selected_id)
                                    if success:
                                        st.success("Employee deleted!")
                                    else:
                                        st.error(f"Error: {result}")
            else:
                st.warning("You don't have permission to modify employees")
    
    # Projects
    elif choice == "Projects":
        st.title("📁 Project Management")
        
        tab1, tab2, tab3 = st.tabs(["View Projects", "Add Project", "Update/Delete"])
        
        with tab1:
            projects = db.get_projects()
            if projects:
                df = pd.DataFrame(projects)
                st.dataframe(df, use_container_width=True)
            else:
                st.info("No projects found")
        
        with tab2:
            if user_role in ["admin", "manager"]:
                with st.form("add_project"):
                    project_id = st.text_input("Project ID")
                    name = st.text_input("Project Name")
                    status = st.selectbox("Status", ["Active", "Completed", "On Hold"])
                    budget = st.number_input("Budget", min_value=0)
                    start_date = st.date_input("Start Date")
                    
                    if st.form_submit_button("Add Project"):
                        project_data = {
                            "project_id": project_id,
                            "name": name,
                            "status": status,
                            "budget": budget,
                            "start_date": start_date.isoformat()
                        }
                        
                        is_valid, msg = validate_project_data(project_data)
                        if is_valid:
                            success, result = db.create_project(project_data)
                            if success:
                                st.success("Project added successfully!")
                            else:
                                st.error(f"Error: {result}")
                        else:
                            st.error(msg)
            else:
                st.warning("You don't have permission to add projects")
        
        with tab3:
            if user_role in ["admin", "manager"]:
                projects = db.get_projects()
                if projects:
                    project_ids = [proj['project_id'] for proj in projects]
                    selected_id = st.selectbox("Select Project", project_ids)
                    
                    selected_proj = next((proj for proj in projects if proj['project_id'] == selected_id), None)
                    
                    if selected_proj:
                        with st.form("update_project"):
                            name = st.text_input("Project Name", value=selected_proj['name'])
                            status = st.selectbox("Status", ["Active", "Completed", "On Hold"], 
                                                index=["Active", "Completed", "On Hold"].index(selected_proj['status']))
                            budget = st.number_input("Budget", value=selected_proj['budget'])
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.form_submit_button("Update"):
                                    update_data = {
                                        "name": name,
                                        "status": status,
                                        "budget": budget
                                    }
                                    success, result = db.update_project(selected_id, update_data)
                                    if success:
                                        st.success("Project updated!")
                                    else:
                                        st.error(f"Error: {result}")
                            
                            with col2:
                                if st.form_submit_button("Delete"):
                                    success, result = db.delete_project(selected_id)
                                    if success:
                                        st.success("Project deleted!")
                                    else:
                                        st.error(f"Error: {result}")
            else:
                st.warning("You don't have permission to modify projects")
    
    # Organization Graph
    elif choice == "Organization Graph":
        st.title("🔗 Organization Graph")
        
        relationships = db.get_relationships()
        employees = db.get_employees()
        
        if relationships and employees:
            graph = create_org_graph(relationships, employees)
            fig = visualize_org_graph(graph)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No organizational data available")
        
        if user_role in ["admin"]:
            st.subheader("Add Relationship")
            with st.form("add_relationship"):
                employee_ids = [emp['employee_id'] for emp in employees]
                from_emp = st.selectbox("From Employee", employee_ids)
                to_emp = st.selectbox("To Employee", employee_ids)
                relationship_type = st.selectbox("Type", ["reports_to", "manages", "collaborates_with"])
                
                if st.form_submit_button("Add Relationship"):
                    rel_data = {
                        "relationship_id": f"{from_emp}_{to_emp}_{relationship_type}",
                        "from_employee": from_emp,
                        "to_employee": to_emp,
                        "type": relationship_type
                    }
                    success, result = db.create_relationship(rel_data)
                    if success:
                        st.success("Relationship added!")
                    else:
                        st.error(f"Error: {result}")
    
    # Reports
    elif choice == "Reports":
        st.title("📈 Reports")
        
        report_type = st.selectbox("Select Report", ["Salary Analysis", "Department Summary", "Project Overview"])
        
        if report_type == "Salary Analysis":
            employees = db.get_employees()
            if employees:
                df = pd.DataFrame(employees)
                st.plotly_chart(create_salary_chart(employees), use_container_width=True)
                
                st.subheader("Statistics")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Average Salary", f"${df['salary'].mean():,.2f}")
                with col2:
                    st.metric("Median Salary", f"${df['salary'].median():,.2f}")
                with col3:
                    st.metric("Total Payroll", f"${df['salary'].sum():,.2f}")
        
        elif report_type == "Department Summary":
            employees = db.get_employees()
            if employees:
                df = pd.DataFrame(employees)
                dept_summary = df.groupby('department').agg({
                    'employee_id': 'count',
                    'salary': ['mean', 'sum']
                }).round(2)
                st.dataframe(dept_summary, use_container_width=True)
        
        elif report_type == "Project Overview":
            projects = db.get_projects()
            if projects:
                df = pd.DataFrame(projects)
                st.dataframe(df, use_container_width=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Budget", f"${df['budget'].sum():,.2f}")
                with col2:
                    st.metric("Average Budget", f"${df['budget'].mean():,.2f}")