"""
Ponto de entrada do Sistema de Atendimento.
Execute: python main.py
"""
import os
import sys

# Garante que imports relativos funcionem a partir da raiz
sys.path.insert(0, os.path.dirname(__file__))

from interface.terminal import main

if __name__ == "__main__":
    main()
