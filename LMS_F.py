import tkinter as tk
from tkinter import ttk, messagebox, Toplevel
from PIL import Image, ImageTk
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import random
import os

# ---------------------- DATA CLASSES ----------------------

class Course:
    GRADE_MAP = {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
                 "C+": 2.3, "C": 2.0, "C-": 1.7, "D": 1.0, "F": 0.0}

    def __init__(self, name, marks, credits=3.0):
        self.name = name
        self.marks = marks
        self.credits = credits
        self.grade, self.grade_points = self.compute_grade_points()

    def compute_grade_points(self):
        m = self.marks
        if m >= 85: grade = "A"
        elif m >= 80: grade = "A-"
        elif m >= 75: grade = "B+"
        elif m >= 70: grade = "B"
        elif m >= 65: grade = "B-"
        elif m >= 61: grade = "C+"
        elif m >= 58: grade = "C"
        elif m >= 55: grade = "C-"
        elif m >= 50: grade = "D"
        else: grade = "F"
        return grade, Course.GRADE_MAP[grade]


class Semester:
    def __init__(self, name):
        self.name = name
        self.courses = []

    def add_course(self, course):
        self.courses.append(course)

    def compute_gpa(self):
        if not self.courses:
            return 0.0
        total_points = sum(c.grade_points * c.credits for c in self.courses)
        total_credits = sum(c.credits for c in self.courses)
        return round(total_points / total_credits, 2)


class Student:
    def __init__(self, name, student_id, phone, mobile, email, guardian, semester):
        self.name = name
        self.student_id = student_id
        self.phone = phone
        self.mobile = mobile
        self.email = email
        self.guardian = guardian
        self.semester = semester
        self.semesters = {}

    def add_semester(self, semester_obj):
        self.semesters[semester_obj.name] = semester_obj


# ---------------------- LMS MODEL ----------------------

class LMSModel:
    def __init__(self):
        self.students = []

    def add_student(self, s):
        self.students.append(s)

    def get_student_by_id_or_name(self, query):
        q = query.lower().strip()
        for s in self.students:
            if q in s.name.lower() or q in s.student_id.lower():
                return s
        return None


# ---------------------- MAIN APP ----------------------

class LMSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎓 Mini-LMS Student Portal")
        self.root.geometry("1200x800")
        self.root.configure(bg="#E9F0FA")

        self.model = LMSModel()
        self.setup_style()
        self.create_header()
        self.create_notebook()
        self.load_preloaded_students()

    # -------------------- Styling --------------------
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#E9F0FA", font=("Arial", 11))
        style.configure("TButton", font=("Arial", 10, "bold"), padding=6, relief="flat",
                        background="#2C3E50", foreground="white")
        style.map("TButton", background=[("active", "#3498DB")])
        style.configure("Treeview", font=("Arial", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                        background="#2980B9", foreground="white")

    # -------------------- Header --------------------
    def create_header(self):
        tk.Label(self.root, text="📘 Learning Management System (Mini-LMS)",
                 bg="#2980B9", fg="white", font=("Helvetica", 20, "bold"), pady=10).pack(fill="x")

    # -------------------- Notebook Tabs --------------------
    def create_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        # Dashboard Tab
        dashboard = ttk.Frame(self.notebook)
        self.notebook.add(dashboard, text="🏠 Dashboard")
        self.create_dashboard_tab(dashboard)

        # Student Info Tab
        self.student_info_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.student_info_tab, text="👩‍🎓 Student Info")
        self.create_student_info_tab()

    # -------------------- Dashboard Tab --------------------
    def create_dashboard_tab(self, frame):
        try:
            img = Image.open("banner.jpg")
            img = img.resize((1150, 350))
            self.banner_img = ImageTk.PhotoImage(img)
            banner_label = tk.Label(frame, image=self.banner_img)
            banner_label.pack(pady=10)
        except:
            tk.Label(frame, text="(Banner image missing: place 'banner.jpg' in same folder)",
                     bg="#E9F0FA", fg="red").pack(pady=20)

        tk.Label(frame, text="Welcome to the Mini-LMS Student Portal 🎓",
                 bg="#E9F0FA", fg="#2C3E50", font=("Helvetica", 20, "bold")).pack(pady=10)
        tk.Label(frame, text="Manage student records, compute GPA/CGPA, and generate professional marksheets easily!",
                 bg="#E9F0FA", fg="#34495E", font=("Arial", 13)).pack(pady=5)

    # -------------------- Student Info Tab --------------------
    def create_student_info_tab(self):
        frame = self.student_info_tab

        # Add Student Form
        add_frame = ttk.LabelFrame(frame, text="Add New Student", padding=10)
        add_frame.pack(fill="x", padx=10, pady=10)

        self.add_vars = {v: tk.StringVar() for v in ("name", "id", "phone", "mobile", "email", "guardian", "semester")}
        labels = ["Name", "Student ID", "Phone", "Mobile", "Email", "Guardian", "Semester (1-5)"]
        for i, lab in enumerate(labels):
            ttk.Label(add_frame, text=lab + ":").grid(row=i // 3, column=(i % 3) * 2, padx=5, pady=5, sticky="w")
            ttk.Entry(add_frame, textvariable=self.add_vars[list(self.add_vars.keys())[i]], width=25).grid(
                row=i // 3, column=(i % 3) * 2 + 1, padx=5, pady=5)

        ttk.Button(add_frame, text="➕ Add Student", command=self.add_student).grid(row=3, column=0, columnspan=6, pady=8)

        # Search Bar
        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", padx=10, pady=10)
        ttk.Label(search_frame, text="🔍 Search Student (Name/ID):").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var, width=30).pack(side="left", padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_student).pack(side="left", padx=5)
        ttk.Button(search_frame, text="Show All", command=self.refresh_student_table).pack(side="left", padx=5)

        # Table
        self.tree = ttk.Treeview(frame, columns=("id", "name", "email", "mobile", "semester"), show="headings")
        for col, text in zip(("id", "name", "email", "mobile", "semester"),
                             ("Student ID", "Name", "Email", "Mobile", "Semester")):
            self.tree.heading(col, text=text)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self.open_student_details)

    def add_student(self):
        try:
            name = self.add_vars["name"].get().strip()
            sid = self.add_vars["id"].get().strip()
            phone = self.add_vars["phone"].get().strip()
            mobile = self.add_vars["mobile"].get().strip()
            email = self.add_vars["email"].get().strip()
            guardian = self.add_vars["guardian"].get().strip()
            sem_no = int(self.add_vars["semester"].get())

            if not name or not sid:
                messagebox.showerror("Error", "Name and ID are required.")
                return

            s = self.create_student_with_semesters(name, sid, phone, mobile, email, guardian, sem_no)
            self.model.add_student(s)
            self.refresh_student_table()
            messagebox.showinfo("Success", f"Student '{name}' added successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh_student_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for s in self.model.students:
            self.tree.insert("", "end", values=(s.student_id, s.name, s.email, s.mobile, f"{s.semester}th"))

    def search_student(self):
        q = self.search_var.get().strip()
        for i in self.tree.get_children():
            self.tree.delete(i)
        for s in self.model.students:
            if q.lower() in s.name.lower() or q.lower() in s.student_id.lower():
                self.tree.insert("", "end", values=(s.student_id, s.name, s.email, s.mobile, f"{s.semester}th"))
        if not self.tree.get_children():
            messagebox.showinfo("Not Found", "No student found with this Name or ID.")

    def open_student_details(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        student_id = self.tree.item(selected[0])["values"][0]
        s = self.model.get_student_by_id_or_name(student_id)
        if s:
            self.show_student_detail_window(s)

    def show_student_detail_window(self, s):
        win = Toplevel(self.root)
        win.title(f"📋 Student Details - {s.name}")
        win.geometry("850x600")
        win.configure(bg="#F8F9FA")

        info_frame = ttk.LabelFrame(win, text="Student Info", padding=10)
        info_frame.pack(fill="x", padx=10, pady=10)
        info = [
            ("Name", s.name), ("Student ID", s.student_id), ("Semester", s.semester),
            ("Phone", s.phone), ("Mobile", s.mobile), ("Email", s.email), ("Guardian", s.guardian)
        ]
        for i, (label, val) in enumerate(info):
            ttk.Label(info_frame, text=f"{label}: {val}", font=("Arial", 11)).grid(row=i, column=0, sticky="w", pady=2)

        sem_frame = ttk.LabelFrame(win, text="Semester Details", padding=10)
        sem_frame.pack(fill="both", expand=True, padx=10, pady=10)
        tree = ttk.Treeview(sem_frame, columns=("sem", "course", "marks", "grade", "gpa"), show="headings")
        for col in ("sem", "course", "marks", "grade", "gpa"):
            tree.heading(col, text=col.capitalize())
        tree.pack(fill="both", expand=True)

        for sem_name, sem in s.semesters.items():
            for c in sem.courses:
                tree.insert("", "end", values=(sem_name, c.name, c.marks, c.grade, sem.compute_gpa()))

        ttk.Button(win, text="📄 Generate Grade Sheet PDF",
                   command=lambda: self.generate_grade_sheet_pdf(s)).pack(pady=5)
        ttk.Button(win, text="📚 Generate Marksheet PDF",
                   command=lambda: self.generate_marksheet_pdf(s)).pack(pady=5)

    # -------------------- Preload Students --------------------
    def load_preloaded_students(self):
        names = ["Ali", "Sara", "Usman", "Hina", "Adeel", "Fatima", "Bilal", "Aisha", "Kashif", "Zara"]
        semesters = [5, 5, 5, 5, 3, 3, 3, 1, 1, 1]
        for i, (name, sem_no) in enumerate(zip(names, semesters), start=1):
            s = self.create_student_with_semesters(
                name, f"STU{i:03d}", f"0423{i}5555", f"03{i:09d}",
                f"{name.lower()}@example.com", f"Guardian {name}", sem_no)
            self.model.add_student(s)
        self.refresh_student_table()

    def create_student_with_semesters(self, name, sid, phone, mobile, email, guardian, current_sem):
        cs_subjects = [
            ["Programming Fundamentals", "ICT", "Applied Physics", "English Composition", "Calculus"],
            ["Object Oriented Programming", "Discrete Mathematics", "Database Systems", "Communication Skills", "Operating Systems"],
            ["Data Structures & Algorithms", "Computer Architecture", "Probability & Statistics", "Technical Writing", "Software Engineering"],
            ["Web Technologies", "Computer Networks", "Design & Analysis of Algorithms", "Artificial Intelligence", "Numerical Computing"],
            ["Machine Learning", "Mobile App Development", "Computer Graphics", "Information Security", "Data Science"]
        ]
        s = Student(name, sid, phone, mobile, email, guardian, current_sem)
        for sem in range(1, current_sem + 1):
            sem_obj = Semester(f"Semester {sem}")
            for sub in cs_subjects[sem - 1]:
                marks = random.randint(60, 95)
                sem_obj.add_course(Course(sub, marks))
            s.add_semester(sem_obj)
        return s

    # -------------------- PDF Generation --------------------
    def generate_grade_sheet_pdf(self, s):
        latest_sem = f"Semester {s.semester}"
        sem = s.semesters.get(latest_sem)
        filename = f"{s.student_id}_{latest_sem}_GradeSheet.pdf"
        pdf = canvas.Canvas(filename, pagesize=A4)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(150, 800, f"Grade Sheet - {latest_sem}")
        pdf.setFont("Helvetica", 12)
        y = 770
        pdf.drawString(100, y, f"Name: {s.name}   ID: {s.student_id}")
        y -= 30
        for c in sem.courses:
            pdf.drawString(100, y, f"{c.name:25} Marks: {c.marks:3}  Grade: {c.grade}")
            y -= 20
        pdf.drawString(100, y - 20, f"Semester GPA: {sem.compute_gpa()}")
        pdf.save()
        messagebox.showinfo("PDF Created", f"{filename} generated successfully!")

    def generate_marksheet_pdf(self, s):
        filename = f"{s.student_id}_Marksheet.pdf"
        pdf = canvas.Canvas(filename, pagesize=A4)
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(180, 800, f"Complete Marksheet - {s.name}")
        pdf.setFont("Helvetica", 12)
        y = 770
        pdf.drawString(100, y, f"Student ID: {s.student_id}")
        y -= 30
        cgpa_sum, cgpa_count = 0, 0
        for sem_name, sem in s.semesters.items():
            pdf.setFont("Helvetica-Bold", 13)
            pdf.drawString(100, y, f"{sem_name}")
            y -= 20
            pdf.setFont("Helvetica", 12)
            for c in sem.courses:
                pdf.drawString(120, y, f"{c.name:25} Marks: {c.marks} Grade: {c.grade}")
                y -= 20
            gpa = sem.compute_gpa()
            cgpa_sum += gpa
            cgpa_count += 1
            pdf.drawString(120, y, f"GPA: {gpa}")
            y -= 30
        final_cgpa = round(cgpa_sum / cgpa_count, 2)
        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(100, y, f"Final CGPA: {final_cgpa}")
        pdf.save()
        messagebox.showinfo("PDF Created", f"{filename} generated successfully!")


# ---------------------- RUN APP ----------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = LMSApp(root)
    root.mainloop()
