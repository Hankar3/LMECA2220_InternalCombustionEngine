import numpy as np
import matplotlib.pyplot as plt
from sympy import gamma
import streamlit as st


# ============================================================
# MODELES
# ============================================================

def eta_otto(tau, gamma):
    """Rendement théorique du cycle Otto."""
    return 1.0 - 1.0 / tau**(gamma - 1.0)


# ============================================================
# GRAPHES
# ============================================================

def plot_otto_efficiency_vs_compression():
    st.sidebar.header("Paramètres")

    gamma_min = st.sidebar.slider("γ min", 1.10, 1.50, 1.20, 0.01)
    gamma_max = st.sidebar.slider("γ max", 1.10, 1.60, 1.40, 0.01)
    n_gamma = st.sidebar.slider("Nombre de courbes γ", 1, 6, 3, 1)

    tau_min = st.sidebar.slider("τ min", 1.0, 10.0, 1.0, 0.5)
    tau_max = st.sidebar.slider("τ max", 5.0, 30.0, 20.0, 0.5)

    tau = np.linspace(max(tau_min, 1.01), tau_max, 400)
    gammas = np.linspace(gamma_min, gamma_max, n_gamma)

    fig, ax = plt.subplots(figsize=(7, 5))
    #fig, ax = plt.subplots(figsize=(3, 2))

    for gamma in gammas:
        eta = eta_otto(tau, gamma)
        ax.plot(tau, eta, label=f"γ = {gamma:.2f}")

    ax.set_xlabel("Compression ratio τ")
    ax.set_ylabel("Thermal efficiency η_th")
    ax.set_title("Otto cycle: η_th vs compression ratio")
    ax.grid(True, linestyle=":")
    ax.legend()
    ax.set_ylim(0, 0.8)

    st.pyplot(fig)

    st.markdown(
        r"""
        ### Informations sur le graphe

        Ce graphe montre le rendement théorique du cycle Otto :

        $$
        \eta_{th} = 1 - \frac{1}{\tau^{\gamma - 1}}
        $$

        avec :

        $$
        \tau = \frac{V_1}{V_2}
        $$

        et :

        $$
        \gamma = \frac{c_p}{c_v}
        $$

        Points importants :

        - augmenter $\tau$ augmente le rendement ;
        - augmenter $\gamma$ augmente aussi le rendement ;
        - les rendements réels sont plus faibles.
        """
    )


def otto_cycle_points(tau, gamma, theta):
    """
    Cycle Otto adimensionnel.
    p1 = 1, T1 = 1, V1 = 1
    tau = V1/V2
    theta = T3/T2 : facteur d'apport de chaleur isochore
    """
    V1 = 1.0
    V2 = 1.0 / tau
    V3 = V2
    V4 = V1

    p1 = 1.0
    T1 = 1.0

    T2 = T1 * tau**(gamma - 1.0)
    p2 = p1 * tau**gamma

    T3 = theta * T2
    p3 = theta * p2

    T4 = T3 / tau**(gamma - 1.0)
    p4 = p3 / tau**gamma

    eta = 1.0 - 1.0 / tau**(gamma - 1.0)

    return {
        "V": [V1, V2, V3, V4],
        "p": [p1, p2, p3, p4],
        "T": [T1, T2, T3, T4],
        "eta": eta,
    }


def plot_otto_pv_cycle():
    st.sidebar.header("Paramètres du cycle Otto")

    tau = st.sidebar.slider("Taux de compression τ", 2.0, 20.0, 10.0, 0.1)
    gamma = st.sidebar.slider("γ = cp/cv", 1.10, 1.50, 1.40, 0.01)
    theta = st.sidebar.slider("Apport de chaleur θ = T₃/T₂", 1.1, 8.0, 3.0, 0.1)

    pts = otto_cycle_points(tau, gamma, theta)

    V1, V2, V3, V4 = pts["V"]
    p1, p2, p3, p4 = pts["p"]
    eta = pts["eta"]

    # Courbes isentropiques
    
    #V_comp = np.linspace(V1, V2, 200)
    V_comp = np.linspace(V1, V2, 200)
    p_comp = p1 * (V1 / V_comp)**gamma

    V_exp = np.linspace(V3, V4, 200)
    p_exp = p3 * (V3 / V_exp)**gamma

    fig, ax = plt.subplots(figsize=(6, 4), dpi=120)

    # 1-2 compression
    ax.plot(V_comp, p_comp, label="1-2 compression isentropique")

    # 2-3 apport isochore
    ax.plot([V2, V3], [p2, p3], label="2-3 apport isochore")

    # 3-4 détente
    ax.plot(V_exp, p_exp, label="3-4 détente isentropique")

    # 4-1 rejet isochore
    ax.plot([V4, V1], [p4, p1], label="4-1 rejet isochore")

    # Points
    for i, (V, p) in enumerate(zip([V1, V2, V3, V4], [p1, p2, p3, p4]), start=1):
        ax.plot(V, p, "o")
        ax.text(V, p, f" {i}", fontsize=10)

    ax.set_xlabel(r"$V/V_1$")
    ax.set_ylabel(r"$p/p_1$")
    ax.set_title("Cycle Otto adimensionnel")
    ax.grid(True, linestyle=":")
    ax.legend(fontsize=8)
    fig.tight_layout()

    col_plot, col_eta = st.columns([4, 1])

    with col_plot:
        st.pyplot(fig)

    # Travail adimensionnel : W / (p1 V1)
    W_comp = np.trapezoid(p_comp, V_comp)
    W_exp = np.trapezoid(p_exp, V_exp)

    # Attention : la compression va de V1 vers V2, donc W_comp est négatif
    W_net = W_comp + W_exp

    # Valeur positive du travail moteur
    W_net = abs(W_net)

    with col_eta:
        st.markdown("### Résultats")

        st.metric(
            label=r"$\eta_{th}$",
            value=f"{eta:.3f}",
            delta=f"{eta*100:.1f} %"
        )
        st.progress(float(eta))

        st.metric(
            label=r"$W/(p_1 V_1)$",
            value=f"{W_net:.3f}"
        )

        # Barre normalisée uniquement pour visualiser la variation
        W_ref = 20.0
        st.progress(min(W_net / W_ref, 1.0))

    st.markdown(
        r"""
        ### Informations sur le graphe

        Ce graphe représente le cycle Otto idéal en coordonnées adimensionnelles :

        $$
        \frac{p}{p_1}
        \quad \text{en fonction de} \quad
        \frac{V}{V_1}
        $$

        Les transformations sont :

        $$
        1 \rightarrow 2 : \text{compression isentropique}
        $$

        $$
        2 \rightarrow 3 : \text{apport de chaleur à volume constant}
        $$

        $$
        3 \rightarrow 4 : \text{détente isentropique}
        $$

        $$
        4 \rightarrow 1 : \text{rejet de chaleur à volume constant}
        $$

        Le rendement théorique vaut :

        $$
        \eta_{th} = 1 - \frac{1}{\tau^{\gamma - 1}}
        $$

        Dans ce modèle idéal, le rendement dépend de $\tau$ et de $\gamma$, mais pas de
        $\theta = T_3/T_2$. Le paramètre $\theta$ augmente surtout la pression maximale
        et l'aire du cycle.
        """
    )


def plot_otto_overview():
    st.sidebar.header("Paramètres du cycle Otto")

    tau = st.sidebar.slider("Taux de compression actuel τ", 2.0, 20.0, 10.0, 0.1)
    gamma = st.sidebar.slider("γ = cp/cv", 1.10, 1.50, 1.40, 0.01)
    theta = st.sidebar.slider("Apport de chaleur θ = T₃/T₂", 1.1, 8.0, 3.0, 0.1)

    tau_max = st.sidebar.slider("τ max affiché", 10.0, 30.0, 20.0, 1.0)

    # =========================
    # Efficacité théorique
    # =========================
    tau_vec = np.linspace(1.01, tau_max, 500)
    eta_vec = eta_otto(tau_vec, gamma)
    eta = eta_otto(tau, gamma)

    # =========================
    # Cycle Otto adimensionnel
    # =========================
    pts = otto_cycle_points(tau, gamma, theta)

    V1, V2, V3, V4 = pts["V"]
    p1, p2, p3, p4 = pts["p"]

    V_comp = np.linspace(V1, V2, 300)
    p_comp = p1 * (V1 / V_comp)**gamma

    V_exp = np.linspace(V3, V4, 300)
    p_exp = p3 * (V3 / V_exp)**gamma

    W_comp = np.trapezoid(p_comp, V_comp)
    W_exp = np.trapezoid(p_exp, V_exp)
    W_net = abs(W_comp + W_exp)

    # =========================
    # Layout
    # =========================
    col1, col2 = st.columns([1, 1])

    with col1:
        fig_eta, ax_eta = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        ax_eta.plot(tau_vec, eta_vec, label=fr"$\gamma = {gamma:.2f}$")
        ax_eta.plot(tau, eta, "o")
        ax_eta.axvline(tau, linestyle=":", linewidth=1)

        ax_eta.set_xlabel(r"$\tau = V_1/V_2$")
        ax_eta.set_ylabel(r"$\eta_{th}$")
        ax_eta.set_title("Rendement théorique Otto")
        ax_eta.set_ylim(0, 0.8)
        ax_eta.grid(True, linestyle=":")
        ax_eta.legend()

        fig_eta.tight_layout()
        st.pyplot(fig_eta)

    with col2:
        fig_pv, ax_pv = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        ax_pv.plot(V_comp, p_comp, label="1-2 compression")
        ax_pv.plot([V2, V3], [p2, p3], label="2-3 apport isochore")
        ax_pv.plot(V_exp, p_exp, label="3-4 détente")
        ax_pv.plot([V4, V1], [p4, p1], label="4-1 rejet isochore")

        for i, (V, p) in enumerate(zip([V1, V2, V3, V4], [p1, p2, p3, p4]), start=1):
            ax_pv.plot(V, p, "o")
            ax_pv.text(V, p, f" {i}", fontsize=9)

        ax_pv.set_xlabel(r"$V/V_1$")
        ax_pv.set_ylabel(r"$p/p_1$")
        ax_pv.set_title("Cycle Otto adimensionnel")
        ax_pv.grid(True, linestyle=":")
        ax_pv.legend(fontsize=7)

        fig_pv.tight_layout()
        st.pyplot(fig_pv)

    # =========================
    # Résultats numériques
    # =========================
    col_eta, col_work = st.columns([1, 1])

    with col_eta:
        st.metric(
            label=r"Rendement théorique η_th",
            value=f"{eta:.3f}"
        )
        st.progress(float(eta))

    with col_work:
        st.metric(
            label=r"Travail adimensionnel W/(p₁V₁)",
            value=f"{W_net:.3f}"
        )

        W_ref = 50.0
        st.progress(min(W_net / W_ref, 1.0))

    # =========================
    # Texte explicatif
    # =========================
    st.markdown(
        r"""
        ### Lecture des graphes

        Le graphe de gauche montre le rendement théorique du cycle Otto :

        $$
        \eta_{th} = 1 - \frac{1}{\tau^{\gamma - 1}}
        $$

        Il dépend uniquement de deux paramètres :

        $$
        \tau = \frac{V_1}{V_2}
        \qquad \text{et} \qquad
        \gamma = \frac{c_p}{c_v}
        $$

        Le graphe de droite montre le cycle Otto idéal dans le plan adimensionnel :

        $$
        \frac{p}{p_1}
        \quad \text{en fonction de} \quad
        \frac{V}{V_1}
        $$

        Le paramètre :

        $$
        \theta = \frac{T_3}{T_2}
        $$

        représente l’intensité de l’apport de chaleur à volume constant.

        Points clés :

        - augmenter $\tau$ augmente le rendement et modifie fortement la compression ;
        - augmenter $\gamma$ augmente le rendement ;
        - augmenter $\theta$ augmente la pression maximale et le travail du cycle ;
        - dans ce modèle idéal, $\theta$ ne modifie pas le rendement théorique ;
        - en moteur réel, le rendement est plus faible à cause des pertes thermiques, du pompage, des frottements et de la combustion non instantanée.
        """
    )



def eta_diesel(tau, gamma, alpha):
    """
    Rendement théorique Diesel :
    alpha = V3/V2 = T3/T2
    """
    return 1.0 - (1.0 / tau**(gamma - 1.0)) * (
        (alpha**gamma - 1.0) / (gamma * (alpha - 1.0))
    )


def diesel_cycle_points(tau, gamma, alpha):
    """
    Cycle Diesel adimensionnel.
    p1 = 1, V1 = 1, T1 = 1
    """
    V1 = 1.0
    V2 = 1.0 / tau
    V3 = alpha * V2
    V4 = V1

    p1 = 1.0
    T1 = 1.0

    T2 = T1 * tau**(gamma - 1.0)
    p2 = p1 * tau**gamma

    p3 = p2
    T3 = alpha * T2

    T4 = T3 * (V3 / V4)**(gamma - 1.0)
    p4 = p3 * (V3 / V4)**gamma

    eta = eta_diesel(tau, gamma, alpha)

    return {
        "V": [V1, V2, V3, V4],
        "p": [p1, p2, p3, p4],
        "T": [T1, T2, T3, T4],
        "eta": eta,
    }


