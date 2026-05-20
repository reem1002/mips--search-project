# Searching System — MIPS Integration
## Computer Architecture Project | Dr. Ahmed Ramadan

---

## Project Structure

```
mips_search_project/
│
├── gui.py                  ← Python GUI (run this)
├── Mars.jar                ← MARS simulator (YOU must download this)
├── README.txt              ← This file
│
└── mips/
    ├── linear_search.asm   ← MIPS linear search backend
    └── binary_search.asm   ← MIPS binary search backend
```

---

## Setup (Step by Step)

### Step 1 — Install Python
Make sure Python 3.8+ is installed.
Download: https://www.python.org/downloads/

### Step 2 — Install Java
MARS needs Java to run.
Download JDK: https://www.oracle.com/java/technologies/downloads/

Verify: open CMD and type:
    java -version

### Step 3 — Download Mars.jar
Go to: https://courses.missouristate.edu/kenvollmar/mars/
Click "Download MARS" and save Mars.jar

Place Mars.jar in the SAME folder as gui.py:
    mips_search_project/
    ├── gui.py
    └── Mars.jar   ← here

### Step 4 — Run the Application
Open CMD in the project folder and run:
    python gui.py

---

## How It Works (Integration)

1. User enters array + target in the GUI
2. Python builds the stdin input (size, elements, target)
3. Python runs: java -jar Mars.jar nc sm linear_search.asm
4. MIPS program reads input via syscall 5, runs the search
5. MIPS prints "FOUND:<index>" or "NOT_FOUND:-1" via syscall 4
6. Python reads MARS stdout and parses the result
7. GUI updates with the result and highlights the found element

---

## MIPS Backend

Both .asm files use pure MIPS assembly:
- Registers: $a0 (base address), $a1 (size), $a2 (target), $v0 (return)
- syscall 5 = read integer
- syscall 4 = print string
- syscall 10 = exit

Linear Search: O(n) — works on any array
Binary Search: O(log n) — requires sorted array

---

## Test Cases

| Array            | Target | Method | Expected |
|-----------------|--------|--------|----------|
| 5, 8, 2, 10, 7  | 10     | Linear | Found at index 3 |
| 5, 8, 2, 10, 7  | 99     | Linear | Not Found (-1) |
| 1, 3, 5, 7, 9   | 7      | Binary | Found at index 3 |
| 1, 3, 5, 7, 9   | 4      | Binary | Not Found (-1) |
| 42              | 42     | Linear | Found at index 0 |
