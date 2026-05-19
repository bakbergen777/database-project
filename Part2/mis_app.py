"""SCUT - Computer Science College MIS  (Part II of the experiment).

A self-contained Tkinter desktop application that satisfies every
requirement listed in the assignment:

    * Student / Course / Choose / Teacher records can be inserted,
      modified and deleted.
    * Information about a student and the courses she/he chose can be
      queried by Student-ID or Name.
    * The score of a course chosen by a student can be queried by
      Student-Name (or ID) and Course-Name (or ID).
    * Information about Course / Choose can be queried by Course-Name
      or Course-ID.
    * Information about Teacher / the courses she/he teaches can be
      queried by Teacher-Name or ID.
    * Average scores can be computed for one student, all students,
      students in the same class, or one course.
    * Three authority levels (admin / teacher / student) - exactly the
      permissions required by the specification:
            - student  : read-only;
            - admin    : may modify Student / Course / Choose, but
                         CANNOT modify a Score;
            - teacher  : may modify a Score (and only the Score).

Run:                python  mis_app.py
First-time set-up:  python  database.py     (creates scut_mis.db with
                                             sample data and demo users)
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

import database as db


# --------------------------------------------------------------------------- #
#  Login dialog                                                               #
# --------------------------------------------------------------------------- #

class LoginDialog(tk.Toplevel):
    """Modal username/password dialog. Returns the user dict on success."""

    def __init__(self, master: tk.Tk):
        super().__init__(master)
        self.title("SCUT-CS MIS  -  Sign in")
        self.geometry("340x230")
        self.resizable(False, False)
        self.user = None
        self.transient(master)
        self.grab_set()

        ttk.Label(self, text="SCUT Computer Science College",
                  font=("Helvetica", 13, "bold")).pack(pady=(15, 0))
        ttk.Label(self, text="Management Information System").pack()

        frm = ttk.Frame(self, padding=15)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Username:").grid(row=0, column=0, sticky="e", pady=4)
        ttk.Label(frm, text="Password:").grid(row=1, column=0, sticky="e", pady=4)

        self.user_var = tk.StringVar(value="admin")
        self.pwd_var  = tk.StringVar(value="admin123")

        ttk.Entry(frm, textvariable=self.user_var, width=22)\
           .grid(row=0, column=1, pady=4)
        ttk.Entry(frm, textvariable=self.pwd_var, show="*", width=22)\
           .grid(row=1, column=1, pady=4)

        ttk.Button(frm, text="Sign in", command=self._sign_in)\
           .grid(row=2, column=0, columnspan=2, pady=12)

        ttk.Label(frm, foreground="#666",
                  text="Demo accounts:\n  admin / admin123\n  liuwei / teacher123\n  amir / student123",
                  justify="left").grid(row=3, column=0, columnspan=2, sticky="w")

        self.bind("<Return>", lambda *_: self._sign_in())
        self.protocol("WM_DELETE_WINDOW", self._cancel)

    def _sign_in(self):
        user = db.authenticate(self.user_var.get().strip(),
                               self.pwd_var.get().strip())
        if user is None:
            messagebox.showerror("Sign in", "Invalid username or password.",
                                 parent=self)
            return
        self.user = user
        self.destroy()

    def _cancel(self):
        self.user = None
        self.destroy()


# --------------------------------------------------------------------------- #
#  Generic widgets                                                            #
# --------------------------------------------------------------------------- #

class ResultTable(ttk.Frame):
    """A scrollable Treeview that can be loaded from a list of sqlite Rows."""

    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self.tree = ttk.Treeview(self, show="headings")
        vsb = ttk.Scrollbar(self, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

    def load(self, headers, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = headers
        for h in headers:
            self.tree.heading(h, text=h)
            self.tree.column(h, width=140, anchor="w")
        for r in rows:
            self.tree.insert("", "end", values=tuple(
                "" if v is None else v for v in r))


# --------------------------------------------------------------------------- #
#  Main window                                                                #
# --------------------------------------------------------------------------- #

class MISApp(tk.Tk):
    """Top-level window. Tabs are added depending on the user's role."""

    def __init__(self, user: dict):
        super().__init__()
        self.user = user
        self.title(f"SCUT-CS MIS  -  signed in as  {user['username']} "
                   f"({user['role']})")
        self.geometry("1100x650")

        self._build_menu()
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=6, pady=6)

        self._add_query_students_tab()
        self._add_query_scores_tab()
        self._add_query_courses_tab()
        self._add_query_teachers_tab()
        self._add_average_tab()

        # Editing tabs are role-restricted
        if user["role"] == "admin":
            self._add_admin_student_tab()
            self._add_admin_course_tab()
            self._add_admin_choose_tab()
        if user["role"] == "teacher":
            self._add_teacher_score_tab()

    # --------------------------------------------------------------- helpers
    def _build_menu(self):
        bar = tk.Menu(self)
        view = tk.Menu(bar, tearoff=0)
        view.add_command(label="Sign out",   command=self._sign_out)
        view.add_command(label="Quit",       command=self.destroy)
        bar.add_cascade(label="Session", menu=view)

        about = tk.Menu(bar, tearoff=0)
        about.add_command(label="About",
                          command=lambda: messagebox.showinfo(
                              "About",
                              "SCUT Computer Science College MIS\n"
                              "Database System Concepts - Experiment Report\n\n"
                              "Bakbergen Amir  202469990559\n"
                              "Bakbergen Alen  202469990562"))
        bar.add_cascade(label="Help", menu=about)
        self.config(menu=bar)

    def _sign_out(self):
        self.destroy()
        run_app()                           # show the login dialog again

    # ------------------------------------------------------------------------
    #  Read-only tabs (every role)
    # ------------------------------------------------------------------------
    def _add_query_students_tab(self):
        """Requirement 3 - student information by ID or Name."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="Students & their courses")

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Label(bar, text="Student ID:").pack(side="left")
        sid = tk.StringVar()
        ttk.Entry(bar, textvariable=sid, width=14).pack(side="left", padx=4)
        ttk.Label(bar, text="or Name:").pack(side="left")
        name = tk.StringVar()
        ttk.Entry(bar, textvariable=name, width=18).pack(side="left", padx=4)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def run():
            sql = ("SELECT s.SID, s.Name, s.Sex, s.EntranceAge, s.EntranceYear, "
                   "       s.Class, c.CID, c.Name AS CourseName, "
                   "       ch.ChosenYear, ch.Score "
                   "FROM   Student s "
                   "LEFT JOIN Choose ch ON ch.SID = s.SID "
                   "LEFT JOIN Course c  ON c.CID  = ch.CID "
                   "WHERE  (? = '' OR s.SID  = ?) "
                   "  AND  (? = '' OR s.Name LIKE ?) "
                   "ORDER  BY s.SID, c.CID")
            params = (sid.get().strip(), sid.get().strip(),
                      name.get().strip(),
                      f"%{name.get().strip()}%")
            with db.cursor() as cur:
                cur.execute(sql, params)
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        ttk.Button(bar, text="Search", command=run).pack(side="left", padx=4)
        ttk.Button(bar, text="Show all",
                   command=lambda: (sid.set(""), name.set(""), run())).pack(side="left")
        run()                                                       # initial fill

    # ------------------------------------------------------------------------
    def _add_query_scores_tab(self):
        """Requirement 4 - scores by student name/ID and course name/ID."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="Scores")

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Label(bar, text="Student ID/Name:").pack(side="left")
        s_q = tk.StringVar()
        ttk.Entry(bar, textvariable=s_q, width=18).pack(side="left", padx=4)
        ttk.Label(bar, text="Course ID/Name:").pack(side="left")
        c_q = tk.StringVar()
        ttk.Entry(bar, textvariable=c_q, width=22).pack(side="left", padx=4)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def run():
            sql = ("SELECT s.SID, s.Name AS Student, c.CID, "
                   "       c.Name AS Course, ch.ChosenYear, ch.Score "
                   "FROM   Choose ch "
                   "JOIN   Student s ON s.SID = ch.SID "
                   "JOIN   Course  c ON c.CID = ch.CID "
                   "WHERE  (? = '' OR s.SID = ? OR s.Name LIKE ?) "
                   "  AND  (? = '' OR c.CID = ? OR c.Name LIKE ?) "
                   "ORDER  BY s.SID, c.CID")
            sq, cq = s_q.get().strip(), c_q.get().strip()
            params = (sq, sq, f"%{sq}%", cq, cq, f"%{cq}%")
            with db.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        ttk.Button(bar, text="Search", command=run).pack(side="left", padx=4)
        ttk.Button(bar, text="Show all",
                   command=lambda: (s_q.set(""), c_q.set(""), run())).pack(side="left")
        run()

    # ------------------------------------------------------------------------
    def _add_query_courses_tab(self):
        """Requirement 5 - course / choose information by Course-Name or ID."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="Courses")

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Label(bar, text="Course ID/Name:").pack(side="left")
        c_q = tk.StringVar()
        ttk.Entry(bar, textvariable=c_q, width=22).pack(side="left", padx=4)

        view_var = tk.StringVar(value="Courses")
        ttk.Radiobutton(bar, text="Course info", variable=view_var,
                        value="Courses", command=lambda: run()).pack(side="left", padx=6)
        ttk.Radiobutton(bar, text="Choose info", variable=view_var,
                        value="Choose",  command=lambda: run()).pack(side="left")

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def run():
            cq = c_q.get().strip()
            if view_var.get() == "Courses":
                sql = ("SELECT c.CID, c.Name, c.Credit, c.Grade, "
                       "       c.CanceledYear, t.Name AS PrimaryTeacher "
                       "FROM   Course c "
                       "JOIN   Teacher t ON t.TID = c.PrimaryTID "
                       "WHERE  (? = '' OR c.CID = ? OR c.Name LIKE ?) "
                       "ORDER  BY c.CID")
            else:
                sql = ("SELECT ch.SID, s.Name AS Student, ch.CID, "
                       "       c.Name AS Course, ch.TID, t.Name AS Teacher, "
                       "       ch.ChosenYear, ch.Score "
                       "FROM   Choose ch "
                       "JOIN   Student s ON s.SID = ch.SID "
                       "JOIN   Course  c ON c.CID = ch.CID "
                       "JOIN   Teacher t ON t.TID = ch.TID "
                       "WHERE  (? = '' OR c.CID = ? OR c.Name LIKE ?) "
                       "ORDER  BY ch.CID, ch.SID")
            with db.cursor() as cur:
                cur.execute(sql, (cq, cq, f"%{cq}%"))
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        ttk.Button(bar, text="Search", command=run).pack(side="left", padx=4)
        ttk.Button(bar, text="Show all",
                   command=lambda: (c_q.set(""), run())).pack(side="left")
        run()

    # ------------------------------------------------------------------------
    def _add_query_teachers_tab(self):
        """Requirement 6 - teacher / courses-they-teach information."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="Teachers")

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Label(bar, text="Teacher ID/Name:").pack(side="left")
        t_q = tk.StringVar()
        ttk.Entry(bar, textvariable=t_q, width=22).pack(side="left", padx=4)

        view_var = tk.StringVar(value="Teachers")
        ttk.Radiobutton(bar, text="Teacher info", variable=view_var,
                        value="Teachers", command=lambda: run()).pack(side="left", padx=6)
        ttk.Radiobutton(bar, text="Courses they teach", variable=view_var,
                        value="Courses",  command=lambda: run()).pack(side="left")

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def run():
            tq = t_q.get().strip()
            if view_var.get() == "Teachers":
                sql = ("SELECT t.TID, t.Name, "
                       "       (SELECT COUNT(*) FROM TeacherCourse tc "
                       "        WHERE  tc.TID = t.TID) AS CoursesCount "
                       "FROM   Teacher t "
                       "WHERE  (? = '' OR t.TID = ? OR t.Name LIKE ?) "
                       "ORDER  BY t.TID")
            else:
                sql = ("SELECT t.TID, t.Name AS Teacher, c.CID, c.Name AS Course, "
                       "       c.Credit, c.Grade, c.CanceledYear "
                       "FROM   Teacher t "
                       "JOIN   TeacherCourse tc ON tc.TID = t.TID "
                       "JOIN   Course  c       ON c.CID  = tc.CID "
                       "WHERE  (? = '' OR t.TID = ? OR t.Name LIKE ?) "
                       "ORDER  BY t.TID, c.CID")
            with db.cursor() as cur:
                cur.execute(sql, (tq, tq, f"%{tq}%"))
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        ttk.Button(bar, text="Search", command=run).pack(side="left", padx=4)
        ttk.Button(bar, text="Show all",
                   command=lambda: (t_q.set(""), run())).pack(side="left")
        run()

    # ------------------------------------------------------------------------
    def _add_average_tab(self):
        """Requirement 7 - several flavours of average score."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="Averages")

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)

        kind = tk.StringVar(value="student")
        ttk.Radiobutton(bar, text="One student",        variable=kind,
                        value="student",  command=lambda: refresh()).pack(side="left", padx=4)
        ttk.Radiobutton(bar, text="All students",       variable=kind,
                        value="all",      command=lambda: refresh()).pack(side="left", padx=4)
        ttk.Radiobutton(bar, text="By class",           variable=kind,
                        value="class",    command=lambda: refresh()).pack(side="left", padx=4)
        ttk.Radiobutton(bar, text="By course",          variable=kind,
                        value="course",   command=lambda: refresh()).pack(side="left", padx=4)

        ttk.Label(bar, text="Argument:").pack(side="left", padx=(20, 2))
        arg = tk.StringVar()
        ttk.Entry(bar, textvariable=arg, width=20).pack(side="left", padx=2)
        ttk.Label(bar, foreground="#666",
                  text="(Student-ID/Name, Class name, or Course-ID/Name)").pack(side="left", padx=4)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def refresh():
            a = arg.get().strip()
            with db.cursor() as cur:
                if kind.get() == "student":
                    cur.execute(
                        "SELECT s.SID, s.Name, "
                        "       ROUND(AVG(ch.Score),2) AS AverageScore "
                        "FROM   Student s "
                        "JOIN   Choose ch ON ch.SID = s.SID "
                        "WHERE  (? = '' OR s.SID = ? OR s.Name LIKE ?) "
                        "GROUP  BY s.SID, s.Name "
                        "ORDER  BY s.SID",
                        (a, a, f"%{a}%"))
                elif kind.get() == "all":
                    cur.execute(
                        "SELECT 'All Students' AS Scope, "
                        "       ROUND(AVG(Score),2) AS AverageScore "
                        "FROM   Choose")
                elif kind.get() == "class":
                    cur.execute(
                        "SELECT s.Class, ROUND(AVG(ch.Score),2) AS AverageScore "
                        "FROM   Student s "
                        "JOIN   Choose ch ON ch.SID = s.SID "
                        "WHERE  (? = '' OR s.Class = ?) "
                        "GROUP  BY s.Class ORDER BY s.Class",
                        (a, a))
                else:                       # course
                    cur.execute(
                        "SELECT c.CID, c.Name, ROUND(AVG(ch.Score),2) AS AverageScore "
                        "FROM   Course c "
                        "JOIN   Choose ch ON ch.CID = c.CID "
                        "WHERE  (? = '' OR c.CID = ? OR c.Name LIKE ?) "
                        "GROUP  BY c.CID, c.Name ORDER BY c.CID",
                        (a, a, f"%{a}%"))
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        ttk.Button(bar, text="Compute", command=refresh).pack(side="left", padx=10)
        refresh()

    # ------------------------------------------------------------------------
    #  Admin-only tabs
    # ------------------------------------------------------------------------
    def _add_admin_student_tab(self):
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="[Admin] Students")

        labels = ["SID (10 chars)", "Name", "Sex", "EntranceAge",
                  "EntranceYear", "Class"]
        keys   = ["SID", "Name", "Sex", "EntranceAge", "EntranceYear", "Class"]
        vars_  = {k: tk.StringVar() for k in keys}

        form = ttk.LabelFrame(frame, text="Student record", padding=8)
        form.pack(fill="x", pady=4)
        for i, (lab, key) in enumerate(zip(labels, keys)):
            ttk.Label(form, text=lab + ":").grid(row=i // 3, column=(i % 3) * 2,
                                                 sticky="e", padx=4, pady=3)
            if key == "Sex":
                w = ttk.Combobox(form, textvariable=vars_[key],
                                 values=("male", "female"),
                                 state="readonly", width=18)
            else:
                w = ttk.Entry(form, textvariable=vars_[key], width=20)
            w.grid(row=i // 3, column=(i % 3) * 2 + 1, sticky="w", padx=4, pady=3)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def reload():
            with db.cursor() as cur:
                cur.execute("SELECT * FROM Student ORDER BY SID")
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        def fill_form_from_selection(*_):
            sel = table.tree.selection()
            if not sel: return
            vals = table.tree.item(sel[0], "values")
            for k, v in zip(keys, vals):
                vars_[k].set(v)
        table.tree.bind("<<TreeviewSelect>>", fill_form_from_selection)

        def insert():
            try:
                with db.cursor() as cur:
                    cur.execute("INSERT INTO Student VALUES (?,?,?,?,?,?)",
                                tuple(vars_[k].get().strip() for k in keys))
            except Exception as e:
                messagebox.showerror("Insert", str(e)); return
            messagebox.showinfo("Insert", "Student inserted.")
            reload()

        def update():
            try:
                with db.cursor() as cur:
                    cur.execute(
                        "UPDATE Student SET Name=?, Sex=?, EntranceAge=?, "
                        "EntranceYear=?, Class=? WHERE SID=?",
                        (vars_["Name"].get(), vars_["Sex"].get(),
                         vars_["EntranceAge"].get(), vars_["EntranceYear"].get(),
                         vars_["Class"].get(), vars_["SID"].get()))
                    if cur.rowcount == 0:
                        messagebox.showwarning("Update", "No record matched."); return
            except Exception as e:
                messagebox.showerror("Update", str(e)); return
            messagebox.showinfo("Update", "Student updated.")
            reload()

        def delete():
            sid = vars_["SID"].get().strip()
            if not sid: return
            if not messagebox.askyesno("Delete",
                                       f"Delete student {sid} ?\n"
                                       "Choose-records will also be removed."):
                return
            try:
                with db.cursor() as cur:
                    cur.execute("DELETE FROM Student WHERE SID = ?", (sid,))
            except Exception as e:
                messagebox.showerror("Delete", str(e)); return
            reload()

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Button(bar, text="Insert", command=insert).pack(side="left", padx=3)
        ttk.Button(bar, text="Update", command=update).pack(side="left", padx=3)
        ttk.Button(bar, text="Delete", command=delete).pack(side="left", padx=3)
        ttk.Button(bar, text="Reload", command=reload).pack(side="left", padx=3)
        reload()

    # ------------------------------------------------------------------------
    def _add_admin_course_tab(self):
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="[Admin] Courses")

        keys = ["CID", "Name", "PrimaryTID", "Credit", "Grade", "CanceledYear"]
        vars_ = {k: tk.StringVar() for k in keys}

        form = ttk.LabelFrame(frame, text="Course record", padding=8)
        form.pack(fill="x", pady=4)
        for i, k in enumerate(keys):
            ttk.Label(form, text=k + ":").grid(row=i // 3, column=(i % 3) * 2,
                                               sticky="e", padx=4, pady=3)
            ttk.Entry(form, textvariable=vars_[k], width=22)\
               .grid(row=i // 3, column=(i % 3) * 2 + 1, sticky="w", padx=4, pady=3)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def reload():
            with db.cursor() as cur:
                cur.execute("SELECT * FROM Course ORDER BY CID")
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        def fill(*_):
            sel = table.tree.selection()
            if not sel: return
            for k, v in zip(keys, table.tree.item(sel[0], "values")):
                vars_[k].set(v)
        table.tree.bind("<<TreeviewSelect>>", fill)

        def _row():
            return [None if vars_[k].get().strip() == "" else vars_[k].get().strip()
                    for k in keys]

        def insert():
            try:
                with db.cursor() as cur:
                    cur.execute("INSERT INTO Course VALUES (?,?,?,?,?,?)", _row())
            except Exception as e:
                messagebox.showerror("Insert", str(e)); return
            reload()

        def update():
            try:
                with db.cursor() as cur:
                    cur.execute(
                        "UPDATE Course SET Name=?, PrimaryTID=?, Credit=?, "
                        "Grade=?, CanceledYear=? WHERE CID=?",
                        (vars_["Name"].get() or None,
                         vars_["PrimaryTID"].get() or None,
                         vars_["Credit"].get() or None,
                         vars_["Grade"].get() or None,
                         vars_["CanceledYear"].get() or None,
                         vars_["CID"].get()))
            except Exception as e:
                messagebox.showerror("Update", str(e)); return
            reload()

        def delete():
            cid = vars_["CID"].get().strip()
            if not cid: return
            if not messagebox.askyesno("Delete", f"Delete course {cid} ?"):
                return
            try:
                with db.cursor() as cur:
                    cur.execute("DELETE FROM Course WHERE CID = ?", (cid,))
            except Exception as e:
                messagebox.showerror("Delete", str(e)); return
            reload()

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Button(bar, text="Insert", command=insert).pack(side="left", padx=3)
        ttk.Button(bar, text="Update", command=update).pack(side="left", padx=3)
        ttk.Button(bar, text="Delete", command=delete).pack(side="left", padx=3)
        ttk.Button(bar, text="Reload", command=reload).pack(side="left", padx=3)
        reload()

    # ------------------------------------------------------------------------
    def _add_admin_choose_tab(self):
        """Admin can edit Choose, but the spec forbids modifying the Score."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="[Admin] Course choosing")

        keys  = ["SID", "CID", "TID", "ChosenYear"]
        vars_ = {k: tk.StringVar() for k in keys}

        form = ttk.LabelFrame(frame, text="Choose record  (admin cannot set Score)",
                              padding=8)
        form.pack(fill="x", pady=4)
        for i, k in enumerate(keys):
            ttk.Label(form, text=k + ":").grid(row=0, column=i * 2,
                                               sticky="e", padx=4, pady=3)
            ttk.Entry(form, textvariable=vars_[k], width=15)\
               .grid(row=0, column=i * 2 + 1, sticky="w", padx=4, pady=3)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def reload():
            with db.cursor() as cur:
                cur.execute("SELECT SID, CID, TID, ChosenYear, Score FROM Choose "
                            "ORDER BY SID, CID")
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        def fill(*_):
            sel = table.tree.selection()
            if not sel: return
            vals = table.tree.item(sel[0], "values")
            for k, v in zip(keys, vals[:4]):
                vars_[k].set(v)
        table.tree.bind("<<TreeviewSelect>>", fill)

        def _check_business_rules(sid, cid, tid, year):
            """Implement the rule:
               grade-of-student > Course.Grade  AND  year < CanceledYear
            """
            with db.cursor() as cur:
                cur.execute("SELECT EntranceYear FROM Student WHERE SID=?", (sid,))
                s = cur.fetchone()
                cur.execute("SELECT Grade, CanceledYear FROM Course WHERE CID=?",
                            (cid,))
                c = cur.fetchone()
                cur.execute("SELECT 1 FROM TeacherCourse WHERE TID=? AND CID=?",
                            (tid, cid))
                tc = cur.fetchone()
            if not s:   raise ValueError("Unknown student.")
            if not c:   raise ValueError("Unknown course.")
            if not tc:  raise ValueError("This teacher does not teach the course.")
            student_grade = int(year) - int(s["EntranceYear"]) + 1
            if student_grade <= int(c["Grade"]):
                raise ValueError(f"Student grade {student_grade} is not greater "
                                 f"than the course's required grade {c['Grade']}.")
            if c["CanceledYear"] is not None and int(year) >= int(c["CanceledYear"]):
                raise ValueError(f"Course was cancelled in {c['CanceledYear']}.")

        def insert():
            try:
                row = tuple(vars_[k].get().strip() for k in keys)
                _check_business_rules(*row)
                with db.cursor() as cur:
                    cur.execute("INSERT INTO Choose VALUES (?,?,?,?,NULL)", row)
            except Exception as e:
                messagebox.showerror("Insert", str(e)); return
            reload()

        def update():
            try:
                with db.cursor() as cur:
                    cur.execute(
                        "UPDATE Choose SET TID=?, ChosenYear=? WHERE SID=? AND CID=?",
                        (vars_["TID"].get(), vars_["ChosenYear"].get(),
                         vars_["SID"].get(), vars_["CID"].get()))
            except Exception as e:
                messagebox.showerror("Update", str(e)); return
            reload()

        def delete():
            try:
                with db.cursor() as cur:
                    cur.execute("DELETE FROM Choose WHERE SID=? AND CID=?",
                                (vars_["SID"].get(), vars_["CID"].get()))
            except Exception as e:
                messagebox.showerror("Delete", str(e)); return
            reload()

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Button(bar, text="Insert", command=insert).pack(side="left", padx=3)
        ttk.Button(bar, text="Update (no Score)", command=update).pack(side="left", padx=3)
        ttk.Button(bar, text="Delete", command=delete).pack(side="left", padx=3)
        ttk.Button(bar, text="Reload", command=reload).pack(side="left", padx=3)
        reload()

    # ------------------------------------------------------------------------
    #  Teacher tab
    # ------------------------------------------------------------------------
    def _add_teacher_score_tab(self):
        """Teacher: may modify the Score of records of their own courses."""
        frame = ttk.Frame(self.nb, padding=8)
        self.nb.add(frame, text="[Teacher] Update Scores")

        ttk.Label(frame,
                  text=f"Signed in as teacher {self.user['linked_id']} - "
                       "showing only courses you teach.",
                  foreground="#444").pack(anchor="w", pady=2)

        table = ResultTable(frame); table.pack(fill="both", expand=True, pady=4)

        def reload():
            with db.cursor() as cur:
                cur.execute(
                    "SELECT ch.SID, s.Name AS Student, ch.CID, c.Name AS Course, "
                    "       ch.ChosenYear, ch.Score "
                    "FROM   Choose ch "
                    "JOIN   Student s ON s.SID = ch.SID "
                    "JOIN   Course  c ON c.CID = ch.CID "
                    "WHERE  ch.TID = ? "
                    "ORDER  BY ch.CID, ch.SID",
                    (self.user["linked_id"],))
                rows    = cur.fetchall()
                headers = [d[0] for d in cur.description]
            table.load(headers, rows)

        def edit_score():
            sel = table.tree.selection()
            if not sel:
                messagebox.showwarning("Score", "Select a row first."); return
            sid, _, cid, *_ = table.tree.item(sel[0], "values")
            new = simpledialog.askstring("Update Score",
                                         f"New score for {sid} / {cid}:",
                                         parent=self)
            if new is None: return
            try:
                with db.cursor() as cur:
                    cur.execute("UPDATE Choose SET Score=? WHERE SID=? AND CID=? "
                                "AND TID=?", (float(new), sid, cid,
                                              self.user["linked_id"]))
                    if cur.rowcount == 0:
                        messagebox.showerror("Score", "Update rejected (not your "
                                             "course or invalid record)."); return
            except Exception as e:
                messagebox.showerror("Score", str(e)); return
            reload()

        bar = ttk.Frame(frame); bar.pack(fill="x", pady=4)
        ttk.Button(bar, text="Update Score for selected row",
                   command=edit_score).pack(side="left", padx=3)
        ttk.Button(bar, text="Reload", command=reload).pack(side="left", padx=3)
        reload()


# --------------------------------------------------------------------------- #
#  Bootstrap                                                                  #
# --------------------------------------------------------------------------- #

def run_app():
    db.initialise(reset=False)
    root = tk.Tk(); root.withdraw()
    dlg = LoginDialog(root); root.wait_window(dlg)
    if dlg.user is None:
        root.destroy(); return
    root.destroy()
    MISApp(dlg.user).mainloop()


if __name__ == "__main__":
    run_app()
