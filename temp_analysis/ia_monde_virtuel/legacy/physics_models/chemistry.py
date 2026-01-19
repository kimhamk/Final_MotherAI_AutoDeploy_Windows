
import math

R = 8.314  # universal gas constant J/(mol*K)

def arrhenius_rate(A, Ea, T):
    '''
    A: pre-exponential factor
    Ea: activation energy (J/mol)
    T: temperature in Kelvin
    returns reaction rate k
    '''
    return A * math.exp(-Ea / (R * T))

def equilibrium_constant(deltaG, T):
    '''
    deltaG in Joules per mole, T in Kelvin
    K = exp(-deltaG / (R*T))
    '''
    return math.exp(-deltaG / (R * T))

def gibbs_free_energy(deltaH, deltaS, T):
    '''
    deltaH: enthalpy change (J/mol)
    deltaS: entropy change (J/(mol*K))
    T: temperature (K)
    '''
    return deltaH - T * deltaS
