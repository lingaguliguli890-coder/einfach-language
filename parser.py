"""
Parser for Einfach - Builds an Abstract Syntax Tree (AST)
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional, Any
from lexer import Token, TokenType, Lexer

# AST Node Types
@dataclass
class ASTNode:
    """Base class for AST nodes"""
    pass

@dataclass
class Programm(ASTNode):
    """Root node representing the entire program"""
    aussagen: List[ASTNode]

@dataclass
class VariablenDeklaration(ASTNode):
    """variable name = wert;"""
    name: str
    wert: ASTNode

@dataclass
class Zuweisung(ASTNode):
    """name = wert;"""
    name: str
    wert: ASTNode

@dataclass
class WennAussage(ASTNode):
    """wenn (bedingung) { ... } sonst { ... }"""
    bedingung: ASTNode
    koerper: List[ASTNode]
    sonst_koerper: Optional[List[ASTNode]] = None

@dataclass
class WaehrendSchleife(ASTNode):
    """waehrend (bedingung) { ... }"""
    bedingung: ASTNode
    koerper: List[ASTNode]

@dataclass
class FuerSchleife(ASTNode):
    """fuer (variable in iterable) { ... }"""
    variable: str
    iterable: ASTNode
    koerper: List[ASTNode]

@dataclass
class FunktionsDeklaration(ASTNode):
    """funktion name(parameter) { ... }"""
    name: str
    parameter: List[str]
    koerper: List[ASTNode]

@dataclass
class FunktionsAufruf(ASTNode):
    """name(argumente)"""
    name: str
    argumente: List[ASTNode]

@dataclass
class ZurueckAussage(ASTNode):
    """zurueck wert;"""
    wert: Optional[ASTNode] = None

@dataclass
class DruckeAussage(ASTNode):
    """drucke wert;"""
    wert: ASTNode

@dataclass
class EingabeAussage(ASTNode):
    """eingabe();"""
    pass

@dataclass
class BinaereOperation(ASTNode):
    """linke operationen rechts"""
    linke: ASTNode
    operator: str
    rechts: ASTNode

@dataclass
class UnaeareOperation(ASTNode):
    """operator wert"""
    operator: str
    wert: ASTNode

@dataclass
class Zahl(ASTNode):
    """Numeric literal"""
    wert: float

@dataclass
class Text(ASTNode):
    """String literal"""
    wert: str

@dataclass
class Boolean(ASTNode):
    """Boolean literal"""
    wert: bool

@dataclass
class Kennung(ASTNode):
    """Variable or function name"""
    name: str

class Parser:
    """Parser for Einfach language"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def analysiere(self) -> Programm:
        """Parse the token stream into an AST"""
        aussagen = []
        
        while not self._schaue_aktuellen(TokenType.EOF):
            aussagen.append(self._lese_aussage())
        
        return Programm(aussagen)
    
    def _schaue_aktuellen(self, typ: TokenType) -> bool:
        """Check if current token is of given type"""
        return self._aktuelles_token().typ == typ
    
    def _schaue_voraus(self, typ: TokenType) -> bool:
        """Check if next token is of given type"""
        if self.position + 1 < len(self.tokens):
            return self.tokens[self.position + 1].typ == typ
        return False
    
    def _aktuelles_token(self) -> Token:
        """Get current token"""
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return self.tokens[-1]  # EOF
    
    def _konsumiere(self, typ: TokenType) -> Token:
        """Consume and return token of given type"""
        token = self._aktuelles_token()
        if token.typ != typ:
            raise SyntaxError(f"Erwartet {typ}, erhalten {token.typ} in Zeile {token.zeile}")
        self.position += 1
        return token
    
    def _naechstes_token(self) -> Token:
        """Advance to next token and return it"""
        self.position += 1
        return self._aktuelles_token()
    
    def _lese_aussage(self) -> ASTNode:
        """Parse a statement"""
        if self._schaue_aktuellen(TokenType.VARIABLE):
            return self._lese_variablen_deklaration()
        elif self._schaue_aktuellen(TokenType.WENN):
            return self._lese_wenn_aussage()
        elif self._schaue_aktuellen(TokenType.WAEHREND):
            return self._lese_waehrend_schleife()
        elif self._schaue_aktuellen(TokenType.FUER):
            return self._lese_fuer_schleife()
        elif self._schaue_aktuellen(TokenType.FUNKTION):
            return self._lese_funktion_deklaration()
        elif self._schaue_aktuellen(TokenType.ZURUECK):
            return self._lese_zurueck_aussage()
        elif self._schaue_aktuellen(TokenType.DRUCKE):
            return self._lese_drucke_aussage()
        elif self._schaue_aktuellen(TokenType.KENNUNG):
            # Could be assignment or function call
            name_token = self._konsumiere(TokenType.KENNUNG)
            
            if self._schaue_aktuellen(TokenType.ZUWEISUNG):
                self._konsumiere(TokenType.ZUWEISUNG)
                wert = self._lese_ausdruck()
                self._konsumiere(TokenType.SEMIKOLON)
                return Zuweisung(name_token.wert, wert)
            elif self._schaue_aktuellen(TokenType.KLAMMER_AUF):
                # Function call
                self.position -= 1  # Back up
                return self._lese_ausdruck()
            else:
                raise SyntaxError(f"Unerwartetes Token: {self._aktuelles_token().typ}")
        else:
            raise SyntaxError(f"Unerwartete Aussage: {self._aktuelles_token().typ}")
    
    def _lese_variablen_deklaration(self) -> VariablenDeklaration:
        """variable name = wert;"""
        self._konsumiere(TokenType.VARIABLE)
        name_token = self._konsumiere(TokenType.KENNUNG)
        self._konsumiere(TokenType.ZUWEISUNG)
        wert = self._lese_ausdruck()
        self._konsumiere(TokenType.SEMIKOLON)
        return VariablenDeklaration(name_token.wert, wert)
    
    def _lese_wenn_aussage(self) -> WennAussage:
        """wenn (bedingung) { ... } [sonst { ... }]"""
        self._konsumiere(TokenType.WENN)
        self._konsumiere(TokenType.KLAMMER_AUF)
        bedingung = self._lese_ausdruck()
        self._konsumiere(TokenType.KLAMMER_ZU)
        
        self._konsumiere(TokenType.GESCHWEIFTE_AUF)
        koerper = self._lese_block()
        self._konsumiere(TokenType.GESCHWEIFTE_ZU)
        
        sonst_koerper = None
        if self._schaue_aktuellen(TokenType.SONST):
            self._konsumiere(TokenType.SONST)
            self._konsumiere(TokenType.GESCHWEIFTE_AUF)
            sonst_koerper = self._lese_block()
            self._konsumiere(TokenType.GESCHWEIFTE_ZU)
        
        return WennAussage(bedingung, koerper, sonst_koerper)
    
    def _lese_waehrend_schleife(self) -> WaehrendSchleife:
        """waehrend (bedingung) { ... }"""
        self._konsumiere(TokenType.WAEHREND)
        self._konsumiere(TokenType.KLAMMER_AUF)
        bedingung = self._lese_ausdruck()
        self._konsumiere(TokenType.KLAMMER_ZU)
        
        self._konsumiere(TokenType.GESCHWEIFTE_AUF)
        koerper = self._lese_block()
        self._konsumiere(TokenType.GESCHWEIFTE_ZU)
        
        return WaehrendSchleife(bedingung, koerper)
    
    def _lese_fuer_schleife(self) -> FuerSchleife:
        """fuer (variable in iterable) { ... }"""
        self._konsumiere(TokenType.FUER)
        self._konsumiere(TokenType.KLAMMER_AUF)
        variable_token = self._konsumiere(TokenType.KENNUNG)
        self._konsumiere(TokenType.IN)
        iterable = self._lese_ausdruck()
        self._konsumiere(TokenType.KLAMMER_ZU)
        
        self._konsumiere(TokenType.GESCHWEIFTE_AUF)
        koerper = self._lese_block()
        self._konsumiere(TokenType.GESCHWEIFTE_ZU)
        
        return FuerSchleife(variable_token.wert, iterable, koerper)
    
    def _lese_funktion_deklaration(self) -> FunktionsDeklaration:
        """funktion name(parameter1, parameter2) { ... }"""
        self._konsumiere(TokenType.FUNKTION)
        name_token = self._konsumiere(TokenType.KENNUNG)
        
        self._konsumiere(TokenType.KLAMMER_AUF)
        parameter = []
        if not self._schaue_aktuellen(TokenType.KLAMMER_ZU):
            parameter.append(self._konsumiere(TokenType.KENNUNG).wert)
            while self._schaue_aktuellen(TokenType.KOMMA):
                self._konsumiere(TokenType.KOMMA)
                parameter.append(self._konsumiere(TokenType.KENNUNG).wert)
        self._konsumiere(TokenType.KLAMMER_ZU)
        
        self._konsumiere(TokenType.GESCHWEIFTE_AUF)
        koerper = self._lese_block()
        self._konsumiere(TokenType.GESCHWEIFTE_ZU)
        
        return FunktionsDeklaration(name_token.wert, parameter, koerper)
    
    def _lese_zurueck_aussage(self) -> ZurueckAussage:
        """zurueck [wert];"""
        self._konsumiere(TokenType.ZURUECK)
        
        wert = None
        if not self._schaue_aktuellen(TokenType.SEMIKOLON):
            wert = self._lese_ausdruck()
        
        self._konsumiere(TokenType.SEMIKOLON)
        return ZurueckAussage(wert)
    
    def _lese_drucke_aussage(self) -> DruckeAussage:
        """drucke wert;"""
        self._konsumiere(TokenType.DRUCKE)
        wert = self._lese_ausdruck()
        self._konsumiere(TokenType.SEMIKOLON)
        return DruckeAussage(wert)
    
    def _lese_block(self) -> List[ASTNode]:
        """Parse a block of statements"""
        aussagen = []
        while not self._schaue_aktuellen(TokenType.GESCHWEIFTE_ZU):
            aussagen.append(self._lese_aussage())
        return aussagen
    
    def _lese_ausdruck(self) -> ASTNode:
        """Parse an expression using precedence climbing"""
        return self._lese_oder()
    
    def _lese_oder(self) -> ASTNode:
        """Parse OR expression"""
        linke = self._lese_und()
        
        while self._schaue_aktuellen(TokenType.ODER):
            operator = self._konsumiere(TokenType.ODER).wert
            rechts = self._lese_und()
            linke = BinaereOperation(linke, operator, rechts)
        
        return linke
    
    def _lese_und(self) -> ASTNode:
        """Parse AND expression"""
        linke = self._lese_vergleich()
        
        while self._schaue_aktuellen(TokenType.UND):
            operator = self._konsumiere(TokenType.UND).wert
            rechts = self._lese_vergleich()
            linke = BinaereOperation(linke, operator, rechts)
        
        return linke
    
    def _lese_vergleich(self) -> ASTNode:
        """Parse comparison expression"""
        linke = self._lese_addition()
        
        while self._schaue_aktuellen(TokenType.GLEICH) or \
              self._schaue_aktuellen(TokenType.UNGLEICH) or \
              self._schaue_aktuellen(TokenType.KLEINER) or \
              self._schaue_aktuellen(TokenType.GROESSER) or \
              self._schaue_aktuellen(TokenType.KLEINER_GLEICH) or \
              self._schaue_aktuellen(TokenType.GROESSER_GLEICH):
            
            if self._schaue_aktuellen(TokenType.GLEICH):
                operator = self._konsumiere(TokenType.GLEICH).wert
            elif self._schaue_aktuellen(TokenType.UNGLEICH):
                operator = self._konsumiere(TokenType.UNGLEICH).wert
            elif self._schaue_aktuellen(TokenType.KLEINER):
                operator = self._konsumiere(TokenType.KLEINER).wert
            elif self._schaue_aktuellen(TokenType.GROESSER):
                operator = self._konsumiere(TokenType.GROESSER).wert
            elif self._schaue_aktuellen(TokenType.KLEINER_GLEICH):
                operator = self._konsumiere(TokenType.KLEINER_GLEICH).wert
            else:
                operator = self._konsumiere(TokenType.GROESSER_GLEICH).wert
            
            rechts = self._lese_addition()
            linke = BinaereOperation(linke, operator, rechts)
        
        return linke
    
    def _lese_addition(self) -> ASTNode:
        """Parse addition/subtraction expression"""
        linke = self._lese_multiplikation()
        
        while self._schaue_aktuellen(TokenType.PLUS) or self._schaue_aktuellen(TokenType.MINUS):
            if self._schaue_aktuellen(TokenType.PLUS):
                operator = self._konsumiere(TokenType.PLUS).wert
            else:
                operator = self._konsumiere(TokenType.MINUS).wert
            
            rechts = self._lese_multiplikation()
            linke = BinaereOperation(linke, operator, rechts)
        
        return linke
    
    def _lese_multiplikation(self) -> ASTNode:
        """Parse multiplication/division expression"""
        linke = self._lese_unaere()
        
        while self._schaue_aktuellen(TokenType.STERN) or \
              self._schaue_aktuellen(TokenType.SCHRAEGSTRICH) or \
              self._schaue_aktuellen(TokenType.PROZENT):
            
            if self._schaue_aktuellen(TokenType.STERN):
                operator = self._konsumiere(TokenType.STERN).wert
            elif self._schaue_aktuellen(TokenType.SCHRAEGSTRICH):
                operator = self._konsumiere(TokenType.SCHRAEGSTRICH).wert
            else:
                operator = self._konsumiere(TokenType.PROZENT).wert
            
            rechts = self._lese_unaere()
            linke = BinaereOperation(linke, operator, rechts)
        
        return linke
    
    def _lese_unaere(self) -> ASTNode:
        """Parse unary expression"""
        if self._schaue_aktuellen(TokenType.NICHT):
            operator = self._konsumiere(TokenType.NICHT).wert
            wert = self._lese_unaere()
            return UnaeareOperation(operator, wert)
        elif self._schaue_aktuellen(TokenType.MINUS):
            operator = self._konsumiere(TokenType.MINUS).wert
            wert = self._lese_unaere()
            return UnaeareOperation(operator, wert)
        
        return self._lese_primaer()
    
    def _lese_primaer(self) -> ASTNode:
        """Parse primary expression"""
        # Numbers
        if self._schaue_aktuellen(TokenType.ZAHL):
            token = self._konsumiere(TokenType.ZAHL)
            return Zahl(token.wert)
        
        # Strings
        elif self._schaue_aktuellen(TokenType.TEXT):
            token = self._konsumiere(TokenType.TEXT)
            return Text(token.wert)
        
        # Booleans
        elif self._schaue_aktuellen(TokenType.WAHR):
            self._konsumiere(TokenType.WAHR)
            return Boolean(True)
        
        elif self._schaue_aktuellen(TokenType.FALSCH):
            self._konsumiere(TokenType.FALSCH)
            return Boolean(False)
        
        # Identifiers or function calls
        elif self._schaue_aktuellen(TokenType.KENNUNG):
            name_token = self._konsumiere(TokenType.KENNUNG)
            
            if self._schaue_aktuellen(TokenType.KLAMMER_AUF):
                self._konsumiere(TokenType.KLAMMER_AUF)
                argumente = []
                if not self._schaue_aktuellen(TokenType.KLAMMER_ZU):
                    argumente.append(self._lese_ausdruck())
                    while self._schaue_aktuellen(TokenType.KOMMA):
                        self._konsumiere(TokenType.KOMMA)
                        argumente.append(self._lese_ausdruck())
                self._konsumiere(TokenType.KLAMMER_ZU)
                return FunktionsAufruf(name_token.wert, argumente)
            else:
                return Kennung(name_token.wert)
        
        # Parenthesized expression
        elif self._schaue_aktuellen(TokenType.KLAMMER_AUF):
            self._konsumiere(TokenType.KLAMMER_AUF)
            ausdruck = self._lese_ausdruck()
            self._konsumiere(TokenType.KLAMMER_ZU)
            return ausdruck
        
        else:
            raise SyntaxError(f"Unerwartetes Primaer-Token: {self._aktuelles_token().typ}")
