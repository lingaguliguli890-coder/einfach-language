"""
Lexer for Einfach - A German-based Programming Language
Tokenizes German keywords and symbols into a token stream
"""

import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional

class TokenType(Enum):
    """Token types for Einfach"""
    # Literals
    ZAHL = auto()           # Number
    TEXT = auto()           # String
    WAHR = auto()           # true
    FALSCH = auto()         # false
    
    # Keywords
    VARIABLE = auto()       # variable declaration
    WENN = auto()           # if
    SONST = auto()          # else
    WAEHREND = auto()        # while
    FUER = auto()            # for
    FUNKTION = auto()       # function
    ZURUECK = auto()         # return
    DRUCKE = auto()         # print
    EINGABE = auto()        # input
    IN = auto()             # in
    
    # Identifiers and operators
    KENNUNG = auto()        # identifier
    PLUS = auto()
    MINUS = auto()
    STERN = auto()          # *
    SCHRAEGSTRICH = auto()   # /
    PROZENT = auto()        # %
    GLEICH = auto()          # ==
    UNGLEICH = auto()        # !=
    KLEINER = auto()        # <
    GROESSER = auto()        # >
    KLEINER_GLEICH = auto() # <=
    GROESSER_GLEICH = auto() # >=
    ZUWEISUNG = auto()      # =
    UND = auto()            # &&
    ODER = auto()           # ||
    NICHT = auto()          # !
    
    # Delimiters
    KLAMMER_AUF = auto()    # (
    KLAMMER_ZU = auto()     # )
    GESCHWEIFTE_AUF = auto() # {
    GESCHWEIFTE_ZU = auto()  # }
    KOMMA = auto()          # ,
    SEMIKOLON = auto()      # ;
    DOPPELPUNKT = auto()    # :
    
    # Special
    EOF = auto()
    FEHLER = auto()

@dataclass
class Token:
    """Represents a single token"""
    typ: TokenType
    wert: any
    zeile: int
    spalte: int