def plot_diesel_overview():
    st.sidebar.header("Paramètres du cycle Diesel")

    tau = st.sidebar.slider("Taux de compression τ", 2.0, 30.0, 15.0, 0.1)
    gamma = st.sidebar.slider("γ = cp/cv", 1.10, 1.50, 1.40, 0.01)
    alpha = st.sidebar.slider("Cut-off ratio α = V₃/V₂", 1.01, 6.0, 2.0, 0.01)

    tau_max = st.sidebar.slider("τ max affiché", 10.0, 40.0, 25.0, 1.0)

    # Sécurité physique : V3 ne doit pas dépasser V4
    if alpha >= tau:
        st.warning("Attention : α doit rester inférieur à τ pour que V₃ < V₄.")
        alpha = 0.95 * tau

    # =========================
    # Rendement Diesel
    # =========================
    tau_vec = np.linspace(max(alpha + 0.01, 1.05), tau_max, 500)
    eta_vec = eta_diesel(tau_vec, gamma, alpha)
    eta = eta_diesel(tau, gamma, alpha)

    # =========================
    # Cycle Diesel p-V
    # =========================
    pts = diesel_cycle_points(tau, gamma, alpha)

    V1, V2, V3, V4 = pts["V"]
    p1, p2, p3, p4 = pts["p"]

    V_comp = np.linspace(V1, V2, 300)
    p_comp = p1 * (V1 / V_comp)**gamma

    V_exp = np.linspace(V3, V4, 300)
    p_exp = p3 * (V3 / V_exp)**gamma

    W_comp = np.trapezoid(p_comp, V_comp)
    W_heat = p2 * (V3 - V2)
    W_exp = np.trapezoid(p_exp, V_exp)
    W_net = W_comp + W_heat + W_exp

    # Apport de chaleur adimensionnel
    # Qtilde = QI/(p1 V1) = cp/R * (T3 - T2)/T1
    # cp/R = gamma/(gamma-1)
    Q_tilde = gamma / (gamma - 1.0) * (pts["T"][2] - pts["T"][1])

    # =========================
    # Layout
    # =========================
    col1, col2 = st.columns([1, 1])

    with col1:
        fig_eta, ax_eta = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        # Courbe de rendement pour alpha fixé
        ax_eta.plot(tau_vec, eta_vec, label=fr"$\alpha = {alpha:.2f}$")

        # Point courant
        ax_eta.plot(tau, eta, "o", label="point actuel")
        ax_eta.axvline(tau, linestyle=":", linewidth=1)

        # Limite physique tau = alpha
        ax_eta.axvline(
            alpha,
            linestyle="--",
            linewidth=1.5,
            label=r"limite $\tau = \alpha$"
        )

        # Zone non physique tau <= alpha
        ax_eta.axvspan(
            1.0,
            alpha,
            alpha=0.15,
            label=r"zone non physique"
        )

        ax_eta.text(
            alpha,
            0.04,
            r"$\tau=\alpha$",
            rotation=90,
            va="bottom",
            ha="right"
        )

        ax_eta.set_xlabel(r"$\tau = V_1/V_2$")
        ax_eta.set_ylabel(r"$\eta_{th}$")
        ax_eta.set_title("Rendement théorique Diesel")
        ax_eta.set_xlim(1.0, tau_max)
        ax_eta.set_ylim(0, 0.8)
        ax_eta.grid(True, linestyle=":")
        ax_eta.legend(fontsize=8)

        fig_eta.tight_layout()
        st.pyplot(fig_eta)

    with col2:
        fig_pv, ax_pv = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        ax_pv.plot(V_comp, p_comp, label="1-2 compression")
        ax_pv.plot([V2, V3], [p2, p3], label="2-3 apport isobare")
        ax_pv.plot(V_exp, p_exp, label="3-4 détente")
        ax_pv.plot([V4, V1], [p4, p1], label="4-1 rejet isochore")

        for i, (V, p) in enumerate(zip([V1, V2, V3, V4], [p1, p2, p3, p4]), start=1):
            ax_pv.plot(V, p, "o")
            ax_pv.text(V, p, f" {i}", fontsize=9)

        ax_pv.axvline(V3, linestyle=":", linewidth=1)
        ax_pv.text(V3, 0.05 * max(p_comp.max(), p_exp.max()), r"$\alpha V_2$", ha="center")

        ax_pv.set_xlabel(r"$V/V_1$")
        ax_pv.set_ylabel(r"$p/p_1$")
        ax_pv.set_title("Cycle Diesel adimensionnel")
        ax_pv.grid(True, linestyle=":")
        ax_pv.legend(fontsize=7)

        fig_pv.tight_layout()
        st.pyplot(fig_pv)

    # =========================
    # Résultats numériques
    # =========================
    col_eta, col_work, col_heat = st.columns([1, 1, 1])

    with col_eta:
        st.metric(
            label=r"Rendement η_th",
            value=f"{eta:.3f}",
            #delta=f"{100*eta:.1f} %"
        )
        st.progress(float(max(0.0, min(eta, 1.0))))

    with col_work:
        st.metric(
            label=r"Travail W/(p₁V₁)",
            value=f"{W_net:.3f}"
        )
        st.progress(float(min(W_net / 50.0, 1.0)))

    with col_heat:
        st.metric(
            label=r"Chaleur Q̃ = Qᵢ/(p₁V₁)",
            value=f"{Q_tilde:.3f}"
        )
        st.progress(float(min(Q_tilde / 100.0, 1.0)))

    # =========================
    # Texte explicatif
    # =========================
    st.markdown(
        r"""
        ### Lecture des graphes

        Le cycle Diesel idéal modélise un apport de chaleur à pression constante :

        $$
        1 \rightarrow 2 : \text{compression isentropique}
        $$

        $$
        2 \rightarrow 3 : \text{apport de chaleur isobare}
        $$

        $$
        3 \rightarrow 4 : \text{détente isentropique}
        $$

        $$
        4 \rightarrow 1 : \text{rejet de chaleur isochore}
        $$

        Le paramètre spécifique au cycle Diesel est le **cut-off ratio** :

        $$
        \alpha = \frac{V_3}{V_2} = \frac{T_3}{T_2}
        $$

        Le rendement théorique vaut :

        $$
        \eta_{th}
        =
        1
        -
        \frac{1}{\tau^{\gamma-1}}
        \frac{\alpha^\gamma - 1}{\gamma(\alpha - 1)}
        $$

        L'apport de chaleur adimensionnel vaut :

        $$
        \widetilde{Q}
        =
        \frac{Q_I}{p_1 V_1}
        =
        \frac{c_p}{R}
        \left(
        \alpha \tau^{\gamma-1} - \tau^{\gamma-1}
        \right)
        =
        \frac{\gamma}{\gamma - 1}
        \tau^{\gamma-1}
        (\alpha - 1)
        $$

        Points clés :

        - augmenter $\tau$ augmente généralement le rendement ;
        - augmenter $\gamma$ augmente aussi le rendement ;
        - augmenter $\alpha$ augmente l'apport de chaleur et le travail ;
        - mais augmenter $\alpha$ diminue le rendement à $\tau$ fixé ;
        - c'est pourquoi le cours indique que $\alpha$ seul n'est pas toujours le paramètre le plus parlant : $\widetilde{Q}$ est souvent plus physique. En efet, deux cycles ayant le même $\alpha$ peuvent avoir des apports de chaleur très différents.
        """
    )

def limited_pressure_from_delta_pmax(tau, gamma, Delta, pmax):
    """
    Cycle mixte avec :
    - Delta = QI/(m cv T1)
    - pmax/p1 imposé

    Le code choisit automatiquement beta et chi :
    - si possible : combustion purement isochore
    - sinon : combustion isochore jusqu'à pmax, puis isobare
    """
    A = tau**(gamma - 1.0)
    p2 = tau**gamma

    if p2 >= pmax:
        return None

    # beta demandé si toute la chaleur est ajoutée à volume constant
    beta_otto = 1.0 + Delta / A

    # beta maximal autorisé par pmax
    beta_max = pmax / p2

    if beta_otto <= beta_max:
        # Toute la combustion peut être isochore
        beta = beta_otto
        chi = 1.0
        alpha_p = 0.0
    else:
        # On monte isochore jusqu'à pmax, puis le reste est isobare
        beta = beta_max

        Delta_iso = A * (beta - 1.0)
        Delta_remaining = Delta - Delta_iso

        chi = 1.0 + Delta_remaining / (gamma * beta * A)
        alpha_p = Delta_remaining / Delta

    V1 = 1.0
    V2 = 1.0 / tau
    V3a = V2
    V3b = chi * V3a
    V4 = V1

    if V3b >= V4:
        return None

    p1 = 1.0
    p2 = tau**gamma
    p3a = beta * p2
    p3b = p3a
    p4 = p3b * (V3b / V4)**gamma

    T1 = 1.0
    T2 = A
    T3a = beta * T2
    T3b = chi * T3a
    T4 = T3b * (V3b / V4)**(gamma - 1.0)

    eta = 1.0 - (beta * chi**gamma - 1.0) / (
        tau**(gamma - 1.0) * (beta - 1.0 + gamma * beta * (chi - 1.0))
    )

    return {
        "V": [V1, V2, V3a, V3b, V4],
        "p": [p1, p2, p3a, p3b, p4],
        "T": [T1, T2, T3a, T3b, T4],
        "beta": beta,
        "chi": chi,
        "alpha_p": alpha_p,
        "eta": eta,
    }


def limited_pressure_from_delta_alpha_p(tau, gamma, Delta, alpha_p):
    """
    Cycle mixte défini par :
    Delta = QI/(m cv T1)
    alpha_p = fraction isobare de l'apport de chaleur

    Etats :
    1-2   compression isentropique
    2-3a  apport isochore
    3a-3b apport isobare
    3b-4  détente isentropique
    4-1   rejet isochore
    """
    A = tau**(gamma - 1.0)

    beta = 1.0 + (1.0 - alpha_p) * Delta / A
    chi = 1.0 + alpha_p * Delta / (A * gamma * beta)

    V1 = 1.0
    V2 = 1.0 / tau
    V3a = V2
    V3b = chi * V3a
    V4 = V1

    p1 = 1.0
    T1 = 1.0

    T2 = A
    p2 = tau**gamma

    T3a = beta * T2
    p3a = beta * p2

    T3b = chi * T3a
    p3b = p3a

    T4 = T3b * (V3b / V4)**(gamma - 1.0)
    p4 = p3b * (V3b / V4)**gamma

    eta = 1.0 - (beta * chi**gamma - 1.0) / (
        tau**(gamma - 1.0) * (beta - 1.0 + gamma * beta * (chi - 1.0))
    )

    return {
        "V": [V1, V2, V3a, V3b, V4],
        "p": [p1, p2, p3a, p3b, p4],
        "T": [T1, T2, T3a, T3b, T4],
        "beta": beta,
        "chi": chi,
        "eta": eta,
    }

def plot_limited_pressure_overview():
    st.sidebar.header("Paramètres du cycle mixte")

    tau = st.sidebar.slider("Taux de compression τ", 4.0, 30.0, 14.0, 0.1)
    gamma = st.sidebar.slider("γ = cp/cv", 1.10, 1.50, 1.40, 0.01)

    Delta = st.sidebar.slider(
        "Apport de chaleur Δ = Qᵢ/(m cv T₁)",
        1.0, 20.0, 8.0, 0.1
    )

    alpha_p = st.sidebar.slider(
        "Fraction isobare imposée αₚ",
        0.0, 1.0, 0.40, 0.01
    )

    pmax = st.sidebar.slider(
        "Pression maximale pmax/p₁",
        20.0, 250.0, 100.0, 1.0
    )

    tau_max = st.sidebar.slider("τ max affiché", 10.0, 40.0, 28.0, 1.0)

    # ============================================================
    # 1) CYCLE MIXTE AVEC alpha_p IMPOSE
    # ============================================================

    pts = limited_pressure_from_delta_alpha_p(tau, gamma, Delta, alpha_p)

    V1, V2, V3a, V3b, V4 = pts["V"]
    p1, p2, p3a, p3b, p4 = pts["p"]

    beta = pts["beta"]
    chi = pts["chi"]
    eta = pts["eta"]

    if V3b >= V4:
        st.warning("Cycle non physique : V₃'' ≥ V₄. Réduire Δ ou αₚ, ou augmenter τ.")

    tau_vec = np.linspace(3.0, tau_max, 500)
    valid_tau_fixed = []
    eta_fixed = []

    for tv in tau_vec:
        ptv = limited_pressure_from_delta_alpha_p(tv, gamma, Delta, alpha_p)

        if ptv["V"][3] < ptv["V"][4]:
            valid_tau_fixed.append(tv)
            eta_fixed.append(ptv["eta"])

    valid_tau_fixed = np.array(valid_tau_fixed)
    eta_fixed = np.array(eta_fixed)

    V_comp = np.linspace(V1, V2, 300)
    p_comp = p1 * (V1 / V_comp)**gamma

    V_exp = np.linspace(V3b, V4, 300)
    p_exp = p3b * (V3b / V_exp)**gamma

    W_comp = np.trapezoid(p_comp, V_comp)
    W_iso_p = p3a * (V3b - V3a)
    W_exp = np.trapezoid(p_exp, V_exp)
    W_net = W_comp + W_iso_p + W_exp

    st.subheader("Cycle mixte avec fraction isobare imposée")

    col1, col2 = st.columns([1, 1])

    with col1:
        fig_eta, ax_eta = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        ax_eta.plot(
            valid_tau_fixed,
            eta_fixed,
            label=fr"$\Delta={Delta:.1f},\ \alpha_p={alpha_p:.2f}$"
        )

        ax_eta.plot(tau, eta, "o", label="point actuel")
        ax_eta.axvline(tau, linestyle=":", linewidth=1)

        ax_eta.set_xlabel(r"$\tau = V_1/V_2$")
        ax_eta.set_ylabel(r"$\eta_{th}$")
        ax_eta.set_title("Rendement du cycle mixte")
        ax_eta.set_ylim(0, 0.8)
        ax_eta.grid(True, linestyle=":")
        ax_eta.legend(fontsize=8)

        fig_eta.tight_layout()
        st.pyplot(fig_eta)

    with col2:
        fig_pv, ax_pv = plt.subplots(figsize=(5.2, 3.6), dpi=120)

        ax_pv.plot(V_comp, p_comp, label="1-2 compression")
        ax_pv.plot([V2, V3a], [p2, p3a], label="2-3' isochore")
        ax_pv.plot([V3a, V3b], [p3a, p3b], label="3'-3'' isobare")
        ax_pv.plot(V_exp, p_exp, label="3''-4 détente")
        ax_pv.plot([V4, V1], [p4, p1], label="4-1 rejet isochore")

        labels = ["1", "2", "3'", "3''", "4"]
        for label, V, p in zip(
            labels,
            [V1, V2, V3a, V3b, V4],
            [p1, p2, p3a, p3b, p4]
        ):
            ax_pv.plot(V, p, "o")
            ax_pv.text(V, p, f" {label}", fontsize=9)

        ax_pv.set_xlabel(r"$V/V_1$")
        ax_pv.set_ylabel(r"$p/p_1$")
        ax_pv.set_title("Cycle mixte adimensionnel")
        ax_pv.grid(True, linestyle=":")
        ax_pv.legend(fontsize=7)

        fig_pv.tight_layout()
        st.pyplot(fig_pv)

    col_eta, col_work, col_beta, col_chi = st.columns([1, 1, 1, 1])

    with col_eta:
        st.metric(r"Rendement η_th", f"{eta:.3f}")
        st.progress(float(max(0.0, min(eta, 1.0))))

    with col_work:
        st.metric(r"Travail W/(p₁V₁)", f"{W_net:.3f}")
        st.progress(float(min(max(W_net, 0.0) / 50.0, 1.0)))

    with col_beta:
        st.metric(r"β = T₃'/T₂", f"{beta:.3f}")

    with col_chi:
        st.metric(r"χ = T₃''/T₃'", f"{chi:.3f}")



    
    st.markdown(
        r"""
        ### Lecture du cycle mixte

        Le cycle mixte, ou cycle de Sabathé-Seiliger, combine les deux limites précédentes :

        $$
        2 \rightarrow 3' : \text{apport de chaleur à volume constant}
        $$

        $$
        3' \rightarrow 3'' : \text{apport de chaleur à pression constante}
        $$

        Il est donc intermédiaire entre :

        - le cycle Otto, si $\alpha_p = 0$ ;
        - le cycle Diesel, si l’apport isochore devient négligeable.

        Les deux paramètres internes sont :

        $$
        \beta = \frac{T_{3'}}{T_2} = \frac{p_{3'}}{p_2}
        $$

        $$
        \chi = \frac{T_{3''}}{T_{3'}} = \frac{V_{3''}}{V_{3'}}
        $$

        Le rendement théorique vaut :

        $$
        \eta_{th}
        =
        1
        -
        \frac{1}{\tau^{\gamma-1}}
        \frac{\beta \chi^\gamma - 1}
        {\beta - 1 + \gamma \beta(\chi - 1)}
        $$

        Dans l’interface, on ne règle pas directement $\beta$ et $\chi$.
        On règle plutôt :

        $$
        \Delta = \frac{Q_I}{m c_v T_1}
        $$

        et :

        $$
        \alpha_p
        $$

        qui représente la fraction de l’apport de chaleur réalisée à pression constante.

        Les valeurs de $\beta$ et $\chi$ sont ensuite reconstruites par :

        $$
        \beta
        =
        1
        +
        \frac{(1-\alpha_p)\Delta}{\tau^{\gamma-1}}
        $$

        $$
        \chi
        =
        1
        +
        \frac{\alpha_p \Delta}
        {\gamma \beta \tau^{\gamma-1}}
        $$

        Points clés :

        - augmenter $\tau$ augmente généralement le rendement ;
        - augmenter $\Delta$ augmente le travail, mais peut réduire le rendement selon la répartition de combustion ;
        - augmenter $\alpha_p$ déplace l’apport de chaleur vers une combustion plus isobare ;
        - à $\tau$ fixé, une combustion plus isobare tend à diminuer le rendement ;
        - ce cycle est plus réaliste que les cycles purement Otto ou Diesel, car la combustion réelle n’est ni parfaitement isochore ni parfaitement isobare.
        """
    )


    # ============================================================
    # 2) COMPARAISON A pmax IMPOSE
    # ============================================================

    st.markdown("---")
    st.subheader("Comparaison avec pression maximale imposée")

    valid_tau_pmax = []
    eta_limited = []
    alpha_p_vec = []

    for tv in tau_vec:
        ptv = limited_pressure_from_delta_pmax(tv, gamma, Delta, pmax)

        if ptv is not None:
            valid_tau_pmax.append(tv)
            eta_limited.append(ptv["eta"])
            alpha_p_vec.append(ptv["alpha_p"])

    valid_tau_pmax = np.array(valid_tau_pmax)
    eta_limited = np.array(eta_limited)
    alpha_p_vec = np.array(alpha_p_vec)

    if len(valid_tau_pmax) == 0:
        st.error("Aucun cycle valide avec cette combinaison de Δ et pmax.")
        return

    eta_otto_vec = eta_otto(valid_tau_pmax, gamma)

    eta_diesel_vec = []
    for tv in valid_tau_pmax:
        alpha_d = 1.0 + Delta / (gamma * tv**(gamma - 1.0))

        if alpha_d < tv:
            eta_diesel_vec.append(eta_diesel(tv, gamma, alpha_d))
        else:
            eta_diesel_vec.append(np.nan)

    eta_diesel_vec = np.array(eta_diesel_vec)

    pts_pmax = limited_pressure_from_delta_pmax(tau, gamma, Delta, pmax)

    col_left, col_right = st.columns([1, 1])

    with col_left:
        fig_cmp, ax_cmp = plt.subplots(figsize=(5.5, 3.8), dpi=120)

        ax_cmp.plot(
            valid_tau_pmax,
            eta_otto_vec,
            linestyle="--",
            linewidth=2,
            label="constant volume"
        )

        ax_cmp.plot(
            valid_tau_pmax,
            eta_limited,
            linewidth=2,
            label="limited pressure"
        )

        ax_cmp.plot(
            valid_tau_pmax,
            eta_diesel_vec,
            linestyle=":",
            linewidth=2,
            label="constant pressure"
        )

        if pts_pmax is not None:
            ax_cmp.plot(tau, pts_pmax["eta"], "o", label="point actuel")

        ax_cmp.set_xlabel(r"$\tau = V_1/V_2$")
        ax_cmp.set_ylabel(r"$\eta_{th}$")
        ax_cmp.set_title(r"Rendement à $p_{max}$ imposé")
        ax_cmp.set_ylim(0.0, 0.8)
        ax_cmp.grid(True, linestyle=":")
        ax_cmp.legend(fontsize=8)

        fig_cmp.tight_layout()
        st.pyplot(fig_cmp)

    with col_right:

        fig_alpha_fixed, ax_alpha_fixed = plt.subplots(
            figsize=(5.5, 3.8),
            dpi=120
        )

        # Otto pur
        eta_otto_fixed = eta_otto(valid_tau_fixed, gamma)

        ax_alpha_fixed.plot(
            valid_tau_fixed,
            eta_otto_fixed,
            linestyle="--",
            linewidth=2,
            label="constant volume"
        )

        # Courbe limited pressure avec alpha_p imposé
        ax_alpha_fixed.plot(
            valid_tau_fixed,
            eta_fixed,
            linewidth=2,
            label=fr"limited pressure ($\alpha_p={alpha_p:.2f}$)"
        )

        

        # Diesel pur approximé
        eta_diesel_fixed = []

        for tv in valid_tau_fixed:

            alpha_d = 1.0 + Delta / (gamma * tv**(gamma - 1.0))

            if alpha_d < tv:
                eta_diesel_fixed.append(
                    eta_diesel(tv, gamma, alpha_d)
                )
            else:
                eta_diesel_fixed.append(np.nan)

        eta_diesel_fixed = np.array(eta_diesel_fixed)

        ax_alpha_fixed.plot(
            valid_tau_fixed,
            eta_diesel_fixed,
            linestyle=":",
            linewidth=2,
            label="constant pressure"
        )

        ax_alpha_fixed.plot(
            tau,
            eta,
            "o",
            label="point actuel"
        )

        ax_alpha_fixed.axvline(
            tau,
            linestyle=":",
            linewidth=1
        )

        ax_alpha_fixed.set_xlabel(r"$\tau = V_1/V_2$")
        ax_alpha_fixed.set_ylabel(r"$\eta_{th}$")

        ax_alpha_fixed.set_title(
            r"Rendement avec $\alpha_p$ imposé"
        )

        ax_alpha_fixed.set_ylim(0.0, 0.8)

        ax_alpha_fixed.grid(True, linestyle=":")
        ax_alpha_fixed.legend(fontsize=8)

        fig_alpha_fixed.tight_layout()

        st.pyplot(fig_alpha_fixed)

    # ============================================================
    # TEXTE
    # ============================================================

    st.markdown(
        r"""
        ### Interprétation

        Le premier bloc impose directement la fraction isobare $\alpha_p$.
        Dans ce cas, la forme de combustion reste fixée lorsque $\tau$ varie.

        Le second bloc est différent : on impose une pression maximale admissible :

        $$
        \frac{p_{max}}{p_1}
        $$

        et le code calcule automatiquement la répartition de combustion.

        Si la combustion à volume constant ne dépasse pas $p_{max}$, alors :

        $$
        \alpha_p = 0
        $$

        et le cycle se comporte comme un cycle Otto.

        Si le pic de pression dépasserait $p_{max}$, le cycle devient limité en pression :
        on ajoute d'abord de la chaleur à volume constant jusqu'à $p_{max}$, puis le reste à pression constante.

        Ainsi, $\alpha_p$ devient une conséquence de la contrainte mécanique, et non plus un paramètre imposé.
        C'est pour cela que la courbe limited pressure peut glisser entre les comportements Otto et Diesel.
        """
    )



