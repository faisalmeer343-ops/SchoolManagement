# school_fee_management_final.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter import *
import sqlite3
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
import os
import random
import string

class SchoolFeeManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("THE RISING PAKISTAN SCHOOL - Fee Management System")
        self.root.geometry("1300x750")
        
        # School Information (easily configurable)
        self.school_info = {
            'name': 'THE RISING PAKISTAN SCHOOL',
            'address': 'KAMRAN SHAHEED CHOWK KARAK',
            'phone': '+92-123-4567890',
            'email': 'info@risingpakistanschool.edu.pk',
            'tagline': 'Empowering Minds, Building Futures'
        }
        
        # Set beautiful color scheme
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'info': '#1abc9c',
            'light': '#ecf0f1',
            'dark': '#34495e',
            'white': '#ffffff'
        }
        
        self.root.configure(bg=self.colors['light'])
        
        # Initialize database
        self.init_database()
        
        # Create main notebook (tabs) with style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background=self.colors['light'], tabposition='nw')
        style.configure('TNotebook.Tab', padding=[20, 10], font=('Arial', 11, 'bold'))
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.dashboard_tab = Frame(self.notebook, bg=self.colors['light'])
        self.admission_tab = Frame(self.notebook, bg=self.colors['light'])
        self.fee_payment_tab = Frame(self.notebook, bg=self.colors['light'])
        self.expenditure_tab = Frame(self.notebook, bg=self.colors['light'])
        self.students_tab = Frame(self.notebook, bg=self.colors['light'])
        self.statements_tab = Frame(self.notebook, bg=self.colors['light'])
        self.reports_tab = Frame(self.notebook, bg=self.colors['light'])  # New reports tab
        
        self.notebook.add(self.dashboard_tab, text="📊 Dashboard")
        self.notebook.add(self.admission_tab, text="📝 Admission")
        self.notebook.add(self.fee_payment_tab, text="💰 Fee Payment")
        self.notebook.add(self.expenditure_tab, text="📉 Expenditure")
        self.notebook.add(self.students_tab, text="👨‍🎓 Students List")
        self.notebook.add(self.statements_tab, text="📄 Statements")
        self.notebook.add(self.reports_tab, text="📈 Reports")
        
        # Setup each tab
        self.setup_dashboard()
        self.setup_admission()
        self.setup_fee_payment()
        self.setup_expenditure()
        self.setup_students_list()
        self.setup_statements()
        self.setup_reports()
        
        # Update dashboard initially
        self.update_dashboard()
        
        # Initialize current receipt
        self.current_receipt_data = None
    
    def init_database(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                father_name TEXT NOT NULL,
                class TEXT,
                phone TEXT,
                admission_date TEXT,
                annual_fee REAL DEFAULT 0,
                total_paid REAL DEFAULT 0,
                arrears REAL DEFAULT 0
            )
        ''')
        
        # Fee payments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fee_payments (
                receipt_no TEXT PRIMARY KEY,
                student_id TEXT,
                student_name TEXT,
                father_name TEXT,
                month TEXT,
                installment_no INTEGER,
                amount REAL,
                payment_date TEXT,
                balance REAL,
                account_by TEXT,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        # Expenditure table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenditures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT,
                amount REAL,
                date TEXT,
                category TEXT
            )
        ''')
        
        # Add category column if not exists
        try:
            cursor.execute("ALTER TABLE expenditures ADD COLUMN category TEXT")
        except:
            pass
        
        conn.commit()
        conn.close()
    
    def generate_id(self):
        # Generate 4-digit ID (0001-9999)
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT student_id FROM students")
        existing_ids = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        for i in range(1, 10000):
            new_id = f"{i:04d}"
            if new_id not in existing_ids:
                return new_id
        return "9999"  # Fallback
    
    def setup_dashboard(self):
        # Header
        header_frame = Frame(self.dashboard_tab, bg=self.colors['primary'], height=100)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title = Label(header_frame, text=self.school_info['name'], 
                      font=('Arial', 24, 'bold'), bg=self.colors['primary'], fg=self.colors['white'])
        title.pack(pady=5)
        
        subtitle = Label(header_frame, text=f"{self.school_info['address']}\nFee Management Dashboard",
                        font=('Arial', 12), bg=self.colors['primary'], fg=self.colors['light'])
        subtitle.pack()
        
        # Metrics Frame
        metrics_frame = Frame(self.dashboard_tab, bg=self.colors['light'])
        metrics_frame.pack(pady=20, padx=20, fill='x')
        
        # Metrics cards
        self.total_students_var = StringVar(value="0")
        self.total_fees_collected_var = StringVar(value="Rs. 0")
        self.total_arrears_var = StringVar(value="Rs. 0")
        self.total_expenditure_var = StringVar(value="Rs. 0")
        
        metrics = [
            ("👨‍🎓 Total Students", self.total_students_var, self.colors['info']),
            ("💰 Fees Collected", self.total_fees_collected_var, self.colors['success']),
            ("⚠️ Arrears", self.total_arrears_var, self.colors['warning']),
            ("📉 Expenditure", self.total_expenditure_var, self.colors['danger'])
        ]
        
        for i, (label, var, color) in enumerate(metrics):
            card = Frame(metrics_frame, bg=self.colors['white'], relief=RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, pady=10, ipadx=30, ipady=20, sticky='nsew')
            metrics_frame.grid_columnconfigure(i, weight=1)
            
            Label(card, text=label, font=('Arial', 14, 'bold'), bg=self.colors['white'], fg=color).pack()
            Label(card, textvariable=var, font=('Arial', 24, 'bold'), bg=self.colors['white'], fg=self.colors['dark']).pack(pady=10)
        
        # Recent Activities Frame
        recent_frame = LabelFrame(self.dashboard_tab, text="Recent Payments", 
                                  font=('Arial', 14, 'bold'), bg=self.colors['light'], fg=self.colors['primary'])
        recent_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Treeview for recent payments
        columns = ('Receipt No', 'Student Name', 'Amount', 'Date', 'Balance')
        self.recent_tree = ttk.Treeview(recent_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.recent_tree.heading(col, text=col)
            self.recent_tree.column(col, width=150)
        
        self.recent_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Load recent payments
        self.load_recent_payments()
    
    def load_recent_payments(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT receipt_no, student_name, amount, payment_date, balance 
            FROM fee_payments 
            ORDER BY payment_date DESC 
            LIMIT 10
        ''')
        payments = cursor.fetchall()
        conn.close()
        
        for item in self.recent_tree.get_children():
            self.recent_tree.delete(item)
        
        for payment in payments:
            self.recent_tree.insert('', END, values=payment)
    
    def update_dashboard(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        # Total students
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        self.total_students_var.set(str(total_students))
        
        # Total fees collected
        cursor.execute("SELECT SUM(amount) FROM fee_payments")
        total_fees = cursor.fetchone()[0] or 0
        self.total_fees_collected_var.set(f"Rs. {total_fees:,.2f}")
        
        # Total arrears
        cursor.execute("SELECT SUM(arrears) FROM students")
        total_arrears = cursor.fetchone()[0] or 0
        self.total_arrears_var.set(f"Rs. {total_arrears:,.2f}")
        
        # Total expenditure
        cursor.execute("SELECT SUM(amount) FROM expenditures")
        total_exp = cursor.fetchone()[0] or 0
        self.total_expenditure_var.set(f"Rs. {total_exp:,.2f}")
        
        conn.close()
        self.load_recent_payments()
        self.root.after(5000, self.update_dashboard)
    
    def setup_admission(self):
        main_frame = Frame(self.admission_tab, bg=self.colors['light'])
        main_frame.pack(pady=30, padx=30, fill='both', expand=True)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=60)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="STUDENT ADMISSION FORM", 
              font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=15)
        
        # Form Frame
        form_frame = Frame(main_frame, bg=self.colors['white'], relief=GROOVE, bd=2)
        form_frame.pack(pady=20, padx=50, fill='both', expand=True)
        
        # Form fields
        fields = [
            ("Student Name:", "name_entry"),
            ("Father Name:", "father_entry"),
            ("Class:", "class_entry"),
            ("Phone Number:", "phone_entry"),
            ("Annual Fee (Rs.):", "fee_entry")
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(fields):
            Label(form_frame, text=label, font=('Arial', 11, 'bold'), bg=self.colors['white'], 
                  fg=self.colors['primary']).grid(row=i, column=0, sticky='e', pady=10, padx=10)
            entry = Entry(form_frame, width=30, font=('Arial', 11))
            entry.grid(row=i, column=1, pady=10, padx=10)
            self.entries[key] = entry
        
        # Generate ID
        self.student_id_var = StringVar()
        Label(form_frame, text="Student ID (4 digits):", font=('Arial', 11, 'bold'), bg=self.colors['white'],
              fg=self.colors['primary']).grid(row=5, column=0, sticky='e', pady=10, padx=10)
        id_entry = Entry(form_frame, textvariable=self.student_id_var, width=30, 
                        font=('Arial', 11), state='readonly')
        id_entry.grid(row=5, column=1, pady=10, padx=10)
        
        # Buttons
        button_frame = Frame(form_frame, bg=self.colors['white'])
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        Button(button_frame, text="Generate ID", command=self.generate_student_id, 
               bg=self.colors['info'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(button_frame, text="Save Student", command=self.save_student, 
               bg=self.colors['success'], fg='white', padx=30, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(button_frame, text="Clear Form", command=self.clear_admission_form, 
               bg=self.colors['danger'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        self.id_display = Label(form_frame, text="", font=('Arial', 10), bg=self.colors['white'], fg='green')
        self.id_display.grid(row=7, column=0, columnspan=2)
    
    def clear_admission_form(self):
        for entry in self.entries.values():
            entry.delete(0, END)
        self.student_id_var.set("")
        self.id_display.config(text="")
    
    def generate_student_id(self):
        student_id = self.generate_id()
        self.student_id_var.set(student_id)
        self.id_display.config(text=f"Generated ID: {student_id}")
    
    def save_student(self):
        student_id = self.student_id_var.get()
        if not student_id:
            messagebox.showwarning("Warning", "Please generate student ID first!")
            return
        
        name = self.entries['name_entry'].get()
        father_name = self.entries['father_entry'].get()
        student_class = self.entries['class_entry'].get()
        phone = self.entries['phone_entry'].get()
        annual_fee = self.entries['fee_entry'].get()
        
        if not all([name, father_name, student_class, phone, annual_fee]):
            messagebox.showwarning("Warning", "Please fill all fields!")
            return
        
        try:
            annual_fee = float(annual_fee)
        except ValueError:
            messagebox.showwarning("Warning", "Annual fee must be a number!")
            return
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO students (student_id, name, father_name, class, phone, admission_date, annual_fee, arrears)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, name, father_name, student_class, phone, datetime.now().strftime("%Y-%m-%d"), annual_fee, annual_fee))
            
            conn.commit()
            messagebox.showinfo("Success", f"Student {name} admitted successfully!\nID: {student_id}")
            
            self.clear_admission_form()
            self.refresh_students_list()
            self.load_student_ids()
            self.update_dashboard()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!")
        
        conn.close()
    
    def delete_student(self, student_id):
        # Confirm deletion
        result = messagebox.askyesno("Confirm Delete", 
                                     f"Are you sure you want to delete student with ID: {student_id}?\n\nThis will also delete all payment records for this student!",
                                     icon='warning')
        
        if result:
            conn = sqlite3.connect('school_fee_management.db')
            cursor = conn.cursor()
            
            # Delete payment records first (due to foreign key constraint)
            cursor.execute("DELETE FROM fee_payments WHERE student_id=?", (student_id,))
            # Delete student
            cursor.execute("DELETE FROM students WHERE student_id=?", (student_id,))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Student with ID {student_id} has been deleted!")
            self.refresh_students_list()
            self.load_student_ids()
            self.update_dashboard()
    
    def setup_fee_payment(self):
        main_frame = Frame(self.fee_payment_tab, bg=self.colors['light'])
        main_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=50)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="FEE PAYMENT SECTION", 
              font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=10)
        
        # Search Frame
        search_frame = LabelFrame(main_frame, text="Search Student", font=('Arial', 12, 'bold'),
                                  bg=self.colors['white'], fg=self.colors['primary'])
        search_frame.pack(pady=10, padx=20, fill='x')
        
        Label(search_frame, text="Search by ID or Name:", font=('Arial', 10), bg=self.colors['white']).pack(side=LEFT, padx=10)
        
        self.search_var = StringVar()
        self.search_entry = Entry(search_frame, textvariable=self.search_var, width=30, font=('Arial', 11))
        self.search_entry.pack(side=LEFT, padx=10)
        
        self.search_var.trace('w', lambda *args: self.search_students())
        
        # Search results listbox
        self.search_listbox = Listbox(search_frame, height=5, width=50, font=('Arial', 10))
        self.search_listbox.pack(side=LEFT, padx=10)
        self.search_listbox.bind('<<ListboxSelect>>', self.on_student_select)
        
        # Student info display
        self.student_info_frame = Frame(main_frame, bg=self.colors['white'], relief=GROOVE, bd=2)
        self.student_info_frame.pack(pady=10, padx=20, fill='x')
        
        self.student_info_label = Label(self.student_info_frame, text="No student selected", 
                                        font=('Arial', 12), bg=self.colors['white'], fg=self.colors['dark'], pady=15)
        self.student_info_label.pack()
        
        # Payment details Frame
        payment_frame = LabelFrame(main_frame, text="Payment Details", font=('Arial', 12, 'bold'),
                                   bg=self.colors['white'], fg=self.colors['primary'])
        payment_frame.pack(pady=10, padx=20, fill='x')
        
        fields = [
            ("Month:", "month_entry"),
            ("Installment No:", "installment_entry"),
            ("Amount (Rs.):", "amount_entry"),
            ("Account By:", "account_entry")
        ]
        
        self.payment_entries = {}
        for i, (label, key) in enumerate(fields):
            Label(payment_frame, text=label, font=('Arial', 11, 'bold'), bg=self.colors['white'],
                  fg=self.colors['primary']).grid(row=i, column=0, sticky='e', pady=10, padx=10)
            entry = Entry(payment_frame, width=30, font=('Arial', 11))
            entry.grid(row=i, column=1, pady=10, padx=10)
            self.payment_entries[key] = entry
        
        # Buttons
        button_frame = Frame(payment_frame, bg=self.colors['white'])
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        Button(button_frame, text="Process Payment", command=self.process_payment, 
               bg=self.colors['success'], fg='white', padx=30, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(button_frame, text="Print Receipt (PDF)", command=self.print_receipt_pdf, 
               bg=self.colors['warning'], fg='white', padx=30, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(button_frame, text="Clear", command=self.clear_payment_form, 
               bg=self.colors['danger'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
    
    def search_students(self):
        search_term = self.search_var.get().lower()
        if not search_term:
            self.search_listbox.delete(0, END)
            return
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, name FROM students WHERE student_id LIKE ? OR name LIKE ?", 
                      (f'%{search_term}%', f'%{search_term}%'))
        students = cursor.fetchall()
        conn.close()
        
        self.search_listbox.delete(0, END)
        for student in students:
            self.search_listbox.insert(END, f"{student[0]} - {student[1]}")
    
    def on_student_select(self, event):
        selection = self.search_listbox.curselection()
        if selection:
            selected = self.search_listbox.get(selection[0])
            student_id = selected.split(' - ')[0]
            
            conn = sqlite3.connect('school_fee_management.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name, father_name, annual_fee, arrears FROM students WHERE student_id=?", (student_id,))
            student = cursor.fetchone()
            conn.close()
            
            if student:
                self.current_student_id = student_id
                self.student_info_label.config(
                    text=f"Student ID: {student_id} | Name: {student[0]} | Father: {student[1]} | "
                         f"Annual Fee: Rs.{student[2]:,.2f} | Arrears: Rs.{student[3]:,.2f}",
                    font=('Arial', 11, 'bold'), fg=self.colors['success']
                )
    
    def clear_payment_form(self):
        for entry in self.payment_entries.values():
            entry.delete(0, END)
        self.student_info_label.config(text="No student selected", font=('Arial', 12), fg=self.colors['dark'])
        if hasattr(self, 'current_student_id'):
            delattr(self, 'current_student_id')
    
    def process_payment(self):
        if not hasattr(self, 'current_student_id'):
            messagebox.showwarning("Warning", "Please search and select a student first!")
            return
        
        month = self.payment_entries['month_entry'].get()
        installment = self.payment_entries['installment_entry'].get()
        amount = self.payment_entries['amount_entry'].get()
        account_by = self.payment_entries['account_entry'].get()
        
        if not all([month, installment, amount, account_by]):
            messagebox.showwarning("Warning", "Please fill all payment fields!")
            return
        
        try:
            amount = float(amount)
            installment = int(installment)
        except ValueError:
            messagebox.showwarning("Warning", "Amount must be number and installment must be integer!")
            return
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        # Get student details
        cursor.execute("SELECT name, father_name, arrears FROM students WHERE student_id=?", (self.current_student_id,))
        student = cursor.fetchone()
        
        if not student:
            messagebox.showerror("Error", "Student not found!")
            conn.close()
            return
        
        # Calculate new balance
        new_arrears = student[2] - amount
        receipt_no = f"REC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Insert payment record
        cursor.execute('''
            INSERT INTO fee_payments (receipt_no, student_id, student_name, father_name, month, 
                                     installment_no, amount, payment_date, balance, account_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (receipt_no, self.current_student_id, student[0], student[1], month, 
              installment, amount, datetime.now().strftime("%Y-%m-%d"), new_arrears, account_by))
        
        # Update student arrears and total paid
        cursor.execute("UPDATE students SET arrears=?, total_paid=total_paid+? WHERE student_id=?", 
                      (max(0, new_arrears), amount, self.current_student_id))
        
        conn.commit()
        
        # Get complete payment record for receipt
        cursor.execute('''
            SELECT receipt_no, student_id, student_name, father_name, month, 
                   installment_no, amount, payment_date, balance, account_by
            FROM fee_payments WHERE receipt_no=?
        ''', (receipt_no,))
        payment_record = cursor.fetchone()
        
        conn.close()
        
        self.current_receipt_data = payment_record
        messagebox.showinfo("Success", f"Payment processed successfully!\nReceipt No: {receipt_no}")
        
        # Clear payment form
        self.clear_payment_form()
        self.update_dashboard()
        self.refresh_students_list()
        
        # Automatically print receipt
        self.print_receipt_pdf()
    
    def print_receipt_pdf(self):
        if not self.current_receipt_data:
            messagebox.showwarning("Warning", "No payment to print receipt for!")
            return
        
        receipt_data = self.current_receipt_data
        filename = f"receipt_{receipt_data[0]}.pdf"
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(filename, pagesize=A4,
                                   leftMargin=15*mm, rightMargin=15*mm,
                                   topMargin=15*mm, bottomMargin=15*mm)
            
            story = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#2c3e50'),
                alignment=1,
                spaceAfter=5
            )
            
            header_style = ParagraphStyle(
                'Header',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#34495e'),
                alignment=1,
                spaceAfter=3
            )
            
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=1,
                spaceAfter=10
            )
            
            # School Header (on every receipt)
            story.append(Paragraph(self.school_info['name'], title_style))
            story.append(Paragraph(self.school_info['address'], header_style))
            story.append(Paragraph(f"Tel: {self.school_info['phone']} | Email: {self.school_info['email']}", subtitle_style))
            story.append(Paragraph(self.school_info['tagline'], subtitle_style))
            story.append(Spacer(1, 5))
            
            # Separator line
            story.append(Paragraph("-" * 80, styles['Normal']))
            story.append(Spacer(1, 5))
            
            story.append(Paragraph("FEE RECEIPT", title_style))
            story.append(Spacer(1, 10))
            
            # Create two receipts side by side
            receipts = []
            
            for copy_type, copy_color in [("SCHOOL COPY", colors.HexColor('#3498db')), ("STUDENT COPY", colors.HexColor('#27ae60'))]:
                # Receipt data with school name at top
                receipt_lines = [
                    [Paragraph(f"<b>{self.school_info['name']}</b>", styles['Normal'])],
                    [Paragraph(f"<b>{copy_type}</b>", styles['Normal'])],
                    [Spacer(1, 5)],
                    [Paragraph(f"<b>Receipt No:</b> {receipt_data[0]}", styles['Normal'])],
                    [Paragraph(f"<b>Date:</b> {receipt_data[7]}", styles['Normal'])],
                    [Paragraph(f"<b>Student ID:</b> {receipt_data[1]}", styles['Normal'])],
                    [Paragraph(f"<b>Student Name:</b> {receipt_data[2]}", styles['Normal'])],
                    [Paragraph(f"<b>Father Name:</b> {receipt_data[3]}", styles['Normal'])],
                    [Paragraph(f"<b>Month:</b> {receipt_data[4]}", styles['Normal'])],
                    [Paragraph(f"<b>Installment:</b> {receipt_data[5]}", styles['Normal'])],
                    [Paragraph(f"<b>Amount:</b> <font color='green'>Rs. {receipt_data[6]:,.0f}</font>", styles['Normal'])],
                    [Paragraph(f"<b>Balance:</b> Rs. {receipt_data[8]:,.0f}", styles['Normal'])],
                    [Paragraph(f"<b>Account By:</b> {receipt_data[9]}", styles['Normal'])],
                    [Spacer(1, 10)],
                    [Paragraph("<b>Authorized Signature:</b> _________________", styles['Normal'])],
                    [Paragraph(f"<b>Print Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])],
                ]
                
                table = Table(receipt_lines, colWidths=[85*mm])
                table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('TOPPADDING', (0, 0), (-1, -1), 3),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                    ('BACKGROUND', (0, 0), (-1, 0), copy_color),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('BACKGROUND', (0, 1), (-1, 1), copy_color),
                    ('TEXTCOLOR', (0, 1), (-1, 1), colors.white),
                ]))
                
                receipts.append(table)
            
            # Create two-column layout
            main_table = Table([receipts], colWidths=[85*mm, 85*mm])
            main_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            
            story.append(main_table)
            
            # Add footer
            story.append(Spacer(1, 20))
            story.append(Paragraph("Thank you for your contribution to quality education!", 
                                  ParagraphStyle('Footer', parent=styles['Normal'], alignment=1, fontSize=9, textColor=colors.HexColor('#7f8c8d'))))
            
            # Build PDF
            doc.build(story)
            messagebox.showinfo("Success", f"Receipt printed successfully!\nSaved as: {filename}")
            
            # Open PDF
            if os.name == 'nt':  # Windows
                os.startfile(filename)
            
            # Clear current receipt data after printing
            self.current_receipt_data = None
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to print receipt: {str(e)}")
    
    def setup_expenditure(self):
        main_frame = Frame(self.expenditure_tab, bg=self.colors['light'])
        main_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=50)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="EXPENDITURE MANAGEMENT", 
              font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=10)
        
        # Expenditure entries frame
        entries_frame = LabelFrame(main_frame, text="Add Expenditure Items", font=('Arial', 12, 'bold'),
                                   bg=self.colors['white'], fg=self.colors['primary'])
        entries_frame.pack(pady=10, padx=20, fill='x')
        
        # Add category dropdown
        category_frame = Frame(entries_frame, bg=self.colors['white'])
        category_frame.pack(pady=5)
        
        Label(category_frame, text="Category:", font=('Arial', 10, 'bold'), 
              bg=self.colors['white']).pack(side=LEFT, padx=5)
        
        self.expense_category = ttk.Combobox(category_frame, values=['Salary', 'Utilities', 'Maintenance', 'Stationery', 'Events', 'Other'], 
                                             width=20, font=('Arial', 10))
        self.expense_category.pack(side=LEFT, padx=5)
        self.expense_category.set('Other')
        
        # Canvas for scrolling
        canvas_frame = Frame(entries_frame, bg=self.colors['white'])
        canvas_frame.pack(fill='both', expand=True)
        
        canvas = Canvas(canvas_frame, bg=self.colors['white'], height=300)
        scrollbar = Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=self.colors['white'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.expenditure_entries = []
        for i in range(10):
            frame = Frame(scrollable_frame, bg=self.colors['white'])
            frame.pack(pady=5, padx=10, fill='x')
            
            Label(frame, text=f"Item {i+1}:", font=('Arial', 10, 'bold'), 
                  bg=self.colors['white'], width=8).pack(side=LEFT)
            
            desc_entry = Entry(frame, width=40, font=('Arial', 10))
            desc_entry.pack(side=LEFT, padx=5)
            
            Label(frame, text="Amount (Rs.):", font=('Arial', 10), 
                  bg=self.colors['white']).pack(side=LEFT, padx=5)
            
            amount_entry = Entry(frame, width=15, font=('Arial', 10))
            amount_entry.pack(side=LEFT, padx=5)
            
            self.expenditure_entries.append((desc_entry, amount_entry))
        
        button_frame = Frame(entries_frame, bg=self.colors['white'])
        button_frame.pack(pady=10)
        
        Button(button_frame, text="Add Expenditures", command=self.add_expenditures, 
               bg=self.colors['success'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=5)
        
        Button(button_frame, text="Export to PDF", command=self.export_expenditure_pdf, 
               bg=self.colors['warning'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=5)
        
        Button(button_frame, text="Clear All", command=self.clear_expenditure_form, 
               bg=self.colors['danger'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=5)
        
        # Expenditure summary
        summary_frame = LabelFrame(main_frame, text="Expenditure Statement", font=('Arial', 12, 'bold'),
                                   bg=self.colors['white'], fg=self.colors['primary'])
        summary_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        self.expenditure_summary = Text(summary_frame, height=12, width=80, font=('Arial', 10))
        self.expenditure_summary.pack(pady=10, padx=10, fill='both', expand=True)
        
        Button(summary_frame, text="Refresh Summary", command=self.refresh_expenditure_summary, 
               bg=self.colors['info'], fg='white', padx=20).pack(pady=5)
        
        self.refresh_expenditure_summary()
    
    def clear_expenditure_form(self):
        for desc_entry, amount_entry in self.expenditure_entries:
            desc_entry.delete(0, END)
            amount_entry.delete(0, END)
    
    def add_expenditures(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        category = self.expense_category.get()
        added = 0
        
        for desc_entry, amount_entry in self.expenditure_entries:
            description = desc_entry.get()
            amount = amount_entry.get()
            
            if description and amount:
                try:
                    amount = float(amount)
                    cursor.execute('''
                        INSERT INTO expenditures (description, amount, date, category)
                        VALUES (?, ?, ?, ?)
                    ''', (description, amount, datetime.now().strftime("%Y-%m-%d"), category))
                    added += 1
                    desc_entry.delete(0, END)
                    amount_entry.delete(0, END)
                except ValueError:
                    messagebox.showwarning("Warning", f"Invalid amount for {description}")
        
        conn.commit()
        conn.close()
        
        if added > 0:
            messagebox.showinfo("Success", f"{added} expenditure(s) added successfully!")
            self.refresh_expenditure_summary()
            self.update_dashboard()
        else:
            messagebox.showwarning("Warning", "No valid expenditure entries found!")
    
    def refresh_expenditure_summary(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT description, amount, date, category FROM expenditures ORDER BY date DESC LIMIT 50")
        expenditures = cursor.fetchall()
        conn.close()
        
        self.expenditure_summary.delete(1.0, END)
        self.expenditure_summary.insert(1.0, "="*90 + "\n")
        self.expenditure_summary.insert(END, f"{self.school_info['name']} - EXPENDITURE STATEMENT\n")
        self.expenditure_summary.insert(END, "="*90 + "\n")
        self.expenditure_summary.insert(END, f"{'Date':<12} {'Category':<15} {'Description':<40} {'Amount':>15}\n")
        self.expenditure_summary.insert(END, "-"*90 + "\n")
        
        total = 0
        category_totals = {}
        
        for exp in expenditures:
            self.expenditure_summary.insert(END, f"{exp[2]:<12} {exp[3]:<15} {exp[0]:<40} Rs.{exp[1]:>12,.2f}\n")
            total += exp[1]
            category_totals[exp[3]] = category_totals.get(exp[3], 0) + exp[1]
        
        self.expenditure_summary.insert(END, "-"*90 + "\n")
        self.expenditure_summary.insert(END, f"{'Total Expenditure:':<67} Rs.{total:>12,.2f}\n")
        
        if category_totals:
            self.expenditure_summary.insert(END, "\n" + "="*90 + "\n")
            self.expenditure_summary.insert(END, "CATEGORY WISE SUMMARY:\n")
            self.expenditure_summary.insert(END, "-"*90 + "\n")
            for category, cat_total in sorted(category_totals.items()):
                self.expenditure_summary.insert(END, f"{category:<20} Rs.{cat_total:>12,.2f}\n")
        
        self.expenditure_summary.insert(END, "="*90 + "\n")
        
        # Store for PDF export
        self.current_expenditures = expenditures
        self.total_expenditure_amount = total
        self.category_totals = category_totals
    
    def export_expenditure_pdf(self):
        if not hasattr(self, 'current_expenditures') or not self.current_expenditures:
            messagebox.showwarning("Warning", "No expenditure data to export!")
            return
        
        filename = f"expenditure_statement_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, alignment=1, spaceAfter=5)
            header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=11, alignment=1, spaceAfter=3)
            
            story.append(Paragraph(self.school_info['name'], title_style))
            story.append(Paragraph(self.school_info['address'], header_style))
            story.append(Paragraph("EXPENDITURE STATEMENT", title_style))
            story.append(Spacer(1, 20))
            
            # Expenditure data table
            data = [['Date', 'Category', 'Description', 'Amount (Rs.)']]
            for exp in self.current_expenditures:
                data.append([exp[2], exp[3], exp[0], f"{exp[1]:,.2f}"])
            
            # Add total row
            data.append(['', '', 'TOTAL', f"{self.total_expenditure_amount:,.2f}"])
            
            table = Table(data, colWidths=[40*mm, 35*mm, 70*mm, 40*mm])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -2), 1, colors.black),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f39c12')),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(table)
            
            # Add category summary
            if hasattr(self, 'category_totals') and self.category_totals:
                story.append(Spacer(1, 20))
                story.append(Paragraph("<b>CATEGORY WISE SUMMARY</b>", styles['Heading2']))
                
                cat_data = [['Category', 'Total Amount (Rs.)']]
                for category, cat_total in sorted(self.category_totals.items()):
                    cat_data.append([category, f"{cat_total:,.2f}"])
                
                cat_table = Table(cat_data, colWidths=[80*mm, 80*mm])
                cat_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ]))
                
                story.append(cat_table)
            
            # Build PDF
            doc.build(story)
            messagebox.showinfo("Success", f"Expenditure statement exported successfully!\nSaved as: {filename}")
            
            # Open PDF
            if os.name == 'nt':  # Windows
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export PDF: {str(e)}")
    
    def setup_students_list(self):
        main_frame = Frame(self.students_tab, bg=self.colors['light'])
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=50)
        title_frame.pack(fill='x', pady=(0, 10))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="STUDENTS LIST", 
              font=('Arial', 16, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=10)
        
        # Treeview for students with Delete button column
        columns = ('ID', 'Name', 'Father Name', 'Class', 'Phone', 'Annual Fee', 'Paid', 'Arrears', 'Action')
        self.students_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.students_tree.heading(col, text=col)
            if col == 'Action':
                self.students_tree.column(col, width=80)
            else:
                self.students_tree.column(col, width=120)
        
        self.students_tree.pack(fill='both', expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(main_frame, orient=VERTICAL, command=self.students_tree.yview)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        
        # Bind double-click to delete
        self.students_tree.bind('<Double-Button-1>', self.on_tree_double_click)
        
        button_frame = Frame(main_frame, bg=self.colors['light'])
        button_frame.pack(pady=10)
        
        Button(button_frame, text="Refresh List", command=self.refresh_students_list, 
               bg=self.colors['success'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(button_frame, text="Export to Excel", command=self.export_students_excel, 
               bg=self.colors['info'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        self.refresh_students_list()
    
    def export_students_excel(self):
        """Export students list to CSV/Excel format"""
        filename = f"students_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            conn = sqlite3.connect('school_fee_management.db')
            cursor = conn.cursor()
            cursor.execute("SELECT student_id, name, father_name, class, phone, annual_fee, total_paid, arrears FROM students")
            students = cursor.fetchall()
            conn.close()
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("ID,Name,Father Name,Class,Phone,Annual Fee,Total Paid,Arrears\n")
                for student in students:
                    f.write(f"{student[0]},{student[1]},{student[2]},{student[3]},{student[4]},{student[5]},{student[6]},{student[7]}\n")
            
            messagebox.showinfo("Success", f"Students list exported successfully!\nSaved as: {filename}")
            
            if os.name == 'nt':  # Windows
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def on_tree_double_click(self, event):
        selected = self.students_tree.selection()
        if selected:
            student_id = self.students_tree.item(selected[0])['values'][0]
            self.delete_student(student_id)
    
    def refresh_students_list(self):
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, name, father_name, class, phone, annual_fee, total_paid, arrears FROM students ORDER BY name")
        students = cursor.fetchall()
        conn.close()
        
        for student in students:
            # Format currency values
            values = list(student[:5]) + [f"Rs.{student[5]:,.0f}", f"Rs.{student[6]:,.0f}", f"Rs.{student[7]:,.0f}", "🗑 Delete"]
            self.students_tree.insert('', END, values=values, tags=(student[0],))
        
        # Configure tag for delete button
        self.students_tree.tag_configure('delete', foreground='red')
    
    def setup_statements(self):
        main_frame = Frame(self.statements_tab, bg=self.colors['light'])
        main_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=50)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="STUDENT FEE STATEMENT", 
              font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=10)
        
        # Student selection
        select_frame = Frame(main_frame, bg=self.colors['white'], relief=GROOVE, bd=2)
        select_frame.pack(pady=10, padx=20, fill='x')
        
        Label(select_frame, text="Select Student:", font=('Arial', 12, 'bold'), 
              bg=self.colors['white'], fg=self.colors['primary']).pack(side=LEFT, padx=10, pady=10)
        
        self.statement_student_var = StringVar()
        self.statement_combo = ttk.Combobox(select_frame, textvariable=self.statement_student_var, 
                                            width=40, font=('Arial', 11))
        self.statement_combo.pack(side=LEFT, padx=10)
        
        Button(select_frame, text="Show Statement", command=self.show_student_statement, 
               bg=self.colors['info'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        Button(select_frame, text="Print Statement", command=self.print_statement_pdf, 
               bg=self.colors['warning'], fg='white', padx=20, font=('Arial', 10, 'bold')).pack(side=LEFT, padx=10)
        
        # Statement display
        self.statement_text = Text(main_frame, height=20, width=100, font=('Courier', 10))
        self.statement_text.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Load student IDs
        self.load_student_ids()
    
    def load_student_ids(self):
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, name FROM students ORDER BY name")
        students = cursor.fetchall()
        conn.close()
        
        self.statement_combo['values'] = [f"{s[0]} - {s[1]}" for s in students]
    
    def show_student_statement(self):
        selection = self.statement_combo.get()
        if not selection:
            messagebox.showwarning("Warning", "Please select a student!")
            return
        
        student_id = selection.split(' - ')[0]
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        # Get student details
        cursor.execute("SELECT name, father_name, annual_fee, total_paid, arrears FROM students WHERE student_id=?", (student_id,))
        student = cursor.fetchone()
        
        # Get payment history
        cursor.execute('''
            SELECT receipt_no, month, installment_no, amount, payment_date, balance
            FROM fee_payments WHERE student_id=?
            ORDER BY payment_date DESC
        ''', (student_id,))
        payments = cursor.fetchall()
        
        conn.close()
        
        self.current_statement_student_id = student_id
        self.current_statement_data = (student, payments)
        
        self.statement_text.delete(1.0, END)
        self.statement_text.insert(1.0, "="*100 + "\n")
        self.statement_text.insert(END, f"{self.school_info['name']}\n")
        self.statement_text.insert(END, f"{self.school_info['address']}\n")
        self.statement_text.insert(END, "="*100 + "\n")
        self.statement_text.insert(END, f"FEE STATEMENT FOR: {student[0]} (ID: {student_id})\n")
        self.statement_text.insert(END, f"Father Name: {student[1]}\n")
        self.statement_text.insert(END, f"Annual Fee: Rs. {student[2]:,.2f}\n")
        self.statement_text.insert(END, f"Total Paid: Rs. {student[3]:,.2f}\n")
        self.statement_text.insert(END, f"Remaining Arrears: Rs. {student[4]:,.2f}\n")
        self.statement_text.insert(END, "="*100 + "\n\n")
        
        self.statement_text.insert(END, "PAYMENT HISTORY:\n")
        self.statement_text.insert(END, "-"*100 + "\n")
        self.statement_text.insert(END, f"{'Receipt No':<20} {'Month':<12} {'Inst No':<10} {'Amount':<12} {'Date':<12} {'Balance':<12}\n")
        self.statement_text.insert(END, "-"*100 + "\n")
        
        for payment in payments:
            self.statement_text.insert(END, f"{payment[0]:<20} {payment[1]:<12} {payment[2]:<10} Rs.{payment[3]:<9,.2f} {payment[4]:<12} Rs.{payment[5]:<9,.2f}\n")
        
        if not payments:
            self.statement_text.insert(END, "No payments recorded yet.\n")
    
    def print_statement_pdf(self):
        if not hasattr(self, 'current_statement_data'):
            messagebox.showwarning("Warning", "Please generate a statement first!")
            return
        
        student, payments = self.current_statement_data
        filename = f"statement_{self.current_statement_student_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, alignment=1, spaceAfter=5)
            header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=11, alignment=1, spaceAfter=3)
            
            story.append(Paragraph(self.school_info['name'], title_style))
            story.append(Paragraph(self.school_info['address'], header_style))
            story.append(Paragraph("STUDENT FEE STATEMENT", title_style))
            story.append(Spacer(1, 20))
            
            # Student info
            info_data = [
                [f"<b>Student Name:</b> {student[0]}", f"<b>Student ID:</b> {self.current_statement_student_id}"],
                [f"<b>Father Name:</b> {student[1]}", f"<b>Annual Fee:</b> Rs. {student[2]:,.2f}"],
                [f"<b>Total Paid:</b> Rs. {student[3]:,.2f}", f"<b>Arrears:</b> Rs. {student[4]:,.2f}"]
            ]
            
            info_table = Table(info_data, colWidths=[100*mm, 80*mm])
            info_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 20))
            
            # Payment history
            story.append(Paragraph("<b>PAYMENT HISTORY</b>", styles['Heading2']))
            
            payment_data = [['Receipt No', 'Month', 'Inst No', 'Amount (Rs.)', 'Date', 'Balance (Rs.)']]
            for payment in payments:
                payment_data.append([
                    payment[0], payment[1], str(payment[2]), 
                    f"{payment[3]:,.2f}", payment[4], f"{payment[5]:,.2f}"
                ])
            
            payment_table = Table(payment_data, colWidths=[35*mm, 30*mm, 20*mm, 30*mm, 30*mm, 30*mm])
            payment_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            
            story.append(payment_table)
            
            # Add footer
            story.append(Spacer(1, 30))
            story.append(Paragraph("This is a computer generated statement.", 
                                  ParagraphStyle('Footer', parent=styles['Normal'], alignment=1, fontSize=9, textColor=colors.HexColor('#7f8c8d'))))
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                                  ParagraphStyle('Footer', parent=styles['Normal'], alignment=1, fontSize=8, textColor=colors.HexColor('#95a5a6'))))
            
            doc.build(story)
            messagebox.showinfo("Success", f"Statement printed successfully!\nSaved as: {filename}")
            
            if os.name == 'nt':  # Windows
                os.startfile(filename)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to print statement: {str(e)}")
    
    def setup_reports(self):
        """New reports tab for comprehensive reporting"""
        main_frame = Frame(self.reports_tab, bg=self.colors['light'])
        main_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Title
        title_frame = Frame(main_frame, bg=self.colors['primary'], height=50)
        title_frame.pack(fill='x', pady=(0, 20))
        title_frame.pack_propagate(False)
        
        Label(title_frame, text="COMPREHENSIVE REPORTS", 
              font=('Arial', 18, 'bold'), bg=self.colors['primary'], fg=self.colors['white']).pack(pady=10)
        
        # Report options
        reports_frame = Frame(main_frame, bg=self.colors['white'], relief=GROOVE, bd=2)
        reports_frame.pack(pady=10, padx=50, fill='both', expand=True)
        
        # Monthly Collection Report
        monthly_frame = LabelFrame(reports_frame, text="Monthly Fee Collection Report", 
                                   font=('Arial', 12, 'bold'), bg=self.colors['white'])
        monthly_frame.pack(pady=10, padx=20, fill='x')
        
        Label(monthly_frame, text="Select Month:", font=('Arial', 10), bg=self.colors['white']).pack(side=LEFT, padx=10, pady=10)
        self.report_month = ttk.Combobox(monthly_frame, values=['January', 'February', 'March', 'April', 'May', 'June', 
                                                                'July', 'August', 'September', 'October', 'November', 'December'],
                                         width=15, font=('Arial', 10))
        self.report_month.pack(side=LEFT, padx=10)
        self.report_month.set(datetime.now().strftime('%B'))
        
        Label(monthly_frame, text="Year:", font=('Arial', 10), bg=self.colors['white']).pack(side=LEFT, padx=10)
        self.report_year = ttk.Combobox(monthly_frame, values=[str(y) for y in range(2020, 2031)], width=8, font=('Arial', 10))
        self.report_year.pack(side=LEFT, padx=10)
        self.report_year.set(str(datetime.now().year))
        
        Button(monthly_frame, text="Generate Monthly Report", command=self.generate_monthly_report, 
               bg=self.colors['info'], fg='white', padx=20).pack(side=LEFT, padx=20, pady=10)
        
        Button(monthly_frame, text="Export PDF", command=self.export_monthly_report_pdf, 
               bg=self.colors['warning'], fg='white', padx=20).pack(side=LEFT, padx=10, pady=10)
        
        # Report display area
        self.report_text = Text(main_frame, height=15, width=80, font=('Courier', 10))
        self.report_text.pack(pady=20, padx=20, fill='both', expand=True)
    
    def generate_monthly_report(self):
        month = self.report_month.get()
        year = self.report_year.get()
        
        conn = sqlite3.connect('school_fee_management.db')
        cursor = conn.cursor()
        
        # Get payments for the selected month and year
        cursor.execute('''
            SELECT receipt_no, student_name, amount, payment_date, account_by 
            FROM fee_payments 
            WHERE month=? AND strftime('%Y', payment_date)=?
            ORDER BY payment_date
        ''', (month, year))
        payments = cursor.fetchall()
        
        # Get total collections
        cursor.execute('''
            SELECT SUM(amount) 
            FROM fee_payments 
            WHERE month=? AND strftime('%Y', payment_date)=?
        ''', (month, year))
        total_collected = cursor.fetchone()[0] or 0
        
        # Get expenditures for the month
        cursor.execute('''
            SELECT SUM(amount) 
            FROM expenditures 
            WHERE strftime('%Y', date)=? AND strftime('%m', date)=?
        ''', (year, f"{datetime.strptime(month, '%B').month:02d}"))
        total_expenses = cursor.fetchone()[0] or 0
        
        conn.close()
        
        self.current_monthly_report = (payments, total_collected, total_expenses, month, year)
        
        # Display report
        self.report_text.delete(1.0, END)
        self.report_text.insert(1.0, "="*80 + "\n")
        self.report_text.insert(END, f"{self.school_info['name']}\n")
        self.report_text.insert(END, f"MONTHLY COLLECTION REPORT - {month} {year}\n")
        self.report_text.insert(END, "="*80 + "\n\n")
        
        self.report_text.insert(END, f"{'Receipt No':<20} {'Student Name':<30} {'Amount':<15} {'Date':<12}\n")
        self.report_text.insert(END, "-"*80 + "\n")
        
        for payment in payments:
            self.report_text.insert(END, f"{payment[0]:<20} {payment[1]:<30} Rs.{payment[2]:<12,.2f} {payment[3]:<12}\n")
        
        self.report_text.insert(END, "-"*80 + "\n")
        self.report_text.insert(END, f"{'Total Collections:':<50} Rs.{total_collected:>12,.2f}\n")
        self.report_text.insert(END, f"{'Total Expenses:':<50} Rs.{total_expenses:>12,.2f}\n")
        self.report_text.insert(END, f"{'Net Profit/Loss:':<50} Rs.{(total_collected - total_expenses):>12,.2f}\n")
        self.report_text.insert(END, "="*80 + "\n")
    
    def export_monthly_report_pdf(self):
        if not hasattr(self, 'current_monthly_report'):
            messagebox.showwarning("Warning", "Please generate a monthly report first!")
            return
        
        payments, total_collected, total_expenses, month, year = self.current_monthly_report
        filename = f"monthly_report_{month}_{year}.pdf"
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, alignment=1, spaceAfter=5)
            
            story.append(Paragraph(self.school_info['name'], title_style))
            story.append(Paragraph(f"MONTHLY COLLECTION REPORT - {month} {year}", title_style))
            story.append(Spacer(1, 20))
            
            # Payment data table
            data = [['Receipt No', 'Student Name', 'Amount (Rs.)', 'Date']]
            for payment in payments:
                data.append([payment[0], payment[1], f"{payment[2]:,.2f}", payment[3]])
            
            # Add summary row
            data.append(['', 'TOTAL', f"{total_collected:,.2f}", ''])
            data.append(['', 'EXPENSES', f"{total_expenses:,.2f}", ''])
            data.append(['', 'NET PROFIT', f"{(total_collected - total_expenses):,.2f}", ''])
            
            table = Table(data, colWidths=[40*mm, 60*mm, 40*mm, 40*mm])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -4), 1, colors.black),
                ('BACKGROUND', (0, -3), (-1, -1), colors.HexColor('#f39c12')),
                ('TEXTCOLOR', (0, -3), (-1, -1), colors.white),
                ('FONTNAME', (0, -3), (-1, -1), 'Helvetica-Bold'),
            ]))
            
            story.append(table)
            
            doc.build(story)
            messagebox.showinfo("Success", f"Monthly report exported successfully!\nSaved as: {filename}")
            
            if os.name == 'nt':
                os.startfile(filename)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")

def main():
    root = Tk()
    app = SchoolFeeManagementSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()
