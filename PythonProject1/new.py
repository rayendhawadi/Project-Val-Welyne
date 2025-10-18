import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import math
from matplotlib import cm
import numpy.linalg as la

# Création de la matrice A
def genererA(n):
    A = ((n + 1)**2) * (2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1))
    return A

# Création du vecteur b
def genererb(n):
    return np.ones(n)

# Fonction J_n
def J_n(U, A, b):
    j = (1/2) * np.vdot(np.dot(A, U), U) - np.vdot(U, b)
    return j

# Pour affichage : fonction J2
def J2(x, y):
    U = np.array([x, y])
    return J_n(U, A, b)

# Représentation graphique 3D
x = np.linspace(-10, 10, 100)
y = np.linspace(-10, 10, 100)
X, Y = np.meshgrid(x, y)
A = genererA(2)
b = genererb(2)
J_2 = np.vectorize(J2)

fig, ax = plt.subplots(subplot_kw={"projection": "3d"})
surf = ax.plot_surface(X, Y, J_2(X, Y), cmap=cm.coolwarm, linewidth=0, antialiased=False)
fig.colorbar(surf, shrink=0.5, aspect=5)
plt.title("Surface de J(x, y)")
plt.show()

# Gradient
def Grad_J_n(U, A, b):
    return np.dot(A, U) - b

# Descente de gradient à pas fixe
def grad_pas_fixe(u_0, Tol, rho, Max_iter, A, b):
    u = u_0.copy()
    r0 = Tol + 1  # Pour entrer dans la boucle
    k = 0
    lx = [u[0, 0]]
    ly = [u[1, 0]]

    while r0 >= Tol and k <= Max_iter:
        d = -Grad_J_n(u.flatten(), A, b).reshape(-1, 1)
        u = u + rho * d
        r0 = np.linalg.norm(d)
        k += 1
        lx.append(u[0, 0])
        ly.append(u[1, 0])

    return k, lx, ly

# Gradients partiels pour affichage
def Grad_J_2x(x, y):
    U = np.array([x, y])
    return Grad_J_n(U, A, b)[0]

def Grad_J_2y(x, y):
    U = np.array([x, y])
    return Grad_J_n(U, A, b)[1]

Grad_J2x = np.vectorize(Grad_J_2x)
Grad_J2y = np.vectorize(Grad_J_2y)

# Application descente de gradient
k, lx, ly = grad_pas_fixe(np.array([[-1.0], [2.0]]), 1e-6, 0.01, 2000, A, b)
print(f"Le minimum x est en ({lx[-1]}, {ly[-1]})")
print("J(x) =", J_n(np.array([lx[-1], ly[-1]]), A, b))
print("Le nombre d’itérations est :", k)

# Représentation des lignes de niveau + quiver + chemin
xv = np.linspace(-2, 2, 100)
yv = np.linspace(-2, 2, 100)
Xv, Yv = np.meshgrid(xv, yv)

fig, ax = plt.subplots(figsize=(10, 7))
levels = np.linspace(np.min(J_2(Xv, Yv)), np.max(J_2(Xv, Yv)), 20)
cp = ax.contour(Xv, Yv, J_2(Xv, Yv), levels=levels, cmap='viridis')
q = ax.quiver(Xv, Yv, Grad_J2x(Xv, Yv), Grad_J2y(Xv, Yv), color='red', alpha=0.5)
ax.plot(lx, ly, color='black', marker='o', linestyle='-')
ax.plot(lx[-1], ly[-1], 'ro')
ax.clabel(cp, fontsize=9)
ax.set_title("Descente de gradient")
ax.legend()
plt.grid(True)
plt.show()

x_vals = list(range(0, 101, 10))
iterations = []

# Utiliser la même A et b
A = genererA(2)
b = genererb(2)

# Exécuter l'algo pour différentes valeurs (par ex. différentes tolérances)
for val in x_vals:
    # Juste pour la démonstration, on modifie le pas ici selon val
    rho = 0.001 + val * 0.0005  # variation du pas en fonction de val
    k, _, _ = grad_pas_fixe(np.array([[-1.0], [2.0]]), 1e-6, rho, 2000, A, b)
    iterations.append(k)

# Tracer la courbe
plt.figure(figsize=(10, 6))
sns.lineplot(x=x_vals, y=iterations, marker='o')
plt.title("Nombre d'itérations en fonction d'une variable (pas ici)")
plt.xlabel("Valeur de l'axe x (ex: variation de pas)")
plt.ylabel("Nombre d'itérations")
plt.grid(True)
plt.show()