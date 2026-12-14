"""Parámetros de la hipótesis de albardilla. Solo el sistema de referencia usa x,y absolutos locales."""
import numpy as np
O=np.array([43.626,-35.106])
T=np.array([-.90,-.436]);T/=np.linalg.norm(T)
N=np.r_[-T[1],T[0]]
H=79.08234
D=-.30777
Q=.11171
R=.324
G=-.01766
L=2.65
A=np.array([43.55,-35.08])
# Dos normales exteriores DGC de la esquina de 0747.
n1=np.array([-1.31,.94])
n2=np.array([-1.07,-2.21])
def xy(s,w):return O+s*T+(Q+G*s+w)*N
def h(s):return H+D*s
def en_muro(v):
    return min((A-O-(v+Q)*N)@n/((T+G*N)@n) for n in (n1,n2))
def inicio(v):return en_muro(v)-.018
def quiebro():
    return (A-O)@N-Q-G*((A-O)@T)
def huella():
    return np.array([xy(inicio(v),v)for v in (-R,quiebro(),R)]+[xy(L,v) for v in (R,-R)])
