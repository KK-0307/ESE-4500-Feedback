# **ESE 4500 – Peer Feedback Hub**  
### _Centralized access to all anonymous peer feedback for Senior Design_

Welcome to the **ESE 4500 Peer Feedback Hub**, a unified repository where students can view all feedback received throughout the semester from their peers. All feedback is collected through official Google Forms and provided **exactly as submitted (verbatim)** while preserving **full anonymity**.

This hub contains viewer scripts for:

- **Lightning Talk Feedback**  
- **Pair Presentation Feedback**  
- **Mid-Semester Demo Day Feedback**

Each script is designed to run locally

---

## 📂 Repository Structure

```
ESE4500-Feedback-Hub/
│
├── lightning_talk/
│   ├── team_feedback_viewer.py
│   └── <Lightning Talk Responses>.xlsx
│
├── pair_presentations/
│   ├── pair_feedback_viewer.py
│   └── <Pair Presentations Responses>.xlsx
│
└── mid_semester_demo/
    ├── mid_demo_feedback_viewer.py
    └── <Mid-Semester Demo Day Responses>.xlsx
│
└── README.md
```

Each folder contains:

- The **Python script** used to extract and display feedback  
- The **Excel file** exported directly from the Google Form  

---

## 🚀 Getting Started

### **1. Install Python 3**
Most macOS and Windows systems already include Python 3.  
If not, download it here:  
https://www.python.org/downloads/

### **2. Install required libraries**
In your terminal:

```bash
pip install pandas openpyxl
```

This enables the scripts to read `.xlsx` files.

### **3. Clone the repository**

```bash
git clone https://github.com/<your-username>/ESE4500-Feedback-Hub.git
cd ESE4500-Feedback-Hub
```

---

# 📘 How to View Your Feedback

Each event has its own viewer script.  
To access your feedback, navigate into the appropriate folder and run the file.

---

## 🔥 1. Lightning Talk Feedback

```bash
cd lightning_talk
python3 team_feedback_viewer.py
```

You will see a list of team numbers.  
Enter your **team number** when prompted to display:

- Bullet-point feedback from all evaluators  
- Fully anonymous responses  
- Verbatim comments (no edits; no filtering)

---

## 🤝 2. Pair Presentations Feedback

```bash
cd pair_presentations
python3 pair_feedback_viewer.py
```

You will receive:

- Average score for clarity of the problem statement  
- Technical feasibility feedback  
- General constructive comments  
- Multiple evaluations aggregated for your team  

All feedback is anonymous and unedited.

---

## 🧪 3. Mid-Semester Demo Day Feedback

```bash
cd mid_semester_demo
python3 mid_demo_feedback_viewer.py
```

You will view:

- Average scores on:
  - Communication clarity  
  - Technical depth  
  - Perceived project readiness  
- “What the team did well” summary  
- “What could be improved for the final demo” feedback  

All feedback is displayed verbatim.

---

# 🔐 Privacy & Anonymity

- No evaluator names, email addresses, or identifiers exist in the dataset.  
- Scripts **do not track, log, or transmit** any data.  
- Running the scripts happens **entirely on your local machine**.  
- You are expected to only view your own team’s feedback.

