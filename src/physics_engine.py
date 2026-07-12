
from src.physics.registry import EQUATIONS

def run_equations(state):
    for name, equation in EQUATIONS.items():
        print(f"Running {name}")
        state = equation(state)

    return state