# ============================================================
# REAL HEAT CAPACITY DATA
# Mean molar Cp from course-style JANAF regression:
# Cp_bar(t) = A + B exp(-C/(t + D))   [kJ/kmol/K]
# t in degC
# ============================================================

RU = 8.314  # kJ/kmol/K

SPECIES = {
    "N2":  {"M": 28.016, "A": 29.13, "B": 9.29,  "C": 1700.0, "D": 170.0},
    "O2":  {"M": 32.000, "A": 29.00, "B": 11.10, "C": 1380.0, "D": 380.0},
    "CO2": {"M": 44.010, "A": 30.64, "B": 33.85, "C": 800.0,  "D": 430.0},
    "H2O": {"M": 18.016, "A": 33.14, "B": 31.44, "C": 2840.0, "D": 600.0},
}

def cp_molar_mean(species, t_c):
    """Mean molar Cp from 0 degC to t_c, kJ/kmol/K."""
    s = SPECIES[species]
    t_eff = max(t_c, 1.0)
    return s["A"] + s["B"] * np.exp(-s["C"] / (t_eff + s["D"]))

def mixture_props(mole_fractions, t_c):
    """
    Returns:
    cv_bar_mass [kJ/kg/K], R_mass [kJ/kg/K], M_mix [kg/kmol]
    """
    M_mix = sum(x * SPECIES[k]["M"] for k, x in mole_fractions.items())
    cp_molar = sum(x * cp_molar_mean(k, t_c) for k, x in mole_fractions.items())

    cv_molar = cp_molar - RU
    cv_mass = cv_molar / M_mix
    R_mass = RU / M_mix

    return cv_mass, R_mass, M_mix

def air_mole_fractions():
    return {"O2": 0.21, "N2": 0.79}

def burned_gas_mole_fractions_CH4(phi):
    """
    Lean or stoichiometric CH4-air combustion.
    phi = equivalence ratio.
    CH4 + 2/phi O2 + 7.52/phi N2
    """
    phi = min(phi, 1.0)  # this simple model handles lean to stoich only

    n_CO2 = 1.0
    n_H2O = 2.0
    n_O2  = max(0.0, 2.0 / phi - 2.0)
    n_N2  = 7.52 / phi

    total = n_CO2 + n_H2O + n_O2 + n_N2

    return {
        "CO2": n_CO2 / total,
        "H2O": n_H2O / total,
        "O2":  n_O2 / total,
        "N2":  n_N2 / total,
    }

def u_sensible(mole_fractions, T):
    """
    Sensible internal energy relative to 0 degC:
    u = cv_bar(0->t) * t
    T in K, u in kJ/kg.
    """
    t_c = T - 273.15
    cv_bar, _, _ = mixture_props(mole_fractions, t_c)
    return cv_bar * t_c

def solve_compression_real(T1, tau, mole_fractions, tol=1e-6, max_iter=100):
    """
    Solves T2/T1 = tau^(gamma_bar - 1)
    with gamma_bar based on mean cv between T1 and T2.
    """
    _, R_mass, _ = mixture_props(mole_fractions, T1 - 273.15)

    gamma_guess = 1.40
    T2 = T1 * tau ** (gamma_guess - 1.0)

    for _ in range(max_iter):
        u1 = u_sensible(mole_fractions, T1)
        u2 = u_sensible(mole_fractions, T2)

        gamma_minus_1 = R_mass * (T2 - T1) / (u2 - u1)
        T2_new = T1 * tau ** gamma_minus_1

        if abs(T2_new - T2) < tol:
            return T2_new, gamma_minus_1 + 1.0

        T2 = T2_new

    return T2, gamma_minus_1 + 1.0

def solve_expansion_real(T3, tau, mole_fractions, tol=1e-6, max_iter=100):
    """
    Solves T4/T3 = 1/tau^(gamma_bar - 1)
    using products heat capacities.
    """
    _, R_mass, _ = mixture_props(mole_fractions, T3 - 273.15)

    gamma_guess = 1.30
    T4 = T3 / tau ** (gamma_guess - 1.0)

    for _ in range(max_iter):
        u3 = u_sensible(mole_fractions, T3)
        u4 = u_sensible(mole_fractions, T4)

        gamma_minus_1 = R_mass * (T3 - T4) / (u3 - u4)
        T4_new = T3 / tau ** gamma_minus_1

        if abs(T4_new - T4) < tol:
            return T4_new, gamma_minus_1 + 1.0

        T4 = T4_new

    return T4, gamma_minus_1 + 1.0

def solve_combustion_constant_volume_real(T2, phi, LHV=50000.0, ma1=17.3):
    """
    Constant-volume combustion energy balance.

    Approximation:
    - CH4-like fuel
    - lean to stoichiometric mixture
    - energy per kg initial mixture: q = LHV / (1 + ma1/phi)
    """
    air = air_mole_fractions()
    burned = burned_gas_mole_fractions_CH4(phi)

    q_mix = LHV / (1.0 + ma1 / phi)  # kJ/kg mixture

    u2 = u_sensible(air, T2)
    target_u3 = u2 + q_mix

    T_low = T2
    T_high = 4500.0

    for _ in range(100):
        T_mid = 0.5 * (T_low + T_high)
        u_mid = u_sensible(burned, T_mid)

        if u_mid < target_u3:
            T_low = T_mid
        else:
            T_high = T_mid

    return 0.5 * (T_low + T_high), q_mix

def otto_real_vs_ideal_points(tau, phi, T1, p1, gamma_ideal, LHV):
    """
    Returns ideal and real Otto/fuel-air cycles.
    p1 in kPa, T in K.
    """
    air = air_mole_fractions()
    burned = burned_gas_mole_fractions_CH4(phi)

    # -------------------------
    # Ideal cycle
    # -------------------------
    R_air = 0.287
    cv_ideal = R_air / (gamma_ideal - 1.0)

    q_mix = LHV / (1.0 + 17.3 / phi)

    V1 = 1.0
    V2 = 1.0 / tau
    V3 = V2
    V4 = V1

    T2_i = T1 * tau ** (gamma_ideal - 1.0)
    p2_i = p1 * tau ** gamma_ideal

    T3_i = T2_i + q_mix / cv_ideal
    p3_i = p2_i * T3_i / T2_i

    T4_i = T3_i / tau ** (gamma_ideal - 1.0)
    p4_i = p3_i / tau ** gamma_ideal

    eta_i = 1.0 - 1.0 / tau ** (gamma_ideal - 1.0)

    # -------------------------
    # Real fuel-air cycle
    # -------------------------
    T2_r, gamma_comp = solve_compression_real(T1, tau, air)
    _, R_air_real, _ = mixture_props(air, T1 - 273.15)

    p2_r = p1 * tau * (T2_r / T1)

    T3_r, q_real = solve_combustion_constant_volume_real(T2_r, phi, LHV=LHV)

    _, R_burned, _ = mixture_props(burned, T3_r - 273.15)

    p3_r = p2_r * (R_burned * T3_r) / (R_air_real * T2_r)

    T4_r, gamma_exp = solve_expansion_real(T3_r, tau, burned)

    p4_r = p3_r * (T4_r / T3_r) / tau

    u1 = u_sensible(air, T1)
    u2 = u_sensible(air, T2_r)
    u3 = u_sensible(burned, T3_r)
    u4 = u_sensible(burned, T4_r)

    eta_r = 1.0 - (u4 - u1) / (u3 - u2)

    return {
        "ideal": {
            "V": [V1, V2, V3, V4],
            "p": [p1, p2_i, p3_i, p4_i],
            "T": [T1, T2_i, T3_i, T4_i],
            "eta": eta_i,
        },
        "real": {
            "V": [V1, V2, V3, V4],
            "p": [p1, p2_r, p3_r, p4_r],
            "T": [T1, T2_r, T3_r, T4_r],
            "eta": eta_r,
            "gamma_comp": gamma_comp,
            "gamma_exp": gamma_exp,
        }
    }


def plot_otto_real_vs_ideal():
    st.sidebar.header("Paramètres fuel-air cycle")

    tau = st.sidebar.slider("Taux de compression τ", 4.0, 20.0, 10.0, 0.1)
    phi = st.sidebar.slider("Richesse / equivalence ratio φ", 0.4, 1.0, 1.0, 0.05)

    T1_c = st.sidebar.slider("Température initiale t₁ [°C]", 0.0, 80.0, 27.0, 1.0)
    p1_bar = st.sidebar.slider("Pression initiale p₁ [bar]", 0.5, 2.0, 1.0, 0.05)

    gamma_ideal = st.sidebar.slider("γ idéal constant", 1.30, 1.45, 1.40, 0.01)
    LHV = st.sidebar.slider("LHV carburant [kJ/kg]", 42000.0, 52000.0, 50000.0, 500.0)

    T1 = T1_c + 273.15
    p1 = p1_bar * 100.0  # kPa

    data = otto_real_vs_ideal_points(tau, phi, T1, p1, gamma_ideal, LHV)

    ideal = data["ideal"]
    real = data["real"]

    # ============================================================
    # Curves
    # ============================================================

    V1, V2, V3, V4 = ideal["V"]

    # Ideal compression and expansion
    V_comp_i = np.linspace(V1, V2, 300)
    p_comp_i = p1 * (V1 / V_comp_i) ** gamma_ideal

    V_exp_i = np.linspace(V3, V4, 300)
    p_exp_i = ideal["p"][2] * (V3 / V_exp_i) ** gamma_ideal

    # Real compression and expansion, fitted polytropic exponent
    p1_r, p2_r, p3_r, p4_r = real["p"]

    n_comp = np.log(p2_r / p1_r) / np.log(V1 / V2)
    n_exp = np.log(p3_r / p4_r) / np.log(V4 / V3)

    V_comp_r = np.linspace(V1, V2, 300)
    p_comp_r = p1_r * (V1 / V_comp_r) ** n_comp

    V_exp_r = np.linspace(V3, V4, 300)
    p_exp_r = p3_r * (V3 / V_exp_r) ** n_exp

    # ============================================================
    # Plot
    # ============================================================

    st.subheader("Constant volume heat addition : ideal vs fuel-air cycle")




    col1, col2, col3 = st.columns([1, 2, 1])

    with  col2:

        fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=120)

        # Ideal
        ax.plot(V_comp_i, p_comp_i / p1, linestyle="--", label="ideal compression")
        ax.plot([V2, V3], [ideal["p"][1] / p1, ideal["p"][2] / p1], linestyle="--")
        ax.plot(V_exp_i, p_exp_i / p1, linestyle="--", label="ideal expansion")
        ax.plot([V4, V1], [ideal["p"][3] / p1, ideal["p"][0] / p1], linestyle="--")

        # Real
        ax.plot(V_comp_r, p_comp_r / p1, label="real compression")
        ax.plot([V2, V3], [real["p"][1] / p1, real["p"][2] / p1], label="real combustion")
        ax.plot(V_exp_r, p_exp_r / p1, label="real expansion")
        ax.plot([V4, V1], [real["p"][3] / p1, real["p"][0] / p1])

        # Points
        for label, V, p in zip(["1", "2", "3", "4"], ideal["V"], ideal["p"]):
            ax.plot(V, p / p1, "o", markersize=4)
            ax.text(V, p / p1, f" {label}i", fontsize=8)

        for label, V, p in zip(["1", "2", "3", "4"], real["V"], real["p"]):
            ax.plot(V, p / p1, "s", markersize=4)
            ax.text(V, p / p1, f" {label}r", fontsize=8)

        ax.set_xlabel(r"$V/V_1$")
        ax.set_ylabel(r"$p/p_1$")
        ax.set_title("Otto ideal vs real fuel-air cycle")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig.tight_layout()
        st.pyplot(fig)

    # ============================================================
    # Metrics
    # ============================================================

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])

    with c1:
        st.metric("η idéal", f"{ideal['eta']:.3f}")

    with c2:
        st.metric("p₃ idéal / p₁", f"{ideal['p'][2] / p1:.1f}")

    with c3:
        st.metric("T3 ideal [°C]", f"{ideal['T'][2] - 273.15:.0f}")

    with c4:
        st.metric("γ comp. moyen", f"{real['gamma_comp']:.3f}")


    c5, c6, c7, c8 = st.columns([1, 1, 1, 1])

    with c5:
        st.metric("η réel", f"{real['eta']:.3f}")

    with c6:
        st.metric("p₃ réel / p₁", f"{real['p'][2] / p1:.1f}")

    with c7:
        st.metric("T₃ réel [°C]", f"{real['T'][2] - 273.15:.0f}")

    with c8:
        st.metric("γ détente moyen", f"{real['gamma_exp']:.3f}")

    ##########


    # ============================================================
    # Text
    # ============================================================

    st.markdown(
        r"""
        ### Lecture du graphe

        Le cycle idéal suppose :

        $$
        c_v = \text{constant}
        \qquad
        \gamma = \frac{c_p}{c_v} = \text{constant}
        $$

        Le cycle réel utilise des capacités thermiques variables :

        $$
        c_v = c_v(T)
        $$

        La compression est résolue par itération avec :

        $$
        \frac{T_2}{T_1}
        =
        \tau^{\overline{\gamma}-1}
        $$

        où $\overline{\gamma}$ est reconstruit à partir de l'énergie interne réelle.

        La combustion à volume constant est obtenue par bilan d'énergie :

        $$
        U_3 = U_2 + Q_I
        $$

        avec :

        $$
        Q_I = \frac{LHV}{1+m_{a1}/\phi}
        $$

        Conséquence physique :

        - les capacités thermiques augmentent avec la température ;
        - donc une même énergie chimique produit une température plus faible ;
        - le pic de pression réel est beaucoup plus bas que le pic idéal ;
        - le rendement réel du fuel-air cycle est plus bas que le rendement Otto idéal.

        Cette section ne modélise pas encore les pertes thermiques aux parois, la combustion finie,
        le pompage ou les frottements. Elle isole seulement l'effet des propriétés thermodynamiques réelles du gaz.
        """
    )




