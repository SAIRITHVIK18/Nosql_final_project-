import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import networkx as nx

def validate_employee_data(data):
    """Validate employee data"""
    required_fields = ['employee_id', 'name', 'department', 'position', 'salary']
    
    for field in required_fields:
        if field not in data or not data[field]:
            return False, f"Missing required field: {field}"
    
    if not isinstance(data['salary'], (int, float)) or data['salary'] < 0:
        return False, "Salary must be a positive number"
    
    return True, "Valid"

def validate_project_data(data):
    """Validate project data"""
    required_fields = ['project_id', 'project_name', 'status']
    
    for field in required_fields:
        if field not in data or not data[field]:
            return False, f"Missing required field: {field}"
    
    valid_statuses = ['Active', 'Completed', 'On Hold', 'Cancelled']
    if data['status'] not in valid_statuses:
        return False, f"Status must be one of: {', '.join(valid_statuses)}"
    
    return True, "Valid"

def create_employee_chart(employees):
    """Create employee distribution chart"""
    if not employees:
        return None
    
    # Convert to DataFrame if it's a list
    if isinstance(employees, list):
        employees_df = pd.DataFrame(employees)
    else:
        employees_df = employees
    
    if employees_df.empty:
        return None
    
    dept_counts = employees_df['department'].value_counts()
    fig = px.pie(
        values=dept_counts.values,
        names=dept_counts.index,
        title='Employee Distribution by Department'
    )
    return fig

def create_salary_chart(employees):
    """Create salary distribution chart"""
    if not employees:
        return None
    
    # Convert to DataFrame if it's a list
    if isinstance(employees, list):
        employees_df = pd.DataFrame(employees)
    else:
        employees_df = employees
    
    if employees_df.empty:
        return None
    
    fig = px.box(
        employees_df,
        x='department',
        y='salary',
        title='Salary Distribution by Department'
    )
    return fig

def create_project_status_chart(projects):
    """Create project status chart"""
    if not projects:
        return None
    
    # Convert to DataFrame if it's a list
    if isinstance(projects, list):
        projects_df = pd.DataFrame(projects)
    else:
        projects_df = projects
    
    if projects_df.empty:
        return None
    
    status_counts = projects_df['status'].value_counts()
    fig = px.bar(
        x=status_counts.index,
        y=status_counts.values,
        title='Projects by Status',
        labels={'x': 'Status', 'y': 'Count'}
    )
    return fig

def export_to_csv(data, filename):
    """Export data to CSV"""
    df = pd.DataFrame(data)
    csv = df.to_csv(index=False)
    return csv

def export_to_pdf(data, filename, title):
    """Export data to PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    elements.append(Paragraph(title, styles['Title']))
    
    if data:
        df = pd.DataFrame(data)
        table_data = [df.columns.tolist()] + df.values.tolist()
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

def create_org_graph(employees, relationships):
    """Create organizational graph"""
    G = nx.DiGraph()
    
    # Add employee nodes
    for emp in employees:
        G.add_node(emp['employee_id'], 
                   name=emp['name'], 
                   type='employee',
                   department=emp['department'])
    
    # Add relationships
    for rel in relationships:
        if rel['relationship_type'] == 'reports_to':
            G.add_edge(rel['from_id'], rel['to_id'], type='reports_to')
        elif rel['relationship_type'] == 'works_on':
            G.add_edge(rel['from_id'], rel['to_id'], type='works_on')
    
    return G

def visualize_org_graph(G):
    """Visualize organizational graph using plotly"""
    if len(G.nodes()) == 0:
        return None
    
    pos = nx.spring_layout(G)
    
    edge_trace = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_trace.append(
            go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=1, color='#888'),
                hoverinfo='none'
            )
        )
    
    node_x = []
    node_y = []
    node_text = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(G.nodes[node].get('name', node))
    
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=node_text,
        textposition='top center',
        marker=dict(size=20, color='lightblue', line=dict(width=2, color='darkblue')),
        hoverinfo='text'
    )
    
    fig = go.Figure(data=edge_trace + [node_trace])
    fig.update_layout(
        title='Organizational Graph',
        showlegend=False,
        hovermode='closest',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
    )
    
    return fig