class Lexer:
    """Lexer for Einfach language"""
    
    SCHLUESSELWOERTER = {
        'variable': TokenType.VARIABLE,
        'wenn': TokenType.WENN,
        'sonst': TokenType.SONST,
        'waehrend': TokenType.WAEHREND,
        'fuer': TokenType.FUER,
        'funktion': TokenType.FUNKTION,
        'zurueck': TokenType.ZURUECK,
        'drucke': TokenType.DRUCKE,
        'eingabe': TokenType.EINGABE,
        'in': TokenType.IN,
        'wahr': TokenType.WAHR,
        'falsch': TokenType.FALSCH,
    }
    
    def __init__(self, code: str):
        self.code = code
        self.position = 0
        self.zeile = 1
        self.spalte = 1
        self.tokens: List[Token] = []
    
    def tokenisiere(self) -> List[Token]:
        """Tokenize the entire code"""
        while self.position < len(self.code):
            self._ueberspringe_leerzeichen()
            
            if self.position >= len(self.code):
                break
            
            # Skip comments
            if self._schaue_voraus('#'):
                self._ueberspringe_kommentar()
                continue
            
            zeichen = self.code[self.position]
            
            # Numbers
            if zeichen.isdigit():
                self._lese_zahl()
            # Strings
            elif zeichen in '"\'':
                self._lese_text(zeichen)
            # Identifiers and keywords
            elif zeichen.isalpha() or zeichen == '_':
                self._lese_kennung()
            # Operators and delimiters
            else:
                self._lese_operator()
        
        self.tokens.append(Token(TokenType.EOF, None, self.zeile, self.spalte))
        return self.tokens
    
    def _schaue_voraus(self, expected: str) -> bool:
        """Check if current character matches expected"""
        if self.position < len(self.code):
            return self.code[self.position] == expected
        return False
    
    def _schaue_zwei_voraus(self, expected: str) -> bool:
        """Check if next two characters match expected"""
        if self.position + 1 < len(self.code):
            return self.code[self.position:self.position + 2] == expected
        return False
    
    def _ueberspringe_leerzeichen(self):
        """Skip whitespace and update position"""
        while self.position < len(self.code) and self.code[self.position].isspace():
            if self.code[self.position] == '\n':
                self.zeile += 1
                self.spalte = 1
            else:
                self.spalte += 1
            self.position += 1
    
    def _ueberspringe_kommentar(self):
        """Skip comment until end of line"""
        while self.position < len(self.code) and self.code[self.position] != '\n':
            self.position += 1
    
    def _lese_zahl(self):
        """Read a number token"""
        start_spalte = self.spalte
        zahl_str = ''
        
        while self.position < len(self.code) and (self.code[self.position].isdigit() or self.code[self.position] == '.'):
            zahl_str += self.code[self.position]
            self.position += 1
            self.spalte += 1
        
        # Try to parse as int first, then float
        try:
            wert = int(zahl_str)
        except ValueError:
            wert = float(zahl_str)
        
        self.tokens.append(Token(TokenType.ZAHL, wert, self.zeile, start_spalte))
    
    def _lese_text(self, anfuehrungszeichen: str):
        """Read a string token"""
        start_spalte = self.spalte
        self.position += 1  # Skip opening quote
        self.spalte += 1
        text = ''
        
        while self.position < len(self.code) and self.code[self.position] != anfuehrungszeichen:
            if self.code[self.position] == '\\' and self.position + 1 < len(self.code):
                # Handle escape sequences
                self.position += 1
                self.spalte += 1
                escape_char = self.code[self.position]
                if escape_char == 'n':
                    text += '\n'
                elif escape_char == 't':
                    text += '\t'
                elif escape_char == '\\':
                    text += '\\'
                elif escape_char == anfuehrungszeichen:
                    text += anfuehrungszeichen
                else:
                    text += escape_char
            else:
                text += self.code[self.position]
            
            if self.code[self.position] == '\n':
                self.zeile += 1
                self.spalte = 1
            else:
                self.spalte += 1
            
            self.position += 1
        
        if self.position < len(self.code):
            self.position += 1  # Skip closing quote
            self.spalte += 1
        
        self.tokens.append(Token(TokenType.TEXT, text, self.zeile, start_spalte))
    
    def _lese_kennung(self):
        """Read identifier or keyword token"""
        start_spalte = self.spalte
        kennung = ''
        
        while self.position < len(self.code) and (self.code[self.position].isalnum() or self.code[self.position] == '_'):
            kennung += self.code[self.position]
            self.position += 1
            self.spalte += 1
        
        # Check if it's a keyword
        token_typ = self.SCHLUESSELWOERTER.get(kennung, TokenType.KENNUNG)
        self.tokens.append(Token(token_typ, kennung, self.zeile, start_spalte))
    
    def _lese_operator(self):
        """Read operator or delimiter token"""
        start_spalte = self.spalte
        zeichen = self.code[self.position]
        
        # Two-character operators
        if self._schaue_zwei_voraus('=='):
            self.tokens.append(Token(TokenType.GLEICH, '==', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        elif self._schaue_zwei_voraus('!='):
            self.tokens.append(Token(TokenType.UNGLEICH, '!=', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        elif self._schaue_zwei_voraus('<='):
            self.tokens.append(Token(TokenType.KLEINER_GLEICH, '<=', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        elif self._schaue_zwei_voraus('>='):
            self.tokens.append(Token(TokenType.GROESSER_GLEICH, '>=', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        elif self._schaue_zwei_voraus('&&'):
            self.tokens.append(Token(TokenType.UND, '&&', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        elif self._schaue_zwei_voraus('||'):
            self.tokens.append(Token(TokenType.ODER, '||', self.zeile, start_spalte))
            self.position += 2
            self.spalte += 2
        # Single-character operators
        elif zeichen == '+':
            self.tokens.append(Token(TokenType.PLUS, '+', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '-':
            self.tokens.append(Token(TokenType.MINUS, '-', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '*':
            self.tokens.append(Token(TokenType.STERN, '*', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '/':
            self.tokens.append(Token(TokenType.SCHRAEGSTRICH, '/', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '%':
            self.tokens.append(Token(TokenType.PROZENT, '%', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '<':
            self.tokens.append(Token(TokenType.KLEINER, '<', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '>':
            self.tokens.append(Token(TokenType.GROESSER, '>', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '=':
            self.tokens.append(Token(TokenType.ZUWEISUNG, '=', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '!':
            self.tokens.append(Token(TokenType.NICHT, '!', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '(':
            self.tokens.append(Token(TokenType.KLAMMER_AUF, '(', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == ')':
            self.tokens.append(Token(TokenType.KLAMMER_ZU, ')', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '{':
            self.tokens.append(Token(TokenType.GESCHWEIFTE_AUF, '{', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == '}':
            self.tokens.append(Token(TokenType.GESCHWEIFTE_ZU, '}', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == ',':
            self.tokens.append(Token(TokenType.KOMMA, ',', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == ';':
            self.tokens.append(Token(TokenType.SEMIKOLON, ';', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        elif zeichen == ':':
            self.tokens.append(Token(TokenType.DOPPELPUNKT, ':', self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
        else:
            self.tokens.append(Token(TokenType.FEHLER, zeichen, self.zeile, start_spalte))
            self.position += 1
            self.spalte += 1