def cylinder_volume(theta, rc, rod_ratio=3.5):
    """
    Volume adimensionnel V/Vc en fonction de l'angle vilebrequin.
    theta en rad.
    theta = 0 au PMH combustion.
    rc = Vmax/Vmin.
    rod_ratio = l/a, longueur bielle / rayon manivelle.
    """
    a = 1.0
    l = rod_ratio * a

    x = a * (1.0 - np.cos(theta)) + l - np.sqrt(l**2 - (a * np.sin(theta))**2)

    x_bdc = 2.0 * a
    Vc = 1.0
    Vd = rc - 1.0

    return Vc + Vd * x / x_bdc


def dV_dtheta_numeric(theta, V):
    return np.gradient(V, theta)


def wiebe_burn_fraction(theta, theta_start, duration, a=6.9, m=2.0):
    """
    Fraction brûlée xb(theta).
    theta, theta_start, duration en rad.
    """
    x = (theta - theta_start) / duration
    xb = np.zeros_like(theta)

    mask = x > 0.0
    xb[mask] = 1.0 - np.exp(-a * x[mask] ** (m + 1.0))

    xb[x >= 1.0] = 1.0
    return xb


def heat_release_rate_wiebe(theta, Q_total, theta_start, duration, a=6.9, m=2.0):
    xb = wiebe_burn_fraction(theta, theta_start, duration, a, m)
    dxb = np.gradient(xb, theta)
    return Q_total * dxb, xb


def solve_pressure_ode(theta, V, dVdtheta, gamma, Qdot, p0):
    """
    Résout :
    dp/dtheta = -gamma p/V dV/dtheta + (gamma-1)/V dQ/dtheta
    Intégration Euler explicite suffisante pour visualisation pédagogique.
    """
    p = np.zeros_like(theta)
    p[0] = p0

    for i in range(len(theta) - 1):
        dtheta = theta[i + 1] - theta[i]

        dp = (
            -gamma * p[i] / V[i] * dVdtheta[i]
            + (gamma - 1.0) / V[i] * Qdot[i]
        )

        p[i + 1] = max(p[i] + dp * dtheta, 1e-6)

    return p


def heat_release_from_pressure(theta, p, V, gamma):
    """
    Inversion de l'équation du cours :
    dQ/dtheta = gamma/(gamma-1) p dV/dtheta
              + 1/(gamma-1) V dp/dtheta
    """
    dV = np.gradient(V, theta)
    dp = np.gradient(p, theta)

    Qdot = gamma / (gamma - 1.0) * p * dV \
         + 1.0 / (gamma - 1.0) * V * dp

    Qcum = np.cumsum(Qdot * np.gradient(theta))
    Qcum -= Qcum.min()

    return Qdot, Qcum


def entropy_evolution(theta, p, V, gamma):
    """
    Forme idéale :
    ds/cv = gamma ln(V/V0) + ln(p/p0)
    équivalent différentiel :
    ds = cv dln(p V^gamma)
    Ici adimensionnel, on affiche s-s0 en unités cv.
    """
    return np.log(p / p[0]) + gamma * np.log(V / V[0])



def plot_real_cycle_ode_p_q_s():
    st.sidebar.header("Paramètres ODE cycle réel")

    rc = st.sidebar.slider("Taux de compression rc", 6.0, 18.0, 10.0, 0.1)
    gamma = st.sidebar.slider("γ moyen", 1.20, 1.40, 1.32, 0.01)

    spark_deg = st.sidebar.slider(
        "Début combustion θ₀ [deg CA, 0 = PMH]",
        -40.0, 20.0, -15.0, 1.0
    )

    burn_duration_deg = st.sidebar.slider(
        "Durée combustion Δθ [deg CA]",
        10.0, 90.0, 40.0, 1.0
    )

    Q_total = st.sidebar.slider(
        "Chaleur totale Qtot / (p₀Vc)",
        5.0, 80.0, 30.0, 1.0
    )

    wiebe_m = st.sidebar.slider("Paramètre de forme Wiebe m", 0.5, 5.0, 2.0, 0.1)

    p0 = 1.0

    theta_deg = np.linspace(-180.0, 180.0, 1200)
    theta = np.deg2rad(theta_deg)

    V = cylinder_volume(theta, rc)
    dV = dV_dtheta_numeric(theta, V)

    theta_start = np.deg2rad(spark_deg)
    duration = np.deg2rad(burn_duration_deg)

    Qdot, xb = heat_release_rate_wiebe(
        theta,
        Q_total,
        theta_start,
        duration,
        a=6.9,
        m=wiebe_m
    )

    p = solve_pressure_ode(theta, V, dV, gamma, Qdot, p0)

    Qdot_rec, Qcum_rec = heat_release_from_pressure(theta, p, V, gamma)
    s = entropy_evolution(theta, p, V, gamma)

    W_ind = np.trapezoid(p, V)
    pme_ind = W_ind / (V.max() - V.min())

    st.subheader("Cycle réel simplifié : résolution de l’ODE en pression")

    col1, col2 = st.columns([1, 1])

    with col1:
        fig_pv, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)
        ax.plot(V, p)
        ax.set_xlabel(r"$V/V_c$")
        ax.set_ylabel(r"$p/p_0$")
        ax.set_title("Diagramme p-V")
        ax.grid(True, linestyle=":")
        fig_pv.tight_layout()
        st.pyplot(fig_pv)

    with col2:
        fig_p, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)
        ax.plot(theta_deg, p, label=r"$p(\theta)$")
        ax.axvline(0, linestyle=":", label="PMH")
        ax.axvline(spark_deg, linestyle="--", label="début combustion")
        ax.set_xlabel(r"$\theta$ [deg CA]")
        ax.set_ylabel(r"$p/p_0$")
        ax.set_title("Pression cylindre")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig_p.tight_layout()
        st.pyplot(fig_p)

    col3, col4 = st.columns([1, 1])

    with col3:
        fig_q, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)
        ax.plot(theta_deg, Qdot, label=r"$dQ/d\theta$ imposé")
        ax.plot(theta_deg, xb * Q_total, label=r"$Q(\theta)$ cumulé")
        ax.set_xlabel(r"$\theta$ [deg CA]")
        ax.set_ylabel(r"$Q/(p_0V_c)$")
        ax.set_title("Dégagement de chaleur")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig_q.tight_layout()
        st.pyplot(fig_q)

    with col4:
        fig_s, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)
        ax.plot(theta_deg, s)
        ax.set_xlabel(r"$\theta$ [deg CA]")
        ax.set_ylabel(r"$(s-s_0)/c_v$")
        ax.set_title("Entropie adimensionnelle")
        ax.grid(True, linestyle=":")
        fig_s.tight_layout()
        st.pyplot(fig_s)

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])

    with c1:
        st.metric("pmax / p0", f"{p.max():.1f}")

    with c2:
        st.metric("Angle pmax [deg]", f"{theta_deg[np.argmax(p)]:.1f}")

    with c3:
        st.metric("Travail indiqué", f"{W_ind:.2f}")

    with c4:
        st.metric("IMEP adim.", f"{pme_ind:.2f}")

    st.markdown(
        r"""
        ### Interprétation

        Cette section résout directement l’équation différentielle :

        $$
        \frac{dp}{d\theta}
        =
        -\gamma \frac{p}{V}\frac{dV}{d\theta}
        +
        \frac{\gamma-1}{V}\frac{dQ}{d\theta}
        $$

        Ici, $\theta$ est l’angle vilebrequin, avec :

        $$
        \theta = 0
        $$

        au PMH combustion.

        Le volume $V(\theta)$ vient de la cinématique bielle-manivelle.  
        Le terme $dQ/d\theta$ est imposé par une loi de Wiebe, qui représente une combustion finie.

        Points importants :

        - avancer la combustion déplace le pic de pression vers le PMH ;
        - une combustion trop tardive donne moins de travail ;
        - une combustion trop avancée augmente le travail négatif avant PMH ;
        - l’aire du diagramme $p-V$ donne le travail indiqué ;
        - la variation d’entropie visualise l’irréversibilité associée au dégagement de chaleur.
        """
    )



def plot_cycle_inefficiencies():
    st.sidebar.header("Paramètres des imperfections")

    rc = st.sidebar.slider("Taux de compression rc", 6.0, 18.0, 10.0, 0.1)
    gamma = st.sidebar.slider("γ moyen", 1.20, 1.40, 1.32, 0.01)

    spark_deg = st.sidebar.slider(
        "Avance allumage [deg avant PMH]",
        0.0, 45.0, 15.0, 1.0
    )

    burn_duration_deg = st.sidebar.slider(
        "Durée combustion [deg CA]",
        10.0, 90.0, 40.0, 1.0
    )

    Q_total = st.sidebar.slider("Qtot / (p₀Vc)", 5.0, 80.0, 30.0, 1.0)

    evo_deg = st.sidebar.slider(
        "Ouverture échappement avant PMB [deg]",
        0.0, 80.0, 35.0, 1.0
    )

    blowdown_strength = st.sidebar.slider(
        "Intensité chute pression échappement",
        0.0, 1.0, 0.70, 0.05
    )

    intake_pressure = st.sidebar.slider(
        "Pression admission / p0",
        0.40, 1.05, 0.75, 0.01
    )

    exhaust_pressure = st.sidebar.slider(
        "Pression échappement / p0",
        1.00, 1.50, 1.10, 0.01
    )

    # ============================================================
    # Cycle moteur seulement : compression + combustion + détente
    # -180 deg -> +180 deg
    # ============================================================

    theta_deg = np.linspace(-180.0, 180.0, 1400)
    theta = np.deg2rad(theta_deg)

    V = cylinder_volume(theta, rc)
    dV = dV_dtheta_numeric(theta, V)

    theta_start = np.deg2rad(-spark_deg)
    duration = np.deg2rad(burn_duration_deg)

    Qdot, xb = heat_release_rate_wiebe(
        theta,
        Q_total,
        theta_start,
        duration,
        a=6.9,
        m=2.0
    )

    p_base = solve_pressure_ode(theta, V, dV, gamma, Qdot, p0=1.0)

    # ============================================================
    # Exhaust valve opening
    # EVO avant PMB expansion : PMB = +180 deg
    # ============================================================

    evo_angle = 180.0 - evo_deg
    p_evo = p_base.copy()

    mask_evo = theta_deg > evo_angle

    if np.any(mask_evo):
        decay = np.exp(-(theta_deg[mask_evo] - evo_angle) / 20.0)

        p_evo[mask_evo] = (
            exhaust_pressure
            + (p_base[mask_evo] - exhaust_pressure)
            * ((1.0 - blowdown_strength) + blowdown_strength * decay)
        )

    # ============================================================
    # Pumping loop séparée : 180 -> 540 deg
    # ============================================================

    theta_pump_deg = np.linspace(180.0, 540.0, 800)
    theta_pump = np.deg2rad(theta_pump_deg)
    V_pump = cylinder_volume(theta_pump, rc)

    p_pump = np.zeros_like(theta_pump_deg)

    # 180 -> 360 : échappement, le piston remonte, pression > atmosphère
    mask_exh = theta_pump_deg <= 360.0
    p_pump[mask_exh] = exhaust_pressure

    # 360 -> 540 : admission, le piston redescend, pression < atmosphère
    mask_int = theta_pump_deg > 360.0
    p_pump[mask_int] = intake_pressure


    

    # ============================================================
    # Travail
    # ============================================================

    W_base = np.trapezoid(p_base, V)
    W_evo = np.trapezoid(p_evo, V)
    W_pump = np.trapezoid(p_pump, V_pump)
    W_net = W_evo + W_pump

    # ============================================================
    # Graphes
    # ============================================================

    st.subheader("Inefficacités d’un cycle réel")

    col1, col2 = st.columns([1, 1])

    # ------------------------------------------------------------
    # Pression autour combustion
    # ------------------------------------------------------------
    with col1:
        fig_p, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

        ax.plot(theta_deg, p_base, label="sans ouverture échappement")
        ax.plot(theta_deg, p_evo, label="avec ouverture échappement")
        ax.axvline(0, linestyle=":", label="PMH")
        ax.axvline(-spark_deg, linestyle="--", label="spark")
        ax.axvline(evo_angle, linestyle="-.", label="EVO")

        ax.set_xlim(-80, 220)
        ax.set_xlabel(r"$\theta$ [deg CA]")
        ax.set_ylabel(r"$p/p_0$")
        ax.set_title("Pression autour de la combustion")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig_p.tight_layout()
        st.pyplot(fig_p)

    # ------------------------------------------------------------
    # Bilan travail
    # ------------------------------------------------------------
    with col2:
        fig_w, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

        labels = ["cycle moteur", "avec EVO", "pompage", "net"]
        values = [W_base, W_evo, W_pump, W_net]

        ax.bar(labels, values)
        ax.axhline(0, linewidth=1)
        ax.set_ylabel(r"$W/(p_0V_c)$")
        ax.set_title("Bilan de travail")
        ax.grid(True, axis="y", linestyle=":")

        fig_w.tight_layout()
        st.pyplot(fig_w)

    col3, col4 = st.columns([1, 1])

    # ------------------------------------------------------------
    # p-V moteur propre
    # ------------------------------------------------------------
    # ------------------------------------------------------------
    # Cycle complet : moteur + pompage
    # ------------------------------------------------------------
    with col3:
        fig_full, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

        # Cycle moteur avec ouverture échappement
        ax.plot(V, p_evo, label="cycle moteur + EVO")

        # Boucle pompage
        ax.plot(V_pump, p_pump, label="boucle de pompage")

        # Fermeture visuelle entre fin détente et début échappement
        ax.plot(
            [V[-1], V_pump[0]],
            [p_evo[-1], p_pump[0]],
            linestyle=":"
        )

        ax.set_xlabel(r"$V/V_c$")
        ax.set_ylabel(r"$p/p_0$")
        ax.set_title("Cycle complet avec imperfections")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig_full.tight_layout()
        st.pyplot(fig_full)

    # ------------------------------------------------------------
    # Pumping loop séparée
    # ------------------------------------------------------------
    with col4:
        fig_pump, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

        ax.plot(V_pump, p_pump, label="boucle de pompage")
        ax.axhline(1.0, linestyle=":", label="p atmosphérique")

        ax.set_xlabel(r"$V/V_c$")
        ax.set_ylabel(r"$p/p_0$")
        ax.set_title("Pumping losses")
        ax.set_ylim(0.4, 1.6)
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig_pump.tight_layout()
        st.pyplot(fig_pump)

    # ============================================================
    # Métriques
    # ============================================================

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])

    with c1:
        st.metric("pmax / p0", f"{p_base.max():.1f}")

    with c2:
        st.metric("Angle pmax [deg]", f"{theta_deg[np.argmax(p_base)]:.1f}")

    with c3:
        st.metric("Perte EVO", f"{W_evo - W_base:.2f}")

    with c4:
        st.metric("Perte pompage", f"{W_pump:.2f}")

    # ============================================================
    # Texte
    # ============================================================

    st.markdown(
        r"""
        ### Lecture correcte des quatre graphes

        Le graphe $p-V$ du cycle moteur ne doit utiliser que la partie :

        $$
        -180^\circ \rightarrow +180^\circ
        $$

        c’est-à-dire compression, combustion et détente.

        Si on trace directement $p(V)$ sur tout le cycle $-360^\circ \rightarrow 360^\circ$,
        le volume prend plusieurs fois les mêmes valeurs. Le tracé mélange alors admission,
        compression, détente et échappement, ce qui donne une figure confuse.

        **Spark advance** : avancer l’allumage déplace le dégagement de chaleur avant le PMH.
        L’objectif est d’obtenir le pic de pression juste après le PMH.

        **Exhaust valve opening** : ouvrir l’échappement avant le PMB provoque une chute de pression.
        On perd une partie du travail de détente, mais on réduit la pression résiduelle et le travail
        nécessaire pour expulser les gaz.

        **Pumping losses** : pendant l’admission,

        $$
        p_{adm} < p_{atm}
        $$

        et pendant l’échappement,

        $$
        p_{ech} > p_{atm}
        $$

        La boucle basse pression a donc une aire négative : elle consomme du travail.
        """
    )
    st.subheader("Effet des imperfections sur le diagramme p-V")

    # ============================================================
    # 1) Spark advance : plusieurs avances
    # ============================================================

    spark_cases = [0.0, spark_deg, min(spark_deg + 15.0, 45.0)]
    spark_labels = ["allumage tardif", "allumage courant", "allumage avancé"]

    fig_spark, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

    for spk, lab in zip(spark_cases, spark_labels):
        theta_start_case = np.deg2rad(-spk)

        Qdot_case, _ = heat_release_rate_wiebe(
            theta,
            Q_total,
            theta_start_case,
            duration,
            a=6.9,
            m=2.0
        )

        p_case = solve_pressure_ode(theta, V, dV, gamma, Qdot_case, p0=1.0)

        ax.plot(V, p_case, label=lab)

    ax.set_xlabel(r"$V/V_c$")
    ax.set_ylabel(r"$p/p_0$")
    ax.set_title("Spark advance")
    ax.set_xlim(1.0, 4.5)
    ax.set_ylim(0.0, None)
    ax.grid(True, linestyle=":")
    ax.legend(fontsize=8)

    fig_spark.tight_layout()


    # ============================================================
    # 2) Exhaust valve opening : plusieurs timings
    # ============================================================

    evo_cases = [
        max(evo_deg - 20.0, 0.0),
        evo_deg,
        min(evo_deg + 20.0, 80.0)
    ]

    evo_labels = [
        "ouverture tardive",
        "ouverture courante",
        "ouverture avancée"
    ]

    fig_evo, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

    for evo_case, lab in zip(evo_cases, evo_labels):
        evo_angle_case = 180.0 - evo_case
        p_case = p_base.copy()

        mask = theta_deg > evo_angle_case

        if np.any(mask):
            decay = np.exp(-(theta_deg[mask] - evo_angle_case) / 20.0)

            p_case[mask] = (
                exhaust_pressure
                + (p_base[mask] - exhaust_pressure)
                * ((1.0 - blowdown_strength) + blowdown_strength * decay)
            )

        ax.plot(V, p_case, label=lab)

    ax.set_xlabel(r"$V/V_c$")
    ax.set_ylabel(r"$p/p_0$")
    ax.set_title("Exhaust valve opening")
    ax.set_xlim(0.75 * rc, 1.05 * rc)
    ax.set_ylim(0.5, 5.0)
    ax.grid(True, linestyle=":")
    ax.legend(fontsize=8)

    fig_evo.tight_layout()


    # ============================================================
    # 3) Pumping losses : boucle basse pression
    # ============================================================

    fig_pump2, ax = plt.subplots(figsize=(5.5, 3.8), dpi=120)

    ax.plot(V_pump, p_pump, label="boucle réelle")
    ax.axhline(1.0, linestyle=":", label=r"$p_{atm}$")

    ax.fill_between(
        V_pump,
        p_pump,
        1.0,
        alpha=0.2
    )

    ax.set_xlabel(r"$V/V_c$")
    ax.set_ylabel(r"$p/p_0$")
    ax.set_title("Pumping losses")
    ax.set_xlim(1.0, rc)
    ax.set_ylim(0.5, 1.5)
    ax.grid(True, linestyle=":")
    ax.legend(fontsize=8)

    fig_pump2.tight_layout()


    # ============================================================
    # Affichage en trois blocs
    # ============================================================

    col_a, col_b, col_c = st.columns([1, 1, 1])

    with col_a:
        st.pyplot(fig_spark)

    with col_b:
        st.pyplot(fig_evo)

    with col_c:
        st.pyplot(fig_pump2)



