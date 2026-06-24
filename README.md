# Einfach - A German-Based Programming Language

Einfach is a simple programming language interpreter written in Python with all keywords and syntax in German.

## Keywords

### Deklarationen
- `variable` - Variable declaration
- `funktion` - Function declaration

### Kontrollfluss
- `wenn` - if statement
- `sonst` - else statement
- `waehrend` - while loop
- `fuer` - for loop (with `in`)
- `zurueck` - return statement

### Ein-/Ausgabe
- `drucke` - print statement
- `eingabe` - input function

### Operatoren
- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Comparison: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Logical: `&&` (and), `||` (or), `!` (not)

### Konstanten
- `wahr` - true
- `falsch` - false

## Usage

### Run a file:
```bash
python main.py program.einfach
```

### Interactive mode:
```bash
python main.py
```

## Examples

### Hello World
```einfach
drucke "Hallo, Welt!";
```

### Variables
```einfach
variable x = 10;
variable y = 20;
drucke x + y;
```

### Functions
```einfach
funktion quadrat(x) {
    zurueck x * x;
}

drucke quadrat(5);
```

### Conditionals
```einfach
variable age = 18;

wenn (age >= 18) {
    drucke "Erwachsener";
} sonst {
    drucke "Kind";
}
```

### Loops
```einfach
variable i = 1;
waehrend (i <= 5) {
    drucke i;
    i = i + 1;
}
```

## Architecture

- **lexer.py** - Tokenizes source code into tokens
- **parser.py** - Parses tokens into an Abstract Syntax Tree (AST)
- **interpreter.py** - Executes the AST with an environment/scope system
- **main.py** - Entry point with REPL and file execution

## Features

- Variables with dynamic typing
- User-defined functions with closures
- Conditional statements (if/else)
- Loops (while, for)
- Arithmetic and logical operations
- Built-in functions: `drucke()`, `eingabe()`, `zahl()`, `text()`, `laenge()`
- Comments with `#`
- String and numeric literals
- Boolean values

## Built-in Functions

- `drucke(wert)` - Print a value
- `eingabe()` - Get user input
- `zahl(wert)` - Convert to number
- `text(wert)` - Convert to string
- `laenge(wert)` - Get length
