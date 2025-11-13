# Advanced Password Generator (Tkinter)

A small desktop application built with Python and Tkinter for generating cryptographically secure passwords with advanced options.

## Features

- Choose password length (4–128)
- Select character sets: lowercase, UPPERCASE, digits, symbols
- Exclude specific characters (useful to avoid ambiguous characters like `O`, `0`, `I`, `l`)
- Enforce security rules (guarantees at least 1 char from each selected set)
- Cryptographically secure randomization using `secrets`
- Clipboard integration (copy generated password)
- Password strength estimation (approximate entropy in bits)
- History of generated passwords (double-click to copy)
- Save a generated password to a text file

## Requirements

- Python 3.8 or newer
- Uses only the Python standard library (no external packages required)
- On Linux, you may need to install `tk` packages (e.g. `python3-tk`)

## Installation & Running

1. Clone the repo:
   ```bash
   git clone https://github.com/<your-username>/advanced-password-generator.git
   cd advanced-password-generator