# ============================================================
# IMPERFECTIONS DU CYCLE
# ============================================================

def imperfect_cycle_points(
    tau,
    gamma,
    theta,
    spark_advance_deg,
    burn_duration_deg,
    evo_deg,
    heat_loss
):
    """
    Modèle pédagogique simple :
    - combustion étalée
    - pertes thermiques pendant détente
    - ouverture échappement anticipée
    """

    V1 = 1.0
    V2 = 1.0 / tau

    # Compression
    V_comp = np.linspace(V1, V2, 250)
    p_comp = (V1 / V_comp)**gamma

    # =========================
    # COMBUSTION ETALEE
    # =========================

    n_burn = 120

    frac_start = spark_advance_deg / 180.0
    frac_burn = burn_duration_deg / 180.0

    V_burn = np.linspace(
        V2 * (1.0 + 0.02 * frac_start),
        V2 * (1.0 + 0.30 * frac_burn),
        n_burn
    )

    xb = np.linspace(0, 1, n_burn)

    # loi de Wiebe simplifiée
    burn_profile = 1.0 - np.exp(-5.0 * xb**2)

    p2 = p_comp[-1]

    p_burn = (
        p2
        * (1.0 + (theta - 1.0) * burn_profile)
        * (V2 / V_burn)**0.15
    )

    # =========================
    # DETENTE AVEC PERTES
    # =========================

    V_evo = V1 * (1.0 - evo_deg / 180.0 * 0.45)

    V_exp = np.linspace(V_burn[-1], V_evo, 300)

    p_exp_ideal = p_burn[-1] * (V_burn[-1] / V_exp)**gamma

    cooling = 1.0 - heat_loss * (
        (V_exp - V_exp[0]) / (V_exp[-1] - V_exp[0])
    )

    p_exp = p_exp_ideal * cooling

    # =========================
    # OUVERTURE ECHAPPEMENT
    # =========================

    p_exhaust = np.linspace(p_exp[-1], 1.05, 80)
    V_exhaust = np.full_like(p_exhaust, V_evo)

    # =========================
    # BOUCLE POMPAGE
    # =========================

    V_pump_out = np.linspace(V1, V2, 120)
    p_pump_out = np.full_like(V_pump_out, 1.08)

    V_pump_in = np.linspace(V2, V1, 120)
    p_pump_in = np.full_like(V_pump_in, 0.92)

    return {
        "V_comp": V_comp,
        "p_comp": p_comp,

        "V_burn": V_burn,
        "p_burn": p_burn,

        "V_exp": V_exp,
        "p_exp": p_exp,

        "V_exhaust": V_exhaust,
        "p_exhaust": p_exhaust,

        "V_pump_out": V_pump_out,
        "p_pump_out": p_pump_out,

        "V_pump_in": V_pump_in,
        "p_pump_in": p_pump_in,
    }


def plot_cycle_inefficiencies():

    st.sidebar.header("Imperfections du cycle")

    tau = st.sidebar.slider(
        "Taux de compression τ",
        6.0, 20.0, 10.0, 0.1
    )

    gamma = st.sidebar.slider(
        "γ",
        1.20, 1.40, 1.32, 0.01
    )

    theta = st.sidebar.slider(
        "Apport chaleur θ",
        1.5, 6.0, 3.0, 0.1
    )

    spark_deg = st.sidebar.slider(
        "Avance allumage [deg]",
        0.0, 45.0, 15.0, 1.0
    )

    burn_duration_deg = st.sidebar.slider(
        "Durée combustion [deg]",
        10.0, 90.0, 40.0, 1.0
    )

    evo_deg = st.sidebar.slider(
        "Ouverture échappement avant PMB [deg]",
        0.0, 80.0, 35.0, 1.0
    )

    heat_loss = st.sidebar.slider(
        "Pertes thermiques",
        0.0, 0.35, 0.15, 0.01
    )

    pts = imperfect_cycle_points(
        tau,
        gamma,
        theta,
        spark_deg,
        burn_duration_deg,
        evo_deg,
        heat_loss
    )

    fig, ax = plt.subplots(figsize=(7, 5), dpi=120)

    ax.plot(
        pts["V_comp"],
        pts["p_comp"],
        label="Compression"
    )

    ax.plot(
        pts["V_burn"],
        pts["p_burn"],
        label="Combustion étalée"
    )

    ax.plot(
        pts["V_exp"],
        pts["p_exp"],
        label="Détente avec pertes"
    )

    ax.plot(
        pts["V_exhaust"],
        pts["p_exhaust"],
        label="Ouverture échappement"
    )

    ax.plot(
        pts["V_pump_out"],
        pts["p_pump_out"],
        "--",
        label="Échappement"
    )

    ax.plot(
        pts["V_pump_in"],
        pts["p_pump_in"],
        "--",
        label="Admission"
    )

    ax.set_xlabel(r"$V/V_1$")
    ax.set_ylabel(r"$p/p_1$")
    ax.set_title("Cycle réel simplifié")
    ax.grid(True, linestyle=":")
    ax.legend(fontsize=8)

    st.pyplot(fig)

    st.markdown(r"""
    ### Effets visibles

    - combustion étalée :
      cycle moins carré → moins bon rendement ;

    - pertes thermiques :
      pression chute pendant la détente ;

    - ouverture échappement anticipée :
      détente tronquée ;

    - boucle admission/échappement :
      travail de pompage négatif.
    """)


# ============================================================
# BLOWDOWN / EXHAUST HEAT LOSSES
# ============================================================

def bezier_curve(P0, P1, P2, P3, n=200):
    t = np.linspace(0.0, 1.0, n)
    B = (
        (1 - t)[:, None]**3 * np.array(P0)
        + 3 * (1 - t)[:, None]**2 * t[:, None] * np.array(P1)
        + 3 * (1 - t)[:, None] * t[:, None]**2 * np.array(P2)
        + t[:, None]**3 * np.array(P3)
    )
    return B[:, 0], B[:, 1]

def blowdown_states(T1, T4, gamma, irreversibility, eps_LE, Tc):
    cv = 1.0
    cp = gamma * cv

    # Etat 5* imposé par le bilan :
    # cp(T5* - T1) = cv(T4 - T1)
    T5star = T1 + (T4 - T1) / gamma

    # 5s : détente idéale plus froide, uniquement pour visualisation
    T5s = T1 + 0.55 * (T5star - T1)

    # Pertes thermiques échappement : 5* -> 5
    T5 = (1.0 - eps_LE) * T5star + eps_LE * Tc

    U4_minus_U1 = cv * (T4 - T1)
    H5star_minus_H1 = cp * (T5star - T1)
    H5_minus_H1 = cp * (T5 - T1)

    return {
        "T1": T1,
        "T4": T4,
        "T5s": T5s,
        "T5star": T5star,
        "T5": T5,
        "Tc": Tc,
        "U4_minus_U1": U4_minus_U1,
        "H5star_minus_H1": H5star_minus_H1,
        "H5_minus_H1": H5_minus_H1,
    }


def S_on_curve_for_T(S_grid, T_curve, T_target):
    return np.interp(T_target, T_curve, S_grid)

def curve_through_two_points(S_grid, S_a, T_a, S_b, T_b, exponent):
        x = (S_grid - S_a) / (S_b - S_a)
        x = np.clip(x, 0.0, None)
        return T_a + (T_b - T_a) * x**exponent
def plot_ts_blowdown_cycle():
    st.sidebar.header("Cycle thermique avec blowdown")

    T1 = st.sidebar.slider("T₁ admission [K]", 280.0, 450.0, 300.0, 5.0, key="bd_T1")
    T4 = st.sidebar.slider("T₄ fin détente [K]", 700.0, 1800.0, 1050.0, 10.0, key="bd_T4")
    gamma = st.sidebar.slider("γ", 1.20, 1.40, 1.32, 0.01, key="bd_gamma")

    eps_LE = st.sidebar.slider("Pertes échappement ε_LE", 0.0, 0.6, 0.20, 0.01, key="bd_epsLE")
    Tc = st.sidebar.slider("Température paroi T_C [K]", 300.0, 900.0, 600.0, 10.0, key="bd_Tc")

    S4 = st.sidebar.slider("Position ligne b = S₄", 0.25, 0.55, 0.36, 0.01, key="bd_S4")
    S5star = st.sidebar.slider("Position ligne c = S₅*", 0.42, 0.75, 0.56, 0.01, key="bd_S5star")

    states = blowdown_states(T1, T4, gamma, 0.0, eps_LE, Tc)

    S1 = 0.10
    S2 = S1
    S3 = S4 + 0.06

    T2 = 0.62 * T4
    T3 = 1.55 * T4

    T5star = states["T5star"]
    T5 = states["T5"]

    # 5 est entre 1 et 5*, sur l'isobare p1
    S5 = S1 + (S5star - S1) * ((T5 - T1) / (T5star - T1))**(1 / 1.25)

    S_grid = np.linspace(0.08, 0.85, 400)

    T_V1 = curve_through_two_points(
        S_grid, S1, T1, S4, T4, exponent=1.45
    )

    T_p1 = curve_through_two_points(
        S_grid, S1, T1, S5star, T5star, exponent=1.25
    )

    # Cycle 1-2-3-4
    S_12 = np.array([S1, S2])
    T_12 = np.array([T1, T2])

    t = np.linspace(0.0, 1.0, 200)
    S_23 = S2 + (S3 - S2) * t
    T_23 = T2 + (T3 - T2) * t**1.65

    S_34 = np.array([S3, S4])
    T_34 = np.array([T3, T4])

    # Blowdown réel 4 -> 5*
    S_45star = np.array([S4, S5star])
    T_45star = np.array([T4, T5star])

    # Pertes échappement 5* -> 5
    S_5star5 = np.array([S5star, S5])
    T_5star5 = np.array([T5star, T5])

    col11, col22, col33 = st.columns([1, 2, 1])

    with col22:
        fig, ax = plt.subplots(figsize=(7.2, 5.0), dpi=120)

        ax.plot(S_grid, T_V1, color="0.75", lw=1.2, label=r"isochore $V_1$")
        ax.plot(S_grid, T_p1, color="0.65", lw=1.2, label=r"isobare $p_1$")

        ax.plot(S_12, T_12, color="black", lw=2.2)
        ax.plot(S_23, T_23, color="black", lw=2.2)
        ax.plot(S_34, T_34, color="black", lw=2.2, label="cycle idéal 1-2-3-4")

        ax.plot(S_45star, T_45star, color="tab:red", lw=3.0, label=r"blowdown réel $4 \to 5^*$")
        ax.plot(S_5star5, T_5star5, color="tab:orange", lw=3.0, label=r"pertes échappement $5^* \to 5$")

        points = {
            "1": (S1, T1),
            "2": (S2, T2),
            "3": (S3, T3),
            "4": (S4, T4),
            r"$5^*$": (S5star, T5star),
            "5": (S5, T5),
        }

        for name, (S, T) in points.items():
            ax.plot(S, T, "o", color="white", markeredgecolor="black", ms=6, zorder=5)
            ax.text(S + 0.012, T + 18, name, fontsize=11)

        for S, label in [(S1, "a"), (S4, "b"), (S5star, "c")]:
            ax.axvline(S, color="0.85", linestyle="--", lw=1)
            ax.text(S, min(T1, Tc) - 45, label, ha="center", fontsize=11)

        ax.axhline(Tc, color="0.35", linestyle=":", lw=1.4)
        ax.text(0.075, Tc + 15, r"$T_C$", fontsize=11)

        ax.text(S4 + 0.04, T4 - 80, r"$V_1$", fontsize=12)
        ax.text(S5star + 0.02, T5star - 80, r"$p_1$", fontsize=12)

        ax.set_xlabel(r"$S$")
        ax.set_ylabel(r"$T$")
        ax.set_title("Cycle thermique avec blowdown et pertes échappement")
        ax.grid(True, linestyle=":", alpha=0.5)
        ax.legend(fontsize=8, loc="upper left")

        ax.set_xlim(0.04, 0.85)
        ax.set_ylim(min(T1, Tc) - 80, T3 + 120)

        fig.tight_layout()
        st.pyplot(fig)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        st.metric(r"$U_4 - U_1$", f"{states['U4_minus_U1']:.1f}")

    with col2:
        st.metric(r"$H_{5^*} - H_1$", f"{states['H5star_minus_H1']:.1f}")

    with col3:
        st.metric(r"$H_5 - H_1$", f"{states['H5_minus_H1']:.1f}")

    st.markdown(
        rf"""
        ### Lecture

        - \(4\) : gaz encore dans le cylindre avant ouverture échappement.
        - \(5^*\) : gaz sortants après blowdown adiabatique irréversible.
        - \(5\) : gaz après pertes thermiques à l'échappement.
        - \(1\) : état froid de référence.

        $$
        H_{{5^*}} - H_1 = U_4 - U_1
        $$

        $$
        T_5 = (1-\varepsilon_{{LE}})T_{{5^*}}+\varepsilon_{{LE}}T_C
        $$

        avec ici :

        $$
        \varepsilon_{{LE}} = {eps_LE:.2f}
        $$
        """
    )
