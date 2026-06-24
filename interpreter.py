"""
Interpreter for Einfach - Executes the Abstract Syntax Tree
"""

from typing import Any, Dict, List, Optional
from parser import (
    ASTNode, Programm, VariablenDeklaration, Zuweisung, WennAussage,
    WaehrendSchleife, FuerSchleife, FunktionsDeklaration, FunktionsAufruf,
    ZurueckAussage, DruckeAussage, EingabeAussage, BinaereOperation,
    UnaeareOperation, Zahl, Text, Boolean, Kennung
)

class RueckgabeWert(Exception):
    """Exception used for function returns"""
    def __init__(self, wert: Any):
        self.wert = wert

class UnterbrechungsSchleife(Exception):
    """Exception used for loop breaks"""
    pass

class WeitereSchleife(Exception):
    """Exception used for loop continues"""
    pass

class Umgebung:
    """Environment for variable and function storage"""
    def __init__(self, uebergeordnet: Optional['Umgebung'] = None):
        self.uebergeordnet = uebergeordnet
        self.variablen: Dict[str, Any] = {}
    
    def setze(self, name: str, wert: Any):
        """Set a variable in current environment"""
        self.variablen[name] = wert
    
    def gib(self, name: str) -> Any:
        """Get a variable, checking parent environments if needed"""
        if name in self.variablen:
            return self.variablen[name]
        elif self.uebergeordnet:
            return self.uebergeordnet.gib(name)
        else:
            raise NameError(f"Variable '{name}' nicht definiert")
    
    def existiert(self, name: str) -> bool:
        """Check if variable exists"""
        if name in self.variablen:
            return True
        elif self.uebergeordnet:
            return self.uebergeordnet.existiert(name)
        return False

class Funktion:
    """Represents a user-defined function"""
    def __init__(self, name: str, parameter: List[str], koerper: List[ASTNode], umgebung: Umgebung):
        self.name = name
        self.parameter = parameter
        self.koerper = koerper
        self.umgebung = umgebung  # Closure environment

