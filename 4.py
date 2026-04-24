"""
Utility-Based Agent: Job Candidate Matcher
Merged: Core Logic + Tkinter GUI
"""

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
    TK_AVAILABLE = True
except ModuleNotFoundError:
    class _TkStub:
        Tk = object

    tk = _TkStub()
    ttk = _TkStub()
    messagebox = _TkStub()
    TK_AVAILABLE = False

# ─────────────────────────────────────────────────────────────────
# PALETTE & FONTS
# ─────────────────────────────────────────────────────────────────
BG       = "#0f1117"
CARD     = "#1a1d27"
ACCENT   = "#7c5cfc"
ACCENT2  = "#9b7dfd"
TEXT     = "#e8eaf6"
SUBTEXT  = "#8a8fb5"
SUCCESS  = "#4caf7d"
DANGER   = "#ef5350"
BORDER   = "#2a2d3e"
INPUT_BG = "#22253a"
GOLD     = "#ffd700"

FONT_BODY   = ("Segoe UI", 10)
FONT_LABEL  = ("Segoe UI", 10, "bold")
FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_HEADER = ("Segoe UI", 13, "bold")
FONT_SMALL  = ("Segoe UI", 9)


# ─────────────────────────────────────────────────────────────────
# CORE LOGIC  (original 4.py)

# Default employer preferences
DEFAULT_PREFERENCES = {
    "target_experience": 6,
    "max_salary_budget": 80_000,
    "weights": {
        "skills":        0.40,
        "experience":    0.25,
        "communication": 0.20,
        "salary":        0.15,
    },
}


def compute_utility(candidate: dict, prefs: dict) -> float:
    """Compute a utility score [0..1] for a single candidate."""
    w = prefs["weights"]

    skills_score = candidate["skills_match"] / 100.0

    exp_gap = abs(candidate["experience_years"] - prefs["target_experience"])
    experience_score = max(0.0, 1.0 - (exp_gap / prefs["target_experience"]))

    communication_score = candidate["communication"] / 10.0

    if candidate["expected_salary"] <= prefs["max_salary_budget"]:
        salary_score = 1.0 - (candidate["expected_salary"] / prefs["max_salary_budget"])
    else:
        over = candidate["expected_salary"] - prefs["max_salary_budget"]
        salary_score = max(0.0, 0.2 - (over / prefs["max_salary_budget"]))

    utility = (
        w["skills"]        * skills_score
        + w["experience"]    * experience_score
        + w["communication"] * communication_score
        + w["salary"]        * salary_score
    )
    return round(utility, 4)


def utility_based_agent(candidate_list: list, prefs: dict):
    """
    Score and rank all candidates.
    Returns (sorted_list_of_(candidate, score), best_candidate).
    """
    scored = [(c, compute_utility(c, prefs)) for c in candidate_list]
    scored.sort(key=lambda x: x[1], reverse=True)
    best = scored[0][0] if scored else None
    return scored, best