def draw_cylinder(ax, x0, state_name, T, p_label, energy_label, piston_y, gas_color="0.90"):
    """
    Dessin qualitatif d'un cylindre avec piston.
    piston_y petit  -> grand volume
    piston_y grand  -> petit volume
    """

    width = 1.0
    height = 2.2

    # Cylindre
    ax.plot([x0, x0], [0, height], color="black", lw=2)
    ax.plot([x0 + width, x0 + width], [0, height], color="black", lw=2)
    ax.plot([x0, x0 + width], [0, 0], color="black", lw=2)

    # Gaz
    ax.fill_between(
        [x0, x0 + width],
        [0, 0],
        [piston_y, piston_y],
        color=gas_color,
        alpha=0.7
    )

    # Piston
    ax.add_patch(
        plt.Rectangle(
            (x0 - 0.05, piston_y),
            width + 0.10,
            0.12,
            color="0.35"
        )
    )

    # Tige
    ax.add_patch(
        plt.Rectangle(
            (x0 + 0.45, piston_y + 0.12),
            0.10,
            height - piston_y,
            color="0.55"
        )
    )

    # Flèches pression extérieure
    ax.arrow(x0 + 0.20, height + 0.30, 0, -0.25, head_width=0.06, color="tab:red")
    ax.arrow(x0 + 0.80, height + 0.30, 0, -0.25, head_width=0.06, color="tab:red")

    ax.text(x0 + width / 2, -0.25, state_name, ha="center", fontsize=12, fontweight="bold")
    ax.text(x0 + width / 2, height + 0.42, p_label, ha="center", fontsize=10)
    ax.text(x0 + width / 2, 0.25, f"T = {T:.0f} K", ha="center", fontsize=9)
    ax.text(x0 + width / 2, 0.50, energy_label, ha="center", fontsize=9)



def plot_blowdown_cylinder_illustration():
    st.markdown(
        r"""
        ### Interprétation : énergie interne dans le cylindre et enthalpie des gaz sortants
        """
    )

    st.sidebar.header("Illustration cylindres")

    T1 = st.sidebar.slider("T₁ [K]", 280.0, 450.0, 330.0, 5.0, key="cyl_T1")
    T4 = st.sidebar.slider("T₄ [K]", 700.0, 1800.0, 1050.0, 10.0, key="cyl_T4")
    gamma = st.sidebar.slider("γ", 1.20, 1.40, 1.32, 0.01, key="cyl_gamma")
    irreversibility = st.sidebar.slider("Irréversibilité blowdown", 0.0, 1.0, 0.65, 0.01, key="cyl_irrev")
    eps_LE = st.sidebar.slider("ε_LE", 0.0, 0.6, 0.20, 0.01, key="cyl_epsLE")
    Tc = st.sidebar.slider("T_C [K]", 300.0, 900.0, 600.0, 10.0, key="cyl_Tc")

    states = blowdown_states(T1, T4, gamma, irreversibility, eps_LE, Tc)

    cv = 1.0
    cp = gamma

    fig, ax = plt.subplots(figsize=(10, 3.5), dpi=120)

    draw_cylinder(
        ax,
        x0=0.0,
        state_name="4",
        T=states["T4"],
        p_label=r"$p_4 > p_1$",
        energy_label=rf"$U_4-U_1={cv*(states['T4']-states['T1']):.0f}$",
        piston_y=1.30,
        gas_color="tab:red"
    )

    draw_cylinder(
        ax,
        x0=2.2,
        state_name=r"$5^*$",
        T=states["T5star"],
        p_label=r"$p_{5^*}=p_1$",
        energy_label=rf"$H_{{5^*}}-H_1={cp*(states['T5star']-states['T1']):.0f}$",
        piston_y=1.75,
        gas_color="tab:orange"
    )

    draw_cylinder(
        ax,
        x0=4.4,
        state_name="5",
        T=states["T5"],
        p_label=r"$p_5=p_1$",
        energy_label=rf"$H_5-H_1={cp*(states['T5']-states['T1']):.0f}$",
        piston_y=1.55,
        gas_color="gold"
    )

    draw_cylinder(
        ax,
        x0=6.6,
        state_name="1",
        T=states["T1"],
        p_label=r"$p_1$",
        energy_label=r"référence froide",
        piston_y=0.95,
        gas_color="tab:blue"
    )

    # Flèches entre états
    for x in [1.25, 3.45, 5.65]:
        ax.arrow(x, 1.1, 0.55, 0, head_width=0.08, head_length=0.12, color="black")

    ax.text(1.45, 1.28, "ouverture\néchappement", ha="center", fontsize=9)
    ax.text(3.65, 1.28, "pertes\néchappement", ha="center", fontsize=9)
    ax.text(5.85, 1.28, "retour\nréférence", ha="center", fontsize=9)

    ax.set_xlim(-0.4, 8.1)
    ax.set_ylim(-0.45, 2.85)
    ax.axis("off")
    

    fig.tight_layout()
    st.pyplot(fig)

    st.markdown(
        r"""
        ### Idée du dessin

        - Au point **4**, les gaz sont encore dans le cylindre : on parle surtout de leur énergie interne \(U_4\).
        - Au point **\(5^*\)**, les gaz sont sortants : on parle de leur enthalpie \(H_{5^*}\).
        - Au point **5**, les gaz ont perdu de la chaleur au niveau de la soupape/conduit échappement.
        - Le point **1** sert de référence froide.
        """
    )



# ============================================================
# TURBOCHARGER SELECTION PROCEDURE
# ============================================================

def plot_turbocharger_selection_procedure():
    """
    Méthode pédagogique de sélection d'un turbocompresseur.

    Le but n'est pas de remplacer une vraie carte constructeur, mais de montrer
    les dépendances principales : pression admission, température compresseur,
    débit d'air, température échappement, pression avant turbine et compatibilité.
    """

    st.sidebar.header("Paramètres turbo")

    # Atmosphère et gaz
    p0_bar = st.sidebar.slider("Pression ambiante p0 [bar]", 0.80, 1.20, 1.00, 0.01)
    T0 = st.sidebar.slider("Température ambiante T0 [K]", 260.0, 330.0, 298.0, 1.0)
    gamma_air = st.sidebar.slider("γ air", 1.30, 1.42, 1.38, 0.01)
    gamma_gas = st.sidebar.slider("γ gaz échappement", 1.25, 1.38, 1.32, 0.01)
    cp_air = st.sidebar.slider("cp air [J/kg/K]", 950.0, 1100.0, 1005.0, 5.0)
    cp_gas = st.sidebar.slider("cp gaz échappement [J/kg/K]", 1000.0, 1250.0, 1120.0, 5.0)

    st.sidebar.header("Moteur")
    displacement_L = st.sidebar.slider("Cylindrée totale [L]", 0.5, 16.0, 2.0, 0.1)
    rpm = st.sidebar.slider("Régime moteur [rpm]", 800, 7000, 3000, 100)
    eta_v = st.sidebar.slider("Rendement volumétrique ηv", 0.50, 1.30, 0.90, 0.01)
    Phi = st.sidebar.slider("Richesse relative Φ", 0.30, 1.20, 0.80, 0.01)
    ma1 = st.sidebar.slider("Rapport air/carburant stœchio ma1", 12.0, 18.0, 14.7, 0.1)

    st.sidebar.header("Compresseur et intercooler")
    PR_c = st.sidebar.slider("Rapport de pression compresseur p1/p0", 1.00, 4.00, 2.00, 0.02)
    eta_c = st.sidebar.slider("Rendement compresseur ηc", 0.45, 0.85, 0.72, 0.01)
    eps_ic = st.sidebar.slider("Efficacité intercooler εic", 0.0, 0.95, 0.65, 0.01)
    dp_ic_frac = st.sidebar.slider("Perte pression intercooler [%]", 0.0, 15.0, 4.0, 0.5) / 100.0

    st.sidebar.header("Turbine")
    T5 = st.sidebar.slider("Température entrée turbine T5 [K]", 650.0, 1250.0, 900.0, 10.0)
    eta_t = st.sidebar.slider("Rendement turbine ηt", 0.45, 0.85, 0.70, 0.01)
    eta_m = st.sidebar.slider("Rendement mécanique turbo ηm", 0.85, 1.00, 0.96, 0.01)
    p6_bar = st.sidebar.slider("Pression sortie turbine p6 [bar]", 0.90, 1.80, 1.05, 0.01)

    # Unités SI
    p0 = p0_bar * 1e5
    p1_comp = PR_c * p0
    p1 = p1_comp * (1.0 - dp_ic_frac)
    R_air = cp_air * (gamma_air - 1.0) / gamma_air

    # 1-2 Compresseur
    T1s = T0 * PR_c ** ((gamma_air - 1.0) / gamma_air)
    T1_star = T0 + (T1s - T0) / eta_c
    T1 = T0 + (1.0 - eps_ic) * (T1_star - T0)

    # Débit air moteur quatre temps : Vd * rpm/2 par minute
    Vd = displacement_L * 1e-3
    rho1 = p1 / (R_air * T1)
    mdot_a = rho1 * Vd * (rpm / 120.0) * eta_v
    mdot_c = Phi * mdot_a / ma1
    mdot_0 = mdot_a + mdot_c
    mdot_5 = mdot_a + mdot_c

    # Puissance compresseur et turbine nécessaire
    P_comp = mdot_0 * cp_air * (T1_star - T0)
    P_turb_req = P_comp / eta_m
    dT_turb_actual = P_turb_req / max(mdot_5 * cp_gas, 1e-12)
    T6 = T5 - dT_turb_actual
    T6s = T5 - dT_turb_actual / eta_t

    valid_turbine = T6s > 1.0 and T6 > 1.0
    if valid_turbine:
        PR_t = (T5 / T6s) ** (gamma_gas / (gamma_gas - 1.0))
        p5_bar = p6_bar * PR_t
    else:
        PR_t = np.nan
        p5_bar = np.nan

    st.header("Méthode de sélection d'un turbocompresseur")
    st.markdown(
        r"""
        La procédure impose d'abord le besoin côté admission, puis calcule la puissance demandée
        au compresseur. Ensuite, on cherche la pression avant turbine nécessaire pour fournir cette
        puissance avec les gaz d'échappement.
        """
    )

    # Résumé numérique
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("p1 après intercooler", f"{p1/1e5:.2f} bar")
    c2.metric("T1* sortie comp.", f"{T1_star:.0f} K")
    c3.metric("T1 admission", f"{T1:.0f} K")
    c4.metric("mdot air", f"{mdot_a:.3f} kg/s")
    c5.metric("p5 requis", "—" if not valid_turbine else f"{p5_bar:.2f} bar")

    # ------------------------------------------------------------
    # Etape 1
    # ------------------------------------------------------------

    cola, colb, colc = st.columns([1, 2, 1])
    
    st.subheader("1. Choisir la pression d'admission")
    PR_vec = np.linspace(1.0, 4.0, 250)
    p1_vec = PR_vec * p0_bar * (1.0 - dp_ic_frac)
    with colb:
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        ax.plot(PR_vec, p1_vec)
        ax.plot(PR_c, p1 / 1e5, "o", label="point choisi")
        ax.set_xlabel(r"Rapport de pression compresseur $p_{1^*}/p_0$")
        ax.set_ylabel(r"Pression admission après intercooler $p_1$ [bar]")
        ax.set_title("Pression admission imposée")
        ax.grid(True, linestyle=":")
        ax.legend()
        fig.tight_layout()
        st.pyplot(fig)
    st.markdown(
        r"""
        On choisit le niveau de suralimentation. C'est le besoin moteur : plus $p_1$ est élevé,
        plus on peut admettre d'air, mais plus le compresseur demande de puissance.
        """
    )

    # ------------------------------------------------------------
    # Etape 2
    # ------------------------------------------------------------

    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("2. Estimer le rendement compresseur et la température après compression")
    T1s_vec = T0 * PR_vec ** ((gamma_air - 1.0) / gamma_air)
    T1star_vec = T0 + (T1s_vec - T0) / eta_c
    T1_vec = T0 + (1.0 - eps_ic) * (T1star_vec - T0)


    with colb : 
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        ax.plot(PR_vec, T1s_vec, label="compression isentropique")
        ax.plot(PR_vec, T1star_vec, label="sortie compresseur réelle")
        ax.plot(PR_vec, T1_vec, label="après intercooler")
        ax.plot(PR_c, T1_star, "o")
        ax.plot(PR_c, T1, "o")
        ax.set_xlabel(r"$p_{1^*}/p_0$")
        ax.set_ylabel("Température [K]")
        ax.set_title("Échauffement compresseur et refroidissement intercooler")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
    st.markdown(
        r"""
        Le compresseur augmente la pression mais chauffe l'air. L'intercooler diminue ensuite
        $T_1$, ce qui augmente la densité admise dans le cylindre.
        """
    )

    # ------------------------------------------------------------
    # Etape 3
    # ------------------------------------------------------------
    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("3. Calculer le débit massique d'air")
    rpm_vec = np.linspace(800, 7000, 250)
    mdot_vec = rho1 * Vd * (rpm_vec / 120.0) * eta_v

    with colb : 
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        ax.plot(rpm_vec, mdot_vec, label=r"$\dot m_a$")
        ax.plot(rpm, mdot_a, "o", label="point moteur")
        ax.set_xlabel("Régime [rpm]")
        ax.set_ylabel(r"Débit d'air $\dot m_a$ [kg/s]")
        ax.set_title("Débit d'air admis par le moteur")
        ax.grid(True, linestyle=":")
        ax.legend()
        fig.tight_layout()
        st.pyplot(fig)
    st.markdown(
        r"""
        Pour un moteur quatre temps, le volume aspiré par seconde vaut approximativement
        $V_d N/120$. Le débit d'air augmente avec le régime, la cylindrée, le rendement volumétrique
        et la densité d'admission.
        """
    )

    # ------------------------------------------------------------
    # Etape 4
    # ------------------------------------------------------------
    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("4. Estimer la température entrée turbine")
    T5_vec = np.linspace(650.0, 1250.0, 250)
    P_avail_indicator = mdot_5 * cp_gas * (T5_vec - T0) / 1000.0

    with colb : 
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        ax.plot(T5_vec, P_avail_indicator, label=r"énergie thermique indicative $\dot m c_p(T_5-T_0)$")
        ax.axvline(T5, linestyle=":", label="T5 choisi")
        ax.set_xlabel(r"Température entrée turbine $T_5$ [K]")
        ax.set_ylabel("Puissance thermique indicative [kW]")
        ax.set_title("Importance de la température d'échappement")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
    st.markdown(
        r"""
        La turbine ne récupère pas toute cette énergie, mais une température $T_5$ élevée donne
        une plus grande chute d'enthalpie possible. C'est pourquoi la température d'échappement est centrale.
        """
    )

    # ------------------------------------------------------------
    # Etape 5
    # ------------------------------------------------------------
    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("5. Calculer la pression entrée turbine nécessaire")
    P_comp_kW = P_comp / 1000.0
    P_turb_kW = P_turb_req / 1000.0

    if not valid_turbine:
        st.warning("La turbine ne peut pas fournir la puissance demandée avec ces paramètres : T6 ou T6s devient non physique. Augmenter T5, le débit, ou réduire le boost.")
    else:
        with colb:
            p5_scan = np.linspace(p6_bar * 1.01, max(6.0, p5_bar * 1.4), 250)
            T6s_scan = T5 * (p6_bar / p5_scan) ** ((gamma_gas - 1.0) / gamma_gas)
            P_turb_scan = mdot_5 * cp_gas * eta_t * (T5 - T6s_scan) * eta_m / 1000.0

            fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
            ax.plot(p5_scan, P_turb_scan, label="puissance turbine disponible")
            ax.axhline(P_comp_kW, linestyle=":", label="puissance compresseur demandée")
            ax.plot(p5_bar, P_comp_kW, "o", label="p5 requis")
            ax.set_xlabel(r"Pression entrée turbine $p_5$ [bar]")
            ax.set_ylabel("Puissance sur l'arbre [kW]")
            ax.set_title("Bilan de puissance turbine-compresseur")
            ax.grid(True, linestyle=":")
            ax.legend(fontsize=8)
            fig.tight_layout()
            st.pyplot(fig)

    st.markdown(
        rf"""
        Le compresseur demande ici environ **{P_comp_kW:.1f} kW**. La turbine doit fournir cette puissance
        à travers l'arbre. On augmente donc la détente turbine, donc généralement $p_5$, jusqu'à obtenir
        $P_T \simeq P_C$. Une valeur élevée de $p_5$ signifie cependant plus de contre-pression échappement.
        """
    )

    # ------------------------------------------------------------
    # Etape 6
    # ------------------------------------------------------------
    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("6. Choisir un compresseur et valider son rendement")
    ma_grid = np.linspace(0.01, max(0.5, mdot_a * 2.2), 120)
    pr_grid = np.linspace(1.0, 4.0, 120)
    M, PR = np.meshgrid(ma_grid, pr_grid)
    eta_map_c = 0.78 - 0.55 * ((M - 0.16) / 0.18) ** 2 - 0.12 * ((PR - 2.1) / 1.2) ** 2
    eta_map_c = np.clip(eta_map_c, 0.45, 0.80)


    with colb:
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        cs = ax.contour(M, PR, eta_map_c, levels=[0.55, 0.60, 0.65, 0.70, 0.75], linewidths=1.0)
        ax.clabel(cs, inline=True, fontsize=8)
        ax.plot(mdot_a, PR_c, "o", label="point demandé")
        ax.set_xlabel(r"Débit air $\dot m_a$ [kg/s]")
        ax.set_ylabel(r"Rapport de pression $p_{1^*}/p_0$")
        ax.set_title("Carte compresseur simplifiée")
        ax.grid(True, linestyle=":")
        ax.legend()
        fig.tight_layout()
        st.pyplot(fig)
    st.markdown(
        r"""
        Sur une vraie carte compresseur, on vérifie que le point débit/rapport de pression tombe dans
        une zone de rendement acceptable, sans surge et sans overspeed. Si le rendement lu diffère du
        rendement supposé, il faut itérer l'étape 2.
        """
    )

    # ------------------------------------------------------------
    # Etape 7
    # ------------------------------------------------------------
    st.subheader("7. Choisir la turbine et valider son rendement")
    cola, colb, colc = st.columns([1, 2, 1])
    with colb:
        if valid_turbine:
            er_grid = np.linspace(1.01, max(5.0, PR_t * 1.4), 120)
            mg_grid = np.linspace(0.01, max(0.55, mdot_5 * 2.2), 120)
            MG, ER = np.meshgrid(mg_grid, er_grid)
            eta_map_t = 0.76 - 0.40 * ((MG - 0.18) / 0.22) ** 2 - 0.10 * ((ER - 2.5) / 1.5) ** 2
            eta_map_t = np.clip(eta_map_t, 0.45, 0.78)

            fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
            cs = ax.contour(MG, ER, eta_map_t, levels=[0.55, 0.60, 0.65, 0.70, 0.75], linewidths=1.0)
            ax.clabel(cs, inline=True, fontsize=8)
            ax.plot(mdot_5, PR_t, "o", label="point turbine requis")
            ax.set_xlabel(r"Débit gaz $\dot m_5$ [kg/s]")
            ax.set_ylabel(r"Rapport d'expansion turbine $p_5/p_6$")
            ax.set_title("Carte turbine simplifiée")
            ax.grid(True, linestyle=":")
            ax.legend()
            fig.tight_layout()
            st.pyplot(fig)
        else:
            st.info("Aucune carte turbine affichée car le point turbine calculé est non physique.")

    st.markdown(
        r"""
        La turbine doit accepter le débit de gaz et fournir le rapport d'expansion nécessaire.
        Si le rendement réel n'est pas celui supposé, il faut revenir à l'étape 5.
        """
    )

    # ------------------------------------------------------------
    # Etape 8
    # ------------------------------------------------------------
    cola, colb, colc = st.columns([1, 2, 1])
    st.subheader("8. Vérifier la compatibilité compresseur-turbine")
    labels = ["p0", "p1 après IC", "p5 avant turbine", "p6 sortie turbine"]
    values = [p0_bar, p1 / 1e5, 0.0 if not valid_turbine else p5_bar, p6_bar]

    with colb:
        fig, ax = plt.subplots(figsize=(5.8, 3.4), dpi=120)
        ax.bar(labels, values)
        ax.set_ylabel("Pression [bar]")
        ax.set_title("Niveaux de pression du système turbo")
        ax.grid(True, axis="y", linestyle=":")
        fig.tight_layout()
        st.pyplot(fig)

    if valid_turbine:
        backpressure_ratio = p5_bar / max(p1 / 1e5, 1e-12)
        st.metric("Rapport contre-pression / admission", f"{backpressure_ratio:.2f}")
        if backpressure_ratio > 2.5:
            st.warning("Contre-pression élevée : la turbine est probablement trop restrictive ou le boost demandé est trop élevé.")
        elif backpressure_ratio < 1.0:
            st.info("Contre-pression faible : point favorable, à vérifier avec une vraie carte turbine.")
        else:
            st.success("Compatibilité plausible pour ce modèle simplifié.")

    st.markdown(
        r"""
        Le compresseur et la turbine doivent être compatibles sur le même arbre : même vitesse de rotation,
        puissance équilibrée et pressions réalistes. La vraie validation se fait avec les cartes constructeur.
        """
    )