class Interpreter:
    """Interpreter for Einfach language"""
    
    def __init__(self):
        self.globale_umgebung = Umgebung()
        self._registriere_eingebaute_funktionen()
    
    def _registriere_eingebaute_funktionen(self):
        """Register built-in functions"""
        # Built-in function stubs - will be handled specially in function call
        pass
    
    def interpretiere(self, programm: Programm) -> Any:
        """Execute the program"""
        return self._ausfuehren_block(programm.aussagen, self.globale_umgebung)
    
    def _ausfuehren_block(self, aussagen: List[ASTNode], umgebung: Umgebung) -> Any:
        """Execute a block of statements"""
        ergebnis = None
        for aussage in aussagen:
            ergebnis = self._ausfuehren(aussage, umgebung)
        return ergebnis
    
    def _ausfuehren(self, knoten: ASTNode, umgebung: Umgebung) -> Any:
        """Execute a single AST node"""
        
        if isinstance(knoten, VariablenDeklaration):
            wert = self._bewerte_ausdruck(knoten.wert, umgebung)
            umgebung.setze(knoten.name, wert)
            return wert
        
        elif isinstance(knoten, Zuweisung):
            wert = self._bewerte_ausdruck(knoten.wert, umgebung)
            if umgebung.existiert(knoten.name):
                umgebung.setze(knoten.name, wert)
            else:
                raise NameError(f"Variable '{knoten.name}' nicht definiert")
            return wert
        
        elif isinstance(knoten, WennAussage):
            bedingung = self._bewerte_ausdruck(knoten.bedingung, umgebung)
            if self._ist_wahr(bedingung):
                return self._ausfuehren_block(knoten.koerper, umgebung)
            elif knoten.sonst_koerper:
                return self._ausfuehren_block(knoten.sonst_koerper, umgebung)
            return None
        
        elif isinstance(knoten, WaehrendSchleife):
            ergebnis = None
            while self._ist_wahr(self._bewerte_ausdruck(knoten.bedingung, umgebung)):
                try:
                    ergebnis = self._ausfuehren_block(knoten.koerper, umgebung)
                except WeitereSchleife:
                    continue
                except UnterbrechungsSchleife:
                    break
            return ergebnis
        
        elif isinstance(knoten, FuerSchleife):
            iterable = self._bewerte_ausdruck(knoten.iterable, umgebung)
            ergebnis = None
            
            # Handle different iterable types
            if isinstance(iterable, (list, tuple)):
                items = iterable
            elif isinstance(iterable, str):
                items = list(iterable)
            elif isinstance(iterable, range):
                items = list(iterable)
            else:
                raise TypeError(f"Kann nicht ueber {type(iterable)} iterieren")
            
            for item in items:
                umgebung.setze(knoten.variable, item)
                try:
                    ergebnis = self._ausfuehren_block(knoten.koerper, umgebung)
                except WeitereSchleife:
                    continue
                except UnterbrechungsSchleife:
                    break
            
            return ergebnis
        
        elif isinstance(knoten, FunktionsDeklaration):
            funk = Funktion(knoten.name, knoten.parameter, knoten.koerper, umgebung)
            umgebung.setze(knoten.name, funk)
            return funk
        
        elif isinstance(knoten, ZurueckAussage):
            wert = None
            if knoten.wert:
                wert = self._bewerte_ausdruck(knoten.wert, umgebung)
            raise RueckgabeWert(wert)
        
        elif isinstance(knoten, DruckeAussage):
            wert = self._bewerte_ausdruck(knoten.wert, umgebung)
            print(self._zu_zeichenkette(wert))
            return wert
        
        elif isinstance(knoten, EingabeAussage):
            return input()
        
        else:
            return self._bewerte_ausdruck(knoten, umgebung)
    
    def _bewerte_ausdruck(self, ausdruck: ASTNode, umgebung: Umgebung) -> Any:
        """Evaluate an expression"""
        
        if isinstance(ausdruck, Zahl):
            return ausdruck.wert
        
        elif isinstance(ausdruck, Text):
            return ausdruck.wert
        
        elif isinstance(ausdruck, Boolean):
            return ausdruck.wert
        
        elif isinstance(ausdruck, Kennung):
            return umgebung.gib(ausdruck.name)
        
        elif isinstance(ausdruck, BinaereOperation):
            linke = self._bewerte_ausdruck(ausdruck.linke, umgebung)
            rechts = self._bewerte_ausdruck(ausdruck.rechts, umgebung)
            
            if ausdruck.operator == '+':
                return linke + rechts
            elif ausdruck.operator == '-':
                return linke - rechts
            elif ausdruck.operator == '*':
                return linke * rechts
            elif ausdruck.operator == '/':
                if isinstance(linke, float) or isinstance(rechts, float):
                    return linke / rechts
                else:
                    return linke // rechts  # Integer division
            elif ausdruck.operator == '%':
                return linke % rechts
            elif ausdruck.operator == '==':
                return linke == rechts
            elif ausdruck.operator == '!=':
                return linke != rechts
            elif ausdruck.operator == '<':
                return linke < rechts
            elif ausdruck.operator == '>':
                return linke > rechts
            elif ausdruck.operator == '<=':
                return linke <= rechts
            elif ausdruck.operator == '>=':
                return linke >= rechts
            elif ausdruck.operator == '&&':
                return self._ist_wahr(linke) and self._ist_wahr(rechts)
            elif ausdruck.operator == '||':
                return self._ist_wahr(linke) or self._ist_wahr(rechts)
            else:
                raise RuntimeError(f"Unbekannter Operator: {ausdruck.operator}")
        
        elif isinstance(ausdruck, UnaeareOperation):
            wert = self._bewerte_ausdruck(ausdruck.wert, umgebung)
            
            if ausdruck.operator == '-':
                return -wert
            elif ausdruck.operator == '!':
                return not self._ist_wahr(wert)
            else:
                raise RuntimeError(f"Unbekannter unaearer Operator: {ausdruck.operator}")
        
        elif isinstance(ausdruck, FunktionsAufruf):
            return self._rufe_funktion_auf(ausdruck.name, ausdruck.argumente, umgebung)
        
        else:
            raise RuntimeError(f"Unbekannter Ausdruckstyp: {type(ausdruck)}")
    
    def _rufe_funktion_auf(self, name: str, argumente: List[ASTNode], umgebung: Umgebung) -> Any:
        """Call a function"""
        
        # Built-in functions
        if name == 'eingabe':
            return input()
        elif name == 'zahl':
            if not argumente:
                raise ValueError("zahl() erfordert ein Argument")
            wert = self._bewerte_ausdruck(argumente[0], umgebung)
            try:
                return int(wert)
            except ValueError:
                return float(wert)
        elif name == 'text':
            if not argumente:
                raise ValueError("text() erfordert ein Argument")
            return str(self._bewerte_ausdruck(argumente[0], umgebung))
        elif name == 'laenge':
            if not argumente:
                raise ValueError("laenge() erfordert ein Argument")
            return len(self._bewerte_ausdruck(argumente[0], umgebung))
        
        # User-defined functions
        funk = umgebung.gib(name)
        if not isinstance(funk, Funktion):
            raise TypeError(f"'{name}' ist keine Funktion")
        
        if len(argumente) != len(funk.parameter):
            raise ValueError(f"Funktion '{name}' erwartet {len(funk.parameter)} Argumente, erhalten {len(argumente)}")
        
        # Create new environment for function execution
        funk_umgebung = Umgebung(funk.umgebung)
        
        # Bind arguments to parameters
        for param, arg in zip(funk.parameter, argumente):
            wert = self._bewerte_ausdruck(arg, umgebung)
            funk_umgebung.setze(param, wert)
        
        # Execute function body
        try:
            self._ausfuehren_block(funk.koerper, funk_umgebung)
            return None
        except RueckgabeWert as e:
            return e.wert
    
    def _ist_wahr(self, wert: Any) -> bool:
        """Check if a value is truthy"""
        if isinstance(wert, bool):
            return wert
        elif isinstance(wert, (int, float)):
            return wert != 0
        elif isinstance(wert, str):
            return len(wert) > 0
        elif wert is None:
            return False
        else:
            return True
    
    def _zu_zeichenkette(self, wert: Any) -> str:
        """Convert a value to string for printing"""
        if isinstance(wert, bool):
            return 'wahr' if wert else 'falsch'
        elif isinstance(wert, str):
            return wert
        elif wert is None:
            return 'nichts'
        else:
            return str(wert)
