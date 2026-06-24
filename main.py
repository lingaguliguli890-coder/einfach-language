#!/usr/bin/env python3
"""
Einfach - A German-based Programming Language Interpreter
Main entry point for running Einfach programs
"""

import sys
from pathlib import Path
from lexer import Lexer
from parser import Parser
from interpreter import Interpreter

def ausfuehren_datei(dateiname: str):
    """Execute a Einfach program from a file"""
    try:
        # Read the file
        with open(dateiname, 'r', encoding='utf-8') as f:
            code = f.read()
        
        # Tokenize
        lexer = Lexer(code)
        tokens = lexer.tokenisiere()
        
        # Parse
        parser = Parser(tokens)
        ast = parser.analysiere()
        
        # Interpret
        interpreter = Interpreter()
        interpreter.interpretiere(ast)
        
    except FileNotFoundError:
        print(f"Fehler: Datei '{dateiname}' nicht gefunden", file=sys.stderr)
        sys.exit(1)
    except SyntaxError as e:
        print(f"Syntaxfehler: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Fehler: {e}", file=sys.stderr)
        sys.exit(1)

def interaktive_shell():
    """Interactive REPL for Einfach"""
    interpreter = Interpreter()
    print("Einfach Interpreter v1.0")
    print("Geben Sie 'ende' ein zum Beenden")
    print()
    
    while True:
        try:
            user_input = input(">>> ")
            
            if user_input.lower() == 'ende':
                break
            
            if not user_input.strip():
                continue
            
            # Tokenize
            lexer = Lexer(user_input)
            tokens = lexer.tokenisiere()
            
            # Parse
            parser = Parser(tokens)
            ast = parser.analysiere()
            
            # Interpret
            interpreter.interpretiere(ast)
            
        except SyntaxError as e:
            print(f"Syntaxfehler: {e}")
        except Exception as e:
            print(f"Fehler: {e}")

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        # Execute file
        dateiname = sys.argv[1]
        ausfuehren_datei(dateiname)
    else:
        # Interactive mode
        interaktive_shell()

if __name__ == '__main__':
    main()