def plot_fmep_specific_power():
    st.sidebar.header("Paramètres FMEP")

    # -----------------------------
    # Géométrie moteur
    # -----------------------------
    z = st.sidebar.slider("Nombre de cylindres z", 1, 16, 4, 1)
    B_mm = st.sidebar.slider("Bore B [mm]", 50.0, 130.0, 82.0, 1.0)
    S_mm = st.sidebar.slider("Stroke S [mm]", 40.0, 140.0, 90.0, 1.0)
    rpm_min = st.sidebar.slider("Régime min [rpm]", 500, 3000, 1000, 100)
    rpm_max = st.sidebar.slider("Régime max [rpm]", 3000, 9000, 6500, 100)

    B = B_mm / 1000.0
    S = S_mm / 1000.0
    kappa = S / B

    rpm = np.linspace(rpm_min, rpm_max, 300)
    u = S * rpm / 30.0  # mean piston speed [m/s]

    # -----------------------------
    # Pressions moteur
    # -----------------------------
    imep_bar = st.sidebar.slider("imep [bar]", 2.0, 25.0, 10.0, 0.5)
    cmep_bar = st.sidebar.slider("cmep [bar]", 0.2, 8.0, 2.0, 0.1)
    pie_bar = st.sidebar.slider("p_ie admission/échappement [bar]", 0.0, 2.0, 1.0, 0.05)

    imep = imep_bar * 1e5
    cmep = cmep_bar * 1e5
    pie = pie_bar * 1e5

    # -----------------------------
    # Segments
    # -----------------------------
    st.sidebar.subheader("Segments")
    n_rings = st.sidebar.slider("Nombre de segments par piston", 1, 5, 3, 1)
    h_mm = st.sidebar.slider("Hauteur totale efficace h [mm]", 0.5, 8.0, 3.0, 0.1)
    f_ring = st.sidebar.slider("Coefficient frottement segments f", 0.02, 0.25, 0.08, 0.01)
    pel_bar = st.sidebar.slider("Pression élastique p_el [bar]", 0.1, 3.0, 0.8, 0.1)

    h = h_mm / 1000.0
    pel = pel_bar * 1e5
    t = 4.0  # moteur 4 temps

    fmep_rings = 4.0 * f_ring * h / B * (
        n_rings * t * pel + 2.0 * cmep + imep + (t - 2.0) * pie
    )
    fmep_rings_vec = np.full_like(rpm, fmep_rings)

    # -----------------------------
    # Jupe piston / frottement visqueux
    # -----------------------------
    st.sidebar.subheader("Piston skirt")
    mu = st.sidebar.slider("Viscosité huile μ [Pa.s]", 0.002, 0.050, 0.012, 0.001)
    clearance_um = st.sidebar.slider("Jeu huile piston jB [µm]", 5.0, 80.0, 25.0, 1.0)
    L_over_B = st.sidebar.slider("Longueur contact L/B", 0.1, 1.5, 0.6, 0.05)

    clearance = clearance_um * 1e-6

    fmep_piston = np.pi**2 * t * mu * u / clearance * L_over_B

    # -----------------------------
    # Paliers lisses
    # -----------------------------
    st.sidebar.subheader("Journal bearings")
    n_bearings = st.sidebar.slider("Nombre de paliers lisses", 1, 20, 9, 1)
    R_over_B = st.sidebar.slider("Rayon palier R/B", 0.05, 0.40, 0.18, 0.01)
    l_over_B = st.sidebar.slider("Longueur palier l/B", 0.05, 0.80, 0.25, 0.01)

    R = R_over_B * B
    l = l_over_B * B

    fmep_bearings = (
        n_bearings / z
        * 8.0 * np.pi**2 * t / kappa**2
        * mu * u / clearance
        * R**2 * l / B**3
    )

    # -----------------------------
    # Auxiliaires + distribution
    # -----------------------------
    fmep_aux_bar = st.sidebar.slider("Auxiliaires + distribution [bar]", 0.0, 1.5, 0.35, 0.05)
    fmep_aux = np.full_like(rpm, fmep_aux_bar * 1e5)

    fmep_total = fmep_rings_vec + fmep_piston + fmep_bearings + fmep_aux

    # -----------------------------
    # Modèle global empirique
    # -----------------------------
    st.sidebar.subheader("Modèle global")
    fmep0_bar = st.sidebar.slider("fmep0 [bar]", 0.0, 2.0, 0.6, 0.05)
    ks = st.sidebar.slider("k_s effet charge", 0.00, 0.20, 0.04, 0.005)
    kv = st.sidebar.slider("k_v effet vitesse", 0.0, 10000.0, 3000.0, 100.0)

    fmep_emp = fmep0_bar * 1e5 + ks * (2.0 * cmep + imep) + kv * u / B

    # -----------------------------
    # Puissance et specific power
    # -----------------------------
    VD = z * np.pi * B**2 * S / 4.0
    bmep = imep - fmep_total
    bmep_emp = imep - fmep_emp

    Pb = bmep * VD * rpm / (30.0 * t)
    Pb_emp = bmep_emp * VD * rpm / (30.0 * t)

    specific_power = Pb / VD / 1000.0 / 1000.0  # kW/L
    specific_power_emp = Pb_emp / VD / 1000.0 / 1000.0

    # -----------------------------
    # Affichage
    # -----------------------------
    st.subheader("FMEP, puissance spécifique et downsizing")

    col1, col2 = st.columns([1, 1])

    with col1:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.stackplot(
            rpm,
            fmep_rings_vec / 1e5,
            fmep_piston / 1e5,
            fmep_bearings / 1e5,
            fmep_aux / 1e5,
            labels=["segments", "piston skirt", "paliers lisses", "auxiliaires/distribution"],
            alpha=0.8,
        )

        ax.plot(rpm, fmep_total / 1e5, linewidth=2, label="FMEP total")
        ax.plot(rpm, fmep_emp / 1e5, linestyle="--", linewidth=2, label="modèle global")

        ax.set_xlabel("Engine speed [rpm]")
        ax.set_ylabel("FMEP [bar]")
        ax.set_title("Pertes mécaniques équivalentes")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig.tight_layout()
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.plot(rpm, Pb / 1000.0, label="Puissance utile [kW]")
        ax.plot(rpm, Pb_emp / 1000.0, linestyle="--", label="Puissance modèle global [kW]")

        ax2 = ax.twinx()
        ax2.plot(rpm, specific_power, linestyle=":", label="Specific power [kW/L]")
        ax2.plot(rpm, specific_power_emp, linestyle="-.", label="Specific power modèle [kW/L]")

        ax.set_xlabel("Engine speed [rpm]")
        ax.set_ylabel("Power [kW]")
        ax2.set_ylabel("Specific power [kW/L]")
        ax.set_title("Puissance et puissance spécifique")
        ax.grid(True, linestyle=":")

        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, fontsize=8)

        fig.tight_layout()
        st.pyplot(fig)

    # -----------------------------
    # Valeurs au régime max
    # -----------------------------
    idx = -1
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("FMEP total à rpm max", f"{fmep_total[idx]/1e5:.2f} bar")
    with c2:
        st.metric("BMEP à rpm max", f"{bmep[idx]/1e5:.2f} bar")
    with c3:
        st.metric("Puissance à rpm max", f"{Pb[idx]/1000:.1f} kW")
    with c4:
        st.metric("Specific power à rpm max", f"{specific_power[idx]:.1f} kW/L")

    # -----------------------------
    # Downsizing interactif
    # -----------------------------
    st.subheader("Downsizing : même puissance avec moins de cylindrée")

    col_a, col_b = st.columns([1, 1])

    with col_a:
        downsizing = st.slider("Facteur de downsizing V_D,new / V_D,old", 0.30, 1.00, 0.60, 0.05)
        boost_factor = 1.0 / downsizing
        st.metric("BMEP nécessaire relatif", f"× {boost_factor:.2f}")

    with col_b:
        st.markdown(
            rf"""
            Si on réduit la cylindrée à `{downsizing:.2f}` de la valeur initiale, 
            il faut environ multiplier le **bmep** par `{boost_factor:.2f}` pour garder la même puissance au même régime.

            C’est l’idée du **downsizing** :

            $$
            P_b = bmep \, V_D \, \frac{{rpm}}{{30t}}
            $$

            Donc, à régime fixé :

            $$
            P_b \propto bmep \, V_D
            $$

            Réduire \(V_D\) impose donc d’augmenter \(bmep\), généralement par turbocharging.
            """
        )

    # -----------------------------
    # Explications
    # -----------------------------
    st.markdown(
        r"""
        ## Lecture physique

        ### 1. FMEP

        Le **FMEP** est une pression fictive équivalente aux pertes mécaniques :

        $$
        fmep = \frac{W_f}{V_D}
        $$

        Ce n’est pas une pression réelle dans le cylindre. C’est une manière pratique
        d’exprimer les pertes sous forme comparable à \(imep\) et \(bmep\).

        ---

        ### 2. Segments

        Les segments frottent sur la paroi du cylindre. Leur contribution dépend surtout :

        - de la pression élastique du segment ;
        - de la pression gaz derrière le segment ;
        - du rapport \(h/B\).

        Modèle utilisé :

        $$
        fmep_s =
        4f\frac{h}{B}
        \left(
        n_s t p_{el}
        + 2cmep
        + imep
        + (t-2)p_{ie}
        \right)
        $$

        Le terme est presque constant avec le régime si les pressions restent fixées.
        C’est pourquoi les pertes segments sont souvent vues comme une contribution
        importante mais assez peu dépendante de la vitesse.

        ---

        ### 3. Piston skirt

        La jupe du piston glisse sur un film d’huile. La perte augmente avec la vitesse moyenne du piston :

        $$
        u = \frac{S\,rpm}{30}
        $$

        Donc, quand le régime augmente, la vitesse de glissement augmente et les pertes visqueuses augmentent.

        ---

        ### 4. Journal bearings

        Les paliers lisses du vilebrequin et des bielles dissipent de l’énergie par cisaillement du film d’huile.

        Ce ne sont pas des roulements à billes : l’arbre tourne dans un coussinet, séparé par un film d’huile.

        Les pertes augmentent avec :

        - la viscosité \(\mu\) ;
        - la vitesse moyenne piston \(u\) ;
        - le nombre de paliers ;
        - une faible épaisseur de film d’huile.

        ---

        ### 5. Modèle global

        Le cours résume les pertes totales par :

        $$
        fmep = fmep_0 + k_s(2cmep + imep) + k_v\frac{u}{B}
        $$

        Interprétation :

        - \(fmep_0\) : pertes constantes ;
        - \(k_s(2cmep+imep)\) : effet de charge ;
        - \(k_v u/B\) : effet de vitesse.

        ---

        ### 6. Lien avec le travail utile

        Le travail indiqué vient de la combustion :

        $$
        imep = \frac{W_i}{V_D}
        $$

        Les frottements enlèvent une partie :

        $$
        bmep = imep - fmep
        $$

        Donc :

        - \(imep\) = travail produit dans le cylindre ;
        - \(fmep\) = pertes mécaniques ;
        - \(bmep\) = travail utile à l’arbre.

        ---

        ### 7. Specific power

        La puissance spécifique est :

        $$
        PS = \frac{P_b}{V_D}
        $$

        Pour un moteur 4 temps :

        $$
        P_b = bmep\,V_D\,\frac{rpm}{30t}
        $$

        Donc :

        $$
        PS = bmep\,\frac{rpm}{30t}
        $$

        ou encore avec la vitesse moyenne piston :

        $$
        PS = bmep\frac{u}{tS}
        $$

        Pour augmenter la puissance spécifique, il faut donc :

        - augmenter \(bmep\), souvent par turbocharging ;
        - augmenter le régime ;
        - augmenter la vitesse moyenne piston acceptable.

        ---

        ### 8. Downsizing

        Le downsizing consiste à réduire la cylindrée tout en gardant la puissance.

        Comme :

        $$
        P_b \propto bmep\,V_D
        $$

        si \(V_D\) diminue, il faut augmenter \(bmep\).

        C’est pourquoi un moteur downsizé est presque toujours suralimenté :
        le turbo augmente la masse d’air admise, donc la quantité de carburant brûlable,
        donc \(imep\) et \(bmep\).
        """
    )


def parse_float_list(text, default):
    try:
        vals = [float(x.strip()) for x in text.split(",") if x.strip() != ""]
        return vals if len(vals) > 0 else default
    except Exception:
        return default


def parse_int_list(text, default):
    try:
        vals = [int(x.strip()) for x in text.split(",") if x.strip() != ""]
        return vals if len(vals) > 0 else default
    except Exception:
        return default