def run_cli_fallback():
    print("Tkinter is not available in this Python installation.")
    print("Running the candidate matcher in terminal mode instead.\n")

    def prompt_float(prompt, default):
        raw = input(f"{prompt} [{default}]: ").strip()
        if not raw:
            return float(default)
        return float(raw)

    def prompt_int(prompt, default):
        raw = input(f"{prompt} [{default}]: ").strip()
        if not raw:
            return int(default)
        return int(raw)

    prefs = {
        "target_experience": prompt_float("Target experience (years)", DEFAULT_PREFERENCES["target_experience"]),
        "max_salary_budget": prompt_float("Max salary budget ($)", DEFAULT_PREFERENCES["max_salary_budget"]),
        "weights": {
            "skills": prompt_float("Weight for skills", DEFAULT_PREFERENCES["weights"]["skills"]),
            "experience": prompt_float("Weight for experience", DEFAULT_PREFERENCES["weights"]["experience"]),
            "communication": prompt_float("Weight for communication", DEFAULT_PREFERENCES["weights"]["communication"]),
            "salary": prompt_float("Weight for salary", DEFAULT_PREFERENCES["weights"]["salary"]),
        },
    }

    candidates = []
    print("\nEnter candidates one by one. Leave the name blank to finish.\n")
    while True:
        name = input("Candidate name: ").strip()
        if not name:
            break
        try:
            skills = max(0, min(100, prompt_int("Skills match (0-100)", 0)))
            experience = max(0, prompt_int("Experience (years)", 0))
            communication = max(0.0, min(10.0, prompt_float("Communication (0-10)", 0)))
            salary = max(0, prompt_int("Expected salary ($)", 0))
        except ValueError:
            print("Invalid number entered; skipping this candidate.\n")
            continue

        candidates.append({
            "name": name,
            "skills_match": skills,
            "experience_years": experience,
            "communication": communication,
            "expected_salary": salary,
        })
        print()

    if not candidates:
        print("No candidates entered.")
        return

    ranking, best = utility_based_agent(candidates, prefs)
    print("\nRanking results:")
    for rank, (candidate, score) in enumerate(ranking, 1):
        print(
            f"{rank:>2}. {candidate['name']:<20} "
            f"utility={score:.4f}  skills={candidate['skills_match']}%  "
            f"exp={candidate['experience_years']}  comm={candidate['communication']}/10  "
            f"salary=${candidate['expected_salary']:,}"
        )

    if best:
        print(f"\nBest candidate: {best['name']}")


# ─────────────────────────────────────────────────────────────────
# GUI HELPERS
# ─────────────────────────────────────────────────────────────────

def _styled_entry(parent, width=18, **kwargs):
    return tk.Entry(
        parent,
        bg=INPUT_BG, fg=TEXT, insertbackground=TEXT,
        relief="flat", font=FONT_BODY, width=width,
        highlightbackground=BORDER, highlightcolor=ACCENT,
        highlightthickness=1, **kwargs,
    )


def _styled_button(parent, text, cmd, color=ACCENT, fg=TEXT, **kwargs):
    btn = tk.Button(
        parent, text=text, command=cmd,
        bg=color, fg=fg,
        activebackground=ACCENT2, activeforeground=TEXT,
        relief="flat", font=FONT_LABEL, cursor="hand2",
        padx=14, pady=6, bd=0, **kwargs,
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT2))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


def _section_label(parent, text):
    tk.Label(parent, text=text, bg=CARD, fg=ACCENT,
             font=FONT_HEADER, anchor="w").pack(fill="x", padx=20, pady=(18, 2))
    tk.Frame(parent, bg=ACCENT, height=1).pack(fill="x", padx=20, pady=(0, 10))


# ─────────────────────────────────────────────────────────────────
# MAIN APPLICATION WINDOW
# ─────────────────────────────────────────────────────────────────

class CandidateMatcherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🎯 Job Candidate Matcher — Utility Agent")
        self.geometry("920x700")
        self.minsize(820, 640)
        self.configure(bg=BG)

        self.candidates: list = []
        self._build_ui()

    def _configure_tree_styles(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure("Custom.Treeview",
                        background=INPUT_BG, foreground=TEXT,
                        rowheight=28, fieldbackground=INPUT_BG,
                        borderwidth=0, font=FONT_BODY)
        style.configure("Custom.Treeview.Heading",
                        background=BORDER, foreground=ACCENT2,
                        font=FONT_LABEL, relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", TEXT)])

        style.configure("Added.Treeview",
                        background=INPUT_BG, foreground=TEXT,
                        rowheight=24, fieldbackground=INPUT_BG,
                        borderwidth=0, font=FONT_SMALL)
        style.configure("Added.Treeview.Heading",
                        background=BORDER, foreground=TEXT,
                        font=FONT_SMALL, relief="flat")
        style.map("Added.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", TEXT)])

    # ── Top-level layout ─────────────────────────────────────────
    def _build_ui(self):
        self._configure_tree_styles()

        # Header bar
        hdr = tk.Frame(self, bg=CARD, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🎯  Job Candidate Matcher",
                 bg=CARD, fg=TEXT, font=FONT_TITLE).pack(side="left", padx=24)
        tk.Label(hdr, text="Utility-Based AI Agent",
                 bg=CARD, fg=SUBTEXT, font=FONT_SMALL).pack(side="left", pady=6)

        # Body (left form | right results)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=12)
        body.columnconfigure(0, weight=0, minsize=320)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_left(body)
        self._build_right(body)

    # ── Left panel ───────────────────────────────────────────────
    def _build_left(self, parent):
        frame = tk.Frame(parent, bg=CARD,
                         highlightbackground=BORDER, highlightthickness=1)
        frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # ── Employer Preferences ──────────────────────────
        _section_label(frame, "⚙  Employer Preferences")

        pref_grid = tk.Frame(frame, bg=CARD)
        pref_grid.pack(padx=20, pady=(0, 8), fill="x")

        def pref_row(label, default, row):
            tk.Label(pref_grid, text=label, bg=CARD, fg=SUBTEXT,
                     font=FONT_SMALL, anchor="w").grid(row=row, column=0, sticky="w", pady=3)
            e = _styled_entry(pref_grid, width=10)
            e.insert(0, str(default))
            e.grid(row=row, column=1, sticky="e", padx=(10, 0), pady=3)
            return e

        self.e_target_exp   = pref_row("Target experience (yrs):", 6,      0)
        self.e_max_salary   = pref_row("Max salary budget ($):",   80000,  1)
        self.e_w_skills     = pref_row("Weight — Skills (0-1):",   0.40,   2)
        self.e_w_experience = pref_row("Weight — Experience:",      0.25,   3)
        self.e_w_comm       = pref_row("Weight — Communication:",   0.20,   4)
        self.e_w_salary     = pref_row("Weight — Salary:",          0.15,   5)

        # ── Add Candidate Form ────────────────────────────
        _section_label(frame, "👤  Add Candidate")

        form = tk.Frame(frame, bg=CARD)
        form.pack(padx=20, fill="x")

        def form_row(label, row):
            tk.Label(form, text=label, bg=CARD, fg=SUBTEXT,
                     font=FONT_SMALL, anchor="w").grid(row=row, column=0, sticky="w", pady=4)
            e = _styled_entry(form)
            e.grid(row=row, column=1, sticky="e", padx=(10, 0), pady=4)
            return e

        self.e_name   = form_row("Name:",                 0)
        self.e_skills = form_row("Skills match (0–100):", 1)
        self.e_exp    = form_row("Experience (years):",   2)
        self.e_comm   = form_row("Communication (0–10):", 3)
        self.e_salary = form_row("Expected salary ($):",  4)

        # Buttons
        btn_row = tk.Frame(frame, bg=CARD)
        btn_row.pack(padx=20, pady=12, fill="x")
        _styled_button(btn_row, "＋  Add Candidate", self._add_candidate).pack(side="left")
        _styled_button(btn_row, "🗑  Clear All", self._clear_all,
                       color="#2a2d3e", fg=DANGER).pack(side="right")

        self.lbl_count = tk.Label(frame, text="0 candidates added",
                                  bg=CARD, fg=SUBTEXT, font=FONT_SMALL)
        self.lbl_count.pack(padx=20, anchor="w")

        action_box = tk.Frame(frame, bg=CARD)
        action_box.pack(padx=20, pady=(12, 8), fill="x")
        _styled_button(action_box, "🚀  Show All Ranked Candidates", self._run_agent,
                   color=SUCCESS).pack(fill="x")
        _styled_button(action_box, "⭐  Choose Best Candidate (Top 3)", self._choose_best_three,
                   color=ACCENT).pack(fill="x", pady=(8, 0))

        _section_label(frame, "📋  Added Candidates")

        added_wrap = tk.Frame(frame, bg=CARD)
        added_wrap.pack(padx=12, pady=(0, 10), fill="both", expand=True)
        added_wrap.rowconfigure(0, weight=1)
        added_wrap.columnconfigure(0, weight=1)

        added_cols = ("name", "skills", "exp", "comm", "salary")
        self.added_tree = ttk.Treeview(
            added_wrap,
            columns=added_cols,
            show="headings",
            style="Added.Treeview",
            selectmode="browse",
            height=6,
        )

        for col, head, width in [
            ("name", "Name", 110),
            ("skills", "Skills", 60),
            ("exp", "Exp", 50),
            ("comm", "Comm", 50),
            ("salary", "Salary", 80),
        ]:
            self.added_tree.heading(col, text=head)
            self.added_tree.column(col, width=width, anchor="center", stretch=True)

        added_scroll = ttk.Scrollbar(added_wrap, orient="vertical", command=self.added_tree.yview)
        self.added_tree.configure(yscrollcommand=added_scroll.set)
        self.added_tree.grid(row=0, column=0, sticky="nsew")
        added_scroll.grid(row=0, column=1, sticky="ns")

    # ── Right panel ──────────────────────────────────────────────
    def _build_right(self, parent):
        frame = tk.Frame(parent, bg=CARD,
                         highlightbackground=BORDER, highlightthickness=1)
        frame.grid(row=0, column=1, sticky="nsew")
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        header = tk.Frame(frame, bg=CARD)
        header.grid(row=0, column=0, sticky="ew")
        _section_label(header, "📊  Ranking Results")

        content = tk.Frame(frame, bg=CARD)
        content.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)

        tv_wrap = tk.Frame(content, bg=CARD)
        tv_wrap.grid(row=0, column=0, sticky="nsew")
        tv_wrap.rowconfigure(0, weight=1)
        tv_wrap.columnconfigure(0, weight=1)

        cols = ("rank", "name", "utility", "skills", "exp", "comm", "salary")
        self.tree = ttk.Treeview(tv_wrap, columns=cols,
                                 show="headings", style="Custom.Treeview",
                                 selectmode="browse")

        for col, head, w in [
            ("rank",    "#",         50),
            ("name",    "Name",     140),
            ("utility", "Utility",   80),
            ("skills",  "Skills %",  75),
            ("exp",     "Exp (y)",   65),
            ("comm",    "Comm",      65),
            ("salary",  "Salary $",  95),
        ]:
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="center", stretch=True)

        vsb = ttk.Scrollbar(tv_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        # Best-candidate callout
        callout = tk.Frame(content, bg=CARD, padx=12, pady=10)
        callout.grid(row=1, column=0, sticky="ew", pady=(12, 12))

        self.lbl_best_head   = tk.Label(callout, text="", bg=CARD,
                                        fg=GOLD, font=FONT_HEADER)
        self.lbl_best_head.pack(anchor="w")

        self.lbl_best_detail = tk.Label(callout, text="", bg=CARD,
                                        fg=SUBTEXT, font=FONT_SMALL, justify="left")
        self.lbl_best_detail.pack(anchor="w")

    # ── Event handlers ───────────────────────────────────────────
    def _refresh_added_table(self):
        for item in self.added_tree.get_children():
            self.added_tree.delete(item)

        for idx, candidate in enumerate(self.candidates):
            tag = "even" if idx % 2 == 0 else "odd"
            self.added_tree.insert("", "end", tags=(tag,), values=(
                candidate["name"],
                f"{candidate['skills_match']}%",
                candidate["experience_years"],
                f"{candidate['communication']}/10",
                f"${candidate['expected_salary']:,}",
            ))

        self.added_tree.tag_configure("even", background=INPUT_BG)
        self.added_tree.tag_configure("odd", background="#1d2035")

    def _add_candidate(self):
        name = self.e_name.get().strip()
        if not name:
            messagebox.showwarning("Missing field", "Please enter the candidate's name.")
            return
        try:
            skills = max(0, min(100, int(self.e_skills.get())))
            exp    = max(0, int(self.e_exp.get()))
            comm   = max(0.0, min(10.0, float(self.e_comm.get())))
            sal    = max(0, int(self.e_salary.get()))
        except ValueError:
            messagebox.showerror("Invalid input",
                                 "Please enter valid numbers for Skills, Experience, "
                                 "Communication, and Salary.")
            return

        self.candidates.append({
            "name":             name,
            "skills_match":     skills,
            "experience_years": exp,
            "communication":    comm,
            "expected_salary":  sal,
        })
        self._refresh_added_table()

        for e in (self.e_name, self.e_skills, self.e_exp, self.e_comm, self.e_salary):
            e.delete(0, "end")
        self.e_name.focus()

        n = len(self.candidates)
        self.lbl_count.config(text=f"{n} candidate{'s' if n != 1 else ''} added",
                              fg=SUCCESS)

    def _clear_all(self):
        if self.candidates and not messagebox.askyesno("Confirm", "Remove all candidates?"):
            return
        self.candidates.clear()
        self.lbl_count.config(text="0 candidates added", fg=SUBTEXT)
        self._refresh_added_table()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.lbl_best_head.config(text="")
        self.lbl_best_detail.config(text="")

    def _get_preferences(self):
        return {
            "target_experience": float(self.e_target_exp.get()),
            "max_salary_budget": float(self.e_max_salary.get()),
            "weights": {
                "skills":        float(self.e_w_skills.get()),
                "experience":    float(self.e_w_experience.get()),
                "communication": float(self.e_w_comm.get()),
                "salary":        float(self.e_w_salary.get()),
            },
        }

    def _render_ranking(self, ranking, best, title_prefix="🏆  Selected Candidate:", show_top_three=False):
        for item in self.tree.get_children():
            self.tree.delete(item)

        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        for rank, (c, score) in enumerate(ranking, 1):
            tag = "best" if rank == 1 else ("odd" if rank % 2 else "even")
            self.tree.insert("", "end", tags=(tag,), values=(
                f"{medals.get(rank, '')} #{rank}",
                c["name"],
                f"{score:.4f}",
                f"{c['skills_match']}%",
                c["experience_years"],
                c["communication"],
                f"${c['expected_salary']:,}",
            ))

        self.tree.tag_configure("best",  background="#1e2f1e", foreground=GOLD)
        self.tree.tag_configure("odd",   background=INPUT_BG)
        self.tree.tag_configure("even",  background="#1d2035")

        if best:
            self.lbl_best_head.config(text=f"{title_prefix}  {best['name']}")
            all_candidates_line = "All Added Candidates: " + ", ".join(
                candidate["name"] for candidate in self.candidates
            )
            if show_top_three:
                lines = []
                for rank, (candidate, score) in enumerate(ranking, 1):
                    lines.append(f"#{rank} {candidate['name']}  (score: {score:.4f})")
                lines.append("")
                lines.append(all_candidates_line)
                self.lbl_best_detail.config(text="\n".join(lines))
            else:
                self.lbl_best_detail.config(
                    text=(f"Skills: {best['skills_match']}%   |   "
                          f"Experience: {best['experience_years']} yrs   |   "
                          f"Communication: {best['communication']}/10   |   "
                          f"Salary: ${best['expected_salary']:,}\n"
                          f"{all_candidates_line}"))

    def _run_agent(self):
        if not self.candidates:
            messagebox.showinfo("No candidates", "Add at least one candidate first.")
            return

        try:
            prefs = self._get_preferences()
        except ValueError:
            messagebox.showerror("Invalid preferences",
                                 "All preference fields must be valid numbers.")
            return

        ranking, best = utility_based_agent(self.candidates, prefs)
        self._render_ranking(ranking, best)

    def _choose_best_three(self):
        if not self.candidates:
            messagebox.showinfo("No candidates", "Add at least one candidate first.")
            return

        try:
            prefs = self._get_preferences()
        except ValueError:
            messagebox.showerror("Invalid preferences",
                                 "All preference fields must be valid numbers.")
            return

        ranking, best = utility_based_agent(self.candidates, prefs)
        top_three = ranking[:3]

        if not top_three:
            messagebox.showinfo("No candidates", "No ranked candidates were available.")
            return

        self._render_ranking(top_three, best, title_prefix="⭐  Best Candidates (Top 3):", show_top_three=True)


# ─────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not TK_AVAILABLE:
        run_cli_fallback()
        raise SystemExit(0)

    app = CandidateMatcherApp()
    app.mainloop()
