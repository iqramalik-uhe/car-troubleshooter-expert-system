# car_expert_system_gui.py
# Car Troubleshooting Expert System (Experta + Tkinter)
# Light-green color scheme, logs saved to logs.txt
# Requirements: pip install experta
# (If experta fails on Python 3.12+/3.13, use Python 3.11 or patch frozendict as discussed earlier)

import tkinter as tk
from tkinter import ttk, messagebox
from experta import *
from datetime import datetime

# ---------------- Expert System Facts & Rules ----------------
class Symptom(Fact):
    """Fact representing a symptom. Use Symptom(name='...')"""
    pass

class CarDiagnosis(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.diagnosis = ""

    # Specific rules (input names should be lowercase)
    @Rule(Symptom(name="engine won't start"))
    def engine_not_starting(self):
        self.diagnosis = "Battery is dead, loose cable, or starter motor problem. Check battery voltage and starter."

    @Rule(Symptom(name="strange noise"))
    def strange_noise(self):
        self.diagnosis = "Possible loose belt, worn bearings, or exhaust problem. Inspect belts and exhaust."

    @Rule(Symptom(name="smoke from exhaust"))
    def smoke_exhaust(self):
        self.diagnosis = "White smoke: coolant leak / blown head gasket. Blue: oil burning. Get engine checked."

    @Rule(Symptom(name="car pulling to one side"))
    def pulling_one_side(self):
        self.diagnosis = "Wheel alignment or uneven tire pressure. Check tire pressures and alignment."

    @Rule(Symptom(name="brake failure"))
    def brake_failure(self):
        self.diagnosis = "Check brake fluid, brake pads, and hydraulic system for leaks."

    @Rule(Symptom(name="engine overheating"))
    def overheating(self):
        self.diagnosis = "Low coolant, faulty thermostat, or radiator issue. Check coolant level and radiator fan."

    @Rule(Symptom(name="oil leak"))
    def oil_leak(self):
        self.diagnosis = "Possible gasket/seal failure or loose drain plug. Inspect oil pan and engine seals."

    @Rule(Symptom(name="battery draining"))
    def battery_draining(self):
        self.diagnosis = "Parasitic drain, alternator not charging, or old battery. Test alternator and battery."

    @Rule(Symptom(name="ac not cooling"))
    def ac_not_cooling(self):
        self.diagnosis = "Low refrigerant, compressor fault, or blocked condenser. Service AC system."

    # Default rule (if no other rule matches)
    @Rule(Symptom(name=MATCH.name))
    def default(self, name):
        self.diagnosis = "Unknown issue — consult a professional mechanic for detailed inspection."

# ---------------- GUI Application ----------------
class CarTroubleshooterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚗 Car Troubleshooting Expert System")
        self.root.geometry("680x420")
        self.root.configure(bg="#eafaf0")  # very light green background

        # Title bar (dark green)
        title = tk.Label(root, text="Car Troubleshooting Expert System",
                         font=("Helvetica", 18, "bold"),
                         bg="#2e8b57", fg="white", pady=10)
        title.pack(fill="x")

        # Main frame (center)
        frame = tk.Frame(root, bg="#eafaf0", pady=15)
        frame.pack(fill="both", expand=True)

        # Instruction label
        instr = tk.Label(frame, text="Select the symptom from the list and click Diagnose",
                         font=("Arial", 12), bg="#eafaf0")
        instr.grid(row=0, column=0, columnspan=2, pady=(0,10))

        # Symptom selection (combobox)
        tk.Label(frame, text="Symptom:", font=("Arial", 12), bg="#eafaf0").grid(row=1, column=0, sticky="e", padx=8, pady=6)
        self.symptom_var = tk.StringVar()
        symptoms_list = [
            "Engine won't start", "Strange noise", "Smoke from exhaust",
            "Car pulling to one side", "Brake failure", "Engine overheating",
            "Oil leak", "Battery draining", "AC not cooling", "Other"
        ]
        self.symptom_box = ttk.Combobox(frame, textvariable=self.symptom_var, values=symptoms_list, width=40, state="readonly")
        self.symptom_box.grid(row=1, column=1, sticky="w", padx=8, pady=6)
        self.symptom_box.current(0)

        # Extra details entry (optional) - user can add short extra notes
        tk.Label(frame, text="Extra details (optional):", font=("Arial", 12), bg="#eafaf0").grid(row=2, column=0, sticky="e", padx=8, pady=6)
        self.details_entry = tk.Entry(frame, width=45)
        self.details_entry.grid(row=2, column=1, sticky="w", padx=8, pady=6)

        # Diagnose button (green)
        diagnose_btn = tk.Button(frame, text="🔍 Diagnose", command=self.run_diagnosis,
                                 font=("Arial", 12, "bold"), bg="#4caf50", fg="white", padx=12, pady=8, relief="raised")
        diagnose_btn.grid(row=3, column=0, columnspan=2, pady=12)

        # Result frame with nice border and soft color
        result_frame = tk.Frame(root, bg="#eafaf0")
        result_frame.pack(pady=(0,12))

        result_label = tk.Label(result_frame, text="Diagnosis Result:", font=("Arial", 12, "bold"), bg="#eafaf0")
        result_label.pack(anchor="w", padx=10)

        self.result_text = tk.Text(result_frame, height=8, width=78, font=("Arial", 12), wrap="word",
                                   bg="#f7fff8", fg="#1b3b1b", bd=2, relief="groove")
        self.result_text.pack(padx=10, pady=6)

        # Footer: show last log time
        self.footer_var = tk.StringVar()
        self.footer_var.set("Logs saved to logs.txt")
        footer = tk.Label(root, textvariable=self.footer_var, font=("Arial", 10), bg="#eafaf0", fg="#555555")
        footer.pack(side="bottom", pady=6)

    def run_diagnosis(self):
        raw_symptom = self.symptom_var.get()
        if not raw_symptom:
            messagebox.showwarning("Warning", "Please select a symptom.")
            return

        # Normalize: lowercase and strip
        symptom = raw_symptom.strip().lower()

        # Map the combobox display text to the rule keys (lowercase)
        # For "Other", let it go as-is to trigger default rule
        if symptom == "other":
            symptom_key = "other"
        else:
            symptom_key = symptom  # already normalized

        # Extra details (optional)
        details = self.details_entry.get().strip()

        # Run the expert system
        try:
            engine = CarDiagnosis()
            engine.reset()
            engine.declare(Symptom(name=symptom_key))
            engine.run()
            diagnosis = engine.diagnosis
        except Exception as e:
            diagnosis = f"Error while running engine: {e}"

        # Display result with simple styling
        self.result_text.delete(1.0, tk.END)
        display_text = f"Symptom: {raw_symptom}\n"
        if details:
            display_text += f"Extra details: {details}\n"
        display_text += f"Diagnosis: {diagnosis}\n"
        self.result_text.insert(tk.END, display_text)

        # Save to log file with timestamp
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with open("logs.txt", "a", encoding="utf-8") as f:
                f.write(f"[{now}] Symptom: {raw_symptom} | Details: {details or 'N/A'} | Diagnosis: {diagnosis}\n")
        except Exception as e:
            messagebox.showerror("File Error", f"Could not write to logs.txt: {e}")
            return

        # Update footer and notify user
        self.footer_var.set(f"Last diagnosis saved at {now} (logs.txt)")
        messagebox.showinfo("Diagnosis Saved", "Diagnosis complete and saved to logs.txt")

# ---------------- Run App ----------------
if __name__ == "__main__":
    root = tk.Tk()
    # Apply ttk theme for nicer widgets if available
    try:
        style = ttk.Style()
        style.theme_use('clam')
    except:
        pass
    app = CarTroubleshooterApp(root)
    root.mainloop()