def wrap720(x):
    return x % 720.0


def harmonic_components(theta, phi, beta):
    """
    Approximation slide :
    H1 ~ cos(theta)
    H2 ~ cos(2 theta)/beta
    H4 ~ -cos(4 theta)/(4 beta^3)
    """
    a = theta + phi
    H1 = np.cos(a)
    H2 = np.cos(2.0 * a) / beta
    H4 = -np.cos(4.0 * a) / (4.0 * beta**3)
    return H1, H2, H4


def plot_crankshaft_balancing_and_firing():
    st.sidebar.header("Vilebrequin, H1/H2 et firing order")

    # ------------------------------------------------------------
    # Paramètres principaux
    # ------------------------------------------------------------
    n_cyl = st.sidebar.slider("Nombre de cylindres", 1, 12, 4, 1)

    default_angles = {
        1: "0",
        2: "0,180",
        3: "0,120,240",
        4: "0,180,180,0",
        5: "0,144,288,72,216",
        6: "0,120,240,360,480,600",
        8: "0,90,180,270,360,450,540,630",
    }

    angles_text = st.sidebar.text_input(
        "Angles de maneton par cylindre [deg]",
        default_angles.get(n_cyl, ",".join([str(i * 360 / n_cyl) for i in range(n_cyl)]))
    )

    firing_text = st.sidebar.text_input(
        "Firing order",
        ",".join([str(i + 1) for i in range(n_cyl)])
    )

    m_alt = st.sidebar.slider("Masse alternative par cylindre m_alt [kg]", 0.1, 3.0, 0.6, 0.05)
    m_rot = st.sidebar.slider("Masse rotative par cylindre m_rot [kg]", 0.0, 3.0, 0.8, 0.05)
    M_engine = st.sidebar.slider("Masse moteur M [kg]", 20.0, 500.0, 150.0, 5.0)

    C_mm = st.sidebar.slider("Course C [mm]", 40.0, 160.0, 80.0, 1.0)
    beta = st.sidebar.slider("β = L/R", 2.5, 5.0, 3.5, 0.1)
    rpm = st.sidebar.slider("Régime [rpm]", 500, 9000, 4000, 100)

    cyl_spacing_mm = st.sidebar.slider("Espacement entre cylindres [mm]", 60.0, 160.0, 95.0, 5.0)
    gas_torque_amp = st.sidebar.slider("Amplitude couple pression simplifié [N.m]", 0.0, 500.0, 120.0, 10.0)
    combustion_width = st.sidebar.slider("Largeur impulsion combustion [deg]", 10.0, 80.0, 35.0, 1.0)

    # ------------------------------------------------------------
    # Préparation
    # ------------------------------------------------------------
    crank_angles_deg = parse_float_list(angles_text, [i * 360 / n_cyl for i in range(n_cyl)])
    firing_order = parse_int_list(firing_text, list(range(1, n_cyl + 1)))

    if len(crank_angles_deg) != n_cyl:
        st.warning("Le nombre d'angles ne correspond pas au nombre de cylindres. Valeurs automatiques utilisées.")
        crank_angles_deg = [i * 360 / n_cyl for i in range(n_cyl)]

    firing_order = [c for c in firing_order if 1 <= c <= n_cyl]
    if len(firing_order) != n_cyl:
        st.warning("Le firing order doit contenir chaque cylindre une seule fois. Ordre automatique utilisé.")
        firing_order = list(range(1, n_cyl + 1))

    theta_deg = np.linspace(0.0, 720.0, 2000)
    theta = np.deg2rad(theta_deg)

    phi_deg = np.array(crank_angles_deg)
    phi = np.deg2rad(phi_deg)

    C = C_mm / 1000.0
    R = C / 2.0
    omega = 2.0 * np.pi * rpm / 60.0

    x_pos = (np.arange(n_cyl) - (n_cyl - 1) / 2.0) * cyl_spacing_mm / 1000.0

    F_scale_alt = m_alt * R * omega**2
    F_scale_rot = m_rot * R * omega**2

    # ------------------------------------------------------------
    # Forces par cylindre
    # ------------------------------------------------------------
    F_H1 = np.zeros_like(theta)
    F_H2 = np.zeros_like(theta)
    F_H4 = np.zeros_like(theta)

    F_alt_z_total = np.zeros_like(theta)
    F_rot_z_total = np.zeros_like(theta)
    F_rot_y_total = np.zeros_like(theta)

    M_pitch = np.zeros_like(theta)
    M_yaw = np.zeros_like(theta)

    for i in range(n_cyl):
        H1, H2, H4 = harmonic_components(theta, phi[i], beta)

        F_alt_z = F_scale_alt * (H1 + H2 + H4)
        F_rot_z = F_scale_rot * np.cos(theta + phi[i])
        F_rot_y = F_scale_rot * np.sin(theta + phi[i])

        F_H1 += F_scale_alt * H1
        F_H2 += F_scale_alt * H2
        F_H4 += F_scale_alt * H4

        F_alt_z_total += F_alt_z
        F_rot_z_total += F_rot_z
        F_rot_y_total += F_rot_y

        M_pitch += x_pos[i] * (F_alt_z + F_rot_z)
        M_yaw += x_pos[i] * F_rot_y

    F_vertical = F_alt_z_total + F_rot_z_total
    F_horizontal = F_rot_y_total

    # Déplacement vertical simplifié : F = M a, a = omega² d²z/dtheta²
    z_vertical = -F_vertical / (M_engine * omega**2)

    # ------------------------------------------------------------
    # Couple pression simplifié avec firing order
    # ------------------------------------------------------------
    fire_times = np.linspace(0.0, 720.0, n_cyl, endpoint=False)
    torque_gas = np.zeros_like(theta_deg)

    firing_events = []
    for k, cyl in enumerate(firing_order):
        t_fire = fire_times[k]
        firing_events.append((cyl, t_fire))

        d = ((theta_deg - t_fire + 360.0) % 720.0) - 360.0
        pulse = np.exp(-0.5 * (d / combustion_width) ** 2)

        # bras de levier simplifié : couple positif surtout après PMH
        torque_gas += gas_torque_amp * pulse

    torque_inertia = 0.02 * R * F_alt_z_total * np.sin(theta)
    torque_total = torque_gas + torque_inertia

    M_roll_pressure = -torque_gas
    M_roll_inertia = -torque_inertia
    M_roll_total = -torque_total

    # ------------------------------------------------------------
    # Affichage
    # ------------------------------------------------------------
    st.subheader("Vilebrequin : forces d'inertie, moments et ordre d'allumage")

    col1, col2 = st.columns([1, 1])

    # ------------------------------------------------------------
    # Graphe H1/H2/H4
    # ------------------------------------------------------------
    with col1:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.plot(theta_deg, F_H1, label="H1 total")
        ax.plot(theta_deg, F_H2, label="H2 total")
        ax.plot(theta_deg, F_H4, label="H4 total")
        ax.plot(theta_deg, F_H1 + F_H2 + F_H4, linewidth=2, label="alternatif total")

        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_ylabel("Force verticale alternative [N]")
        ax.set_title("Composantes H1, H2, H4")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)

    # ------------------------------------------------------------
    # Graphe forces globales
    # ------------------------------------------------------------
    with col2:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.plot(theta_deg, F_alt_z_total, label="verticale alternative")
        ax.plot(theta_deg, F_rot_z_total, label="verticale rotative")
        ax.plot(theta_deg, F_vertical, linewidth=2, label="verticale totale")
        ax.plot(theta_deg, F_horizontal, linestyle="--", label="horizontale rotative")

        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_ylabel("Force [N]")
        ax.set_title("Forces sur le bloc moteur")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)

    col3, col4 = st.columns([1, 1])

    # ------------------------------------------------------------
    # Moments
    # ------------------------------------------------------------
    with col3:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.plot(theta_deg, M_pitch, label="pitch / tangage")
        ax.plot(theta_deg, M_yaw, label="yaw / lacet")
        ax.plot(theta_deg, M_roll_total, label="roll total")
        ax.plot(theta_deg, M_roll_pressure, linestyle=":", label="roll pression")
        ax.plot(theta_deg, M_roll_inertia, linestyle="--", label="roll inertie")

        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_ylabel("Moment [N.m]")
        ax.set_title("Moments sur le bloc moteur")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)

    # ------------------------------------------------------------
    # Déplacement vertical
    # ------------------------------------------------------------
    with col4:
        fig, ax = plt.subplots(figsize=(6.2, 4.0), dpi=120)

        ax.plot(theta_deg, 1000.0 * z_vertical, label="z vertical simplifié")

        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_ylabel("Déplacement [mm]")
        ax.set_title("Oscillation verticale équivalente")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)

    # ------------------------------------------------------------
    # Firing order
    # ------------------------------------------------------------
    st.subheader("Illustration du firing order")

    col5, col6 = st.columns([1, 1])

    with col5:
        fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=120)

        for cyl, t_fire in firing_events:
            ax.vlines(t_fire, 0.0, 1.0, linewidth=2)
            ax.text(t_fire, 1.05, str(cyl), ha="center", va="bottom", fontsize=11)

        ax.set_xlim(0, 720)
        ax.set_ylim(0, 1.25)
        ax.set_yticks([])
        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_title("Allumages sur un cycle 4 temps")
        ax.grid(True, axis="x", linestyle=":")

        fig.tight_layout()
        st.pyplot(fig)

    with col6:
        fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=120)

        ax.plot(theta_deg, torque_gas, label="couple pression")
        ax.plot(theta_deg, torque_inertia, label="couple inertiel")
        ax.plot(theta_deg, torque_total, linewidth=2, label="couple total")

        for cyl, t_fire in firing_events:
            ax.axvline(t_fire, linestyle=":", linewidth=1)
            ax.text(t_fire, max(torque_total) * 1.02, str(cyl), ha="center", fontsize=9)

        ax.set_xlabel("Angle vilebrequin [deg]")
        ax.set_ylabel("Couple [N.m]")
        ax.set_title("Couple instantané simplifié")
        ax.grid(True, linestyle=":")
        ax.legend(fontsize=8)

        fig.tight_layout()
        st.pyplot(fig)

    # ------------------------------------------------------------
    # Tableau des intervalles
    # ------------------------------------------------------------
    st.markdown("### Intervalles d'allumage")

    rows = []
    for k in range(n_cyl):
        cyl_a = firing_order[k]
        cyl_b = firing_order[(k + 1) % n_cyl]
        t_a = fire_times[k]
        t_b = fire_times[(k + 1) % n_cyl]
        if k == n_cyl - 1:
            t_b += 720.0
        rows.append({
            "transition": f"{cyl_a} → {cyl_b}",
            "angle départ [deg]": t_a,
            "angle arrivée [deg]": t_b,
            "intervalle [deg]": t_b - t_a,
        })

    st.table(rows)

    # ------------------------------------------------------------
    # Métriques
    # ------------------------------------------------------------
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Max |F verticale|", f"{np.max(np.abs(F_vertical)):.0f} N")
    with c2:
        st.metric("Max |F horizontale|", f"{np.max(np.abs(F_horizontal)):.0f} N")
    with c3:
        st.metric("Max |pitch|", f"{np.max(np.abs(M_pitch)):.0f} N.m")
    with c4:
        st.metric("Max |roll|", f"{np.max(np.abs(M_roll_total)):.0f} N.m")

    # ------------------------------------------------------------
    # Texte explicatif
    # ------------------------------------------------------------
    st.markdown(
        r"""
        ## Lecture physique

        ### 1. Addition des cylindres

        Le principe du cours est simple : les charges d'un moteur multi-cylindres sont obtenues
        par addition directe des contributions de chaque cylindre, avec leur déphasage de vilebrequin.

        $$
        F_{total}(\theta)
        =
        \sum_i F_i(\theta+\phi_i)
        $$

        Le slider des angles de maneton permet de modifier ces déphasages.

        ---

        ### 2. Masse alternative et masse rotative

        La masse alternative correspond aux pièces qui montent et descendent :

        - piston ;
        - axe ;
        - segments ;
        - partie alternative de la bielle.

        Elle crée surtout une force verticale.

        La masse rotative correspond aux pièces qui tournent avec le vilebrequin :

        - maneton ;
        - partie rotative de la bielle ;
        - contrepoids.

        Elle crée une force centrifuge tournante, avec une composante verticale et une composante horizontale.

        ---

        ### 3. H1 et H2

        Pour un cylindre, l'accélération du piston contient principalement :

        $$
        H1 : \cos \theta
        $$

        et

        $$
        H2 : \frac{\cos 2\theta}{\beta}
        $$

        H1 est la composante primaire.

        H2 est la composante secondaire. Elle vient du fait que la bielle n'est pas infiniment longue.
        Si \(\beta=L/R\) était infini, H2 disparaîtrait.

        ---

        ### 4. Cas typique du 4 cylindres en ligne

        Avec les angles :

        $$
        0^\circ,\ 180^\circ,\ 180^\circ,\ 0^\circ
        $$

        les forces H1 s'annulent :

        $$
        \cos(\theta+\pi)=-\cos\theta
        $$

        Mais H2 ne s'annule pas :

        $$
        \cos(2(\theta+\pi))=\cos(2\theta)
        $$

        Donc le 4 cylindres en ligne garde une force verticale secondaire importante.
        C'est le mode H2, souvent compensé par des arbres de Lanchester.

        ---

        ### 5. Forces et moments sur le bloc

        Le graphe des forces montre :

        - force verticale alternative ;
        - force verticale rotative ;
        - force horizontale rotative ;
        - force totale.

        Le graphe des moments montre :

        - pitch : moment de tangage ;
        - yaw : moment de lacet ;
        - roll : moment de roulis.

        La pression de combustion agit surtout en roll, car elle produit un couple sur le vilebrequin
        et donc un couple de réaction opposé sur le bloc.

        ---

        ### 6. Firing order

        Pour un moteur 4 temps, un cycle complet vaut :

        $$
        720^\circ
        $$

        Donc pour \(n\) cylindres, l'espacement idéal entre combustions est :

        $$
        \Delta \theta_{fire}=\frac{720^\circ}{n}
        $$

        Le graphe "Allumages sur un cycle" place les combustions dans cet ordre.
        Le tableau donne explicitement les intervalles.

        Important : l'ordre d'allumage ne change pas directement l'équilibrage inertiel.
        L'équilibrage inertiel dépend surtout des angles de maneton.
        Le firing order change surtout :

        - le couple instantané ;
        - la régularité de combustion ;
        - les vibrations torsionnelles ;
        - les échanges dans les collecteurs admission/échappement.
        """
    )


def plot_placeholder():
    st.sidebar.header("Paramètres")
    st.sidebar.info("Ce graphe sera ajouté plus tard.")

    st.write("Graphe pas encore implémenté.")

    st.markdown(
        """
        ### Informations sur le graphe

        Zone réservée pour les explications.
        """
    )


# ============================================================
# APP STREAMLIT
# ============================================================

st.set_page_config(
    page_title="Internal Combustion Engine Explorer",
    layout="wide",
)

st.title("Internal Combustion Engine Explorer")

graph_choice = st.sidebar.selectbox(
    "Choisir le graphe",
    [
        "Otto : rendement et cycle p-V",
        "Diesel : rendement et cycle p-V",
        "Cycle mixte : rendement et cycle p-V",
        "Otto : cycle réel vs idéal",
        "Cycle réel : ODE pression, dégagement de chaleur et entropie",
        "Cycle réel : inefficacités de combustion et pompage",
        "Cycle thermique avec blowdown",
        "Turbo selection procedure",
        "FMEP, specific power et downsizing",
        "Vilebrequin : équilibrage et firing order",
    ]
)

if graph_choice == "Otto : rendement et cycle p-V":
    plot_otto_overview()
elif graph_choice == "Diesel : rendement et cycle p-V":
    plot_diesel_overview()
elif graph_choice == "Cycle mixte : rendement et cycle p-V":
    plot_limited_pressure_overview()
elif graph_choice == "Otto : cycle réel vs idéal":
    plot_otto_real_vs_ideal()
elif graph_choice == "Cycle réel : ODE pression, dégagement de chaleur et entropie":
    plot_real_cycle_ode_p_q_s()
elif graph_choice == "Cycle réel : inefficacités de combustion et pompage":
    plot_cycle_inefficiencies()
elif graph_choice == "Cycle thermique avec blowdown":
    plot_ts_blowdown_cycle()
    plot_blowdown_cylinder_illustration()
elif graph_choice == "Turbo selection procedure":
    plot_turbocharger_selection_procedure()
elif graph_choice == "FMEP, specific power et downsizing":
    plot_fmep_specific_power()
elif graph_choice == "Vilebrequin : équilibrage et firing order":
    plot_crankshaft_balancing_and_firing()
else:
    plot_placeholder()