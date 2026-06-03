"""
Atelier Lilas — Serious game « Techniques Comptables » (mode équipe)
====================================================================
Parcours d'épreuves chronométré (~2 h) à jouer en équipe, en TD.
Chaque groupe travaille sur une ENTREPRISE DIFFÉRENTE (générée à partir
de son numéro de groupe) : les chiffres — et donc les restitutions orales —
diffèrent d'un groupe à l'autre.

Déploiement : Streamlit Community Cloud (comme GreenAlpha).
  requirements.txt :  streamlit
  Lancer en local  :  streamlit run app.py
"""

import streamlit as st
import time, random, threading

# =====================================================================
#  1. DONNÉES — génération d'une entreprise unique par numéro de groupe
# =====================================================================

ARTISANS = [
    ("Atelier Lilas",          "🕯️", "bougies",      "cire"),
    ("Savonnerie du Moulin",   "🧼", "savons",       "huiles"),
    ("Céramique Garance",      "🏺", "céramiques",   "argile"),
    ("Chocolaterie Praline",   "🍫", "chocolats",    "cacao"),
    ("Brasserie des Coteaux",  "🍺", "bières",       "malt"),
    ("Miellerie d'Azur",       "🍯", "miels",        "cire d'abeille"),
    ("Maroquinerie Tanin",     "👜", "sacs",         "cuir"),
    ("Torréfaction Mistral",   "☕", "cafés",        "café vert"),
    ("Confiturerie Sucrine",   "🍓", "confitures",   "fruits"),
    ("Papeterie Ramette",      "📒", "carnets",      "papier"),
    ("Cosmétiques Camélia",    "💄", "crèmes",       "actifs"),
    ("Verrerie Ondine",        "🥃", "verrerie",     "sable"),
    ("Fromagerie des Prés",    "🧀", "fromages",     "lait"),
    ("Distillerie Genêt",      "🌿", "spiritueux",   "plantes"),
    ("Bijouterie Filigrane",   "💍", "bijoux",       "métal"),
    ("Biscuiterie Sablé",      "🍪", "biscuits",     "farine"),
]

TVA = 0.20


def generate_company(group: int) -> dict:
    """Renvoie une entreprise complète et cohérente, déterministe pour un n° de groupe."""
    rng = random.Random(group * 7919 + 13)
    pick = rng.choice  # alias
    name, emoji, produit, matiere = ARTISANS[(group - 1) % len(ARTISANS)]
    if group > len(ARTISANS):
        name = f"{name} {group}"

    c = {"group": group, "name": name, "emoji": emoji, "produit": produit, "matiere": matiere}

    # --- Épreuve 1 : opérations courantes (TVA 20 %) ---
    c["achat_ht"] = pick([800, 900, 1000, 1200, 1500]) * 1.0
    c["vente_ht"] = pick([2000, 2400, 3000, 3600, 4000]) * 1.0
    c["tva_ded"] = round(c["achat_ht"] * TVA, 2)
    c["tva_coll"] = round(c["vente_ht"] * TVA, 2)
    c["tva_decaisser"] = round(c["tva_coll"] - c["tva_ded"], 2)

    # --- Épreuve 2 : travaux d'inventaire ---
    c["immo_valeur"] = pick([10000, 12000, 15000, 18000, 24000]) * 1.0
    c["immo_duree"] = pick([4, 5, 6, 8])
    c["amort"] = round(c["immo_valeur"] / c["immo_duree"], 2)
    creance_ht = pick([800, 1000, 1200, 1500]) * 1.0
    c["creance_ttc"] = round(creance_ht * (1 + TVA), 2)
    c["perte_taux"] = pick([0.30, 0.40, 0.50, 0.60])
    c["deprec"] = round(creance_ht * c["perte_taux"], 2)
    c["prime"] = pick([1200, 2400, 3600]) * 1.0           # payée le 1er octobre, 12 mois
    c["cca"] = round(c["prime"] * 9 / 12, 2)              # 9 mois reportés

    # --- Épreuve 3 : documents de synthèse ---
    c["produits"] = pick([40000, 45000, 50000, 60000]) * 1.0
    c["charges"] = c["produits"] - pick([2000, 3000, 4000, 5000])
    c["resultat"] = round(c["produits"] - c["charges"], 2)
    c["capital"] = pick([40000, 50000, 60000]) * 1.0
    c["dettes"] = pick([20000, 25000, 30000]) * 1.0
    c["total_passif"] = round(c["capital"] + c["dettes"] + c["resultat"], 2)
    c["actif"] = c["total_passif"]                        # équilibre garanti

    # --- Épreuve 4 : coût complet ---
    c["q"] = pick([300, 400, 500, 600])
    c["matieres"] = pick([2400, 3200, 4000, 4800]) * 1.0
    c["mod"] = pick([1500, 2000, 2500]) * 1.0
    c["heures_prod"] = pick([300, 400, 500, 600])
    c["uo_prod"] = pick([8, 10, 12, 15]) * 1.0
    c["ci_prod"] = round(c["uo_prod"] * c["heures_prod"], 2)
    c["uo_distrib"] = pick([3, 4, 5]) * 1.0
    c["ci_distrib"] = round(c["uo_distrib"] * c["q"], 2)
    c["cout_prod_unit"] = round((c["matieres"] + c["mod"] + c["ci_prod"]) / c["q"], 2)
    c["cout_revient_unit"] = round(c["cout_prod_unit"] + c["ci_distrib"] / c["q"], 2)
    c["pv_unit"] = round(c["cout_revient_unit"] * pick([1.15, 1.2, 1.25, 1.3]) + 0.5)
    c["resultat_analytique"] = round((c["pv_unit"] - c["cout_revient_unit"]) * c["q"], 2)

    # --- Épreuve 5 : seuil de rentabilité ---
    c["pv"] = pick([40, 50, 60]) * 1.0
    c["cvu"] = pick([20, 24, 30]) * 1.0
    if c["cvu"] >= c["pv"]:
        c["cvu"] = c["pv"] - 15
    c["cf"] = pick([6000, 8000, 10000, 12000]) * 1.0
    mcv = c["pv"] - c["cvu"]
    c["mcv"] = mcv
    c["sr_q"] = round(c["cf"] / mcv, 2)
    c["sr_v"] = round(c["cf"] / (mcv / c["pv"]), 2)

    # --- Épreuve 6 : imputation rationnelle ---
    c["act_normale"] = pick([1000, 1200, 1500])
    coef = pick([0.70, 0.80, 0.90])
    c["act_reelle"] = int(round(c["act_normale"] * coef))
    c["cf6"] = pick([8000, 10000, 12000]) * 1.0
    c["cvu6"] = pick([5, 6, 8]) * 1.0
    c["coef"] = round(c["act_reelle"] / c["act_normale"], 4)
    c["cf_imput"] = round(c["cf6"] * c["coef"], 2)
    c["mali"] = round(c["cf6"] - c["cf_imput"], 2)
    c["cout_ir_unit"] = round((c["cvu6"] * c["act_reelle"] + c["cf_imput"]) / c["act_reelle"], 2)

    # --- Épreuve 7 (BONUS) : ABC ---
    c["cout_appro"] = pick([3000, 4000, 5000]) * 1.0
    c["cout_lanc"] = pick([5000, 6000, 8000]) * 1.0
    c["A_cmd"], c["B_cmd"] = pick([(10, 30), (8, 32), (12, 28)])
    c["A_lot"], c["B_lot"] = pick([(5, 25), (4, 26), (6, 24)])
    c["nb_cmd_tot"] = c["A_cmd"] + c["B_cmd"]
    c["nb_lot_tot"] = c["A_lot"] + c["B_lot"]
    c["A_units"] = pick([800, 1000, 1200])
    c["B_units"] = pick([150, 200, 250])
    c["cout_cmd"] = round(c["cout_appro"] / c["nb_cmd_tot"], 2)
    c["cout_lot"] = round(c["cout_lanc"] / c["nb_lot_tot"], 2)
    c["abc_unit_A"] = round((c["A_cmd"] * c["cout_cmd"] + c["A_lot"] * c["cout_lot"]) / c["A_units"], 2)
    c["abc_unit_B"] = round((c["B_cmd"] * c["cout_cmd"] + c["B_lot"] * c["cout_lot"]) / c["B_units"], 2)
    return c


# =====================================================================
#  2. DÉFINITION DES ÉPREUVES (énoncés + champs + corrigé)
# =====================================================================

def epreuves(c: dict) -> list:
    e = lambda *a: a
    return [
        {  # 0
            "key": "e1", "titre": "Opérations courantes (TVA)", "pts": 16, "cible": 8, "bonus": False,
            "intro": f"""Au cours du mois, **{c['name']}** réalise :
- un **achat de {c['matiere']}** pour **{c['achat_ht']:.0f} € HT** ;
- une **vente de {c['produit']}** pour **{c['vente_ht']:.0f} € HT**.
TVA au taux de **20 %**.""",
            "champs": [
                ("TVA déductible (sur l'achat)", "tva_ded", c["tva_ded"], "€"),
                ("TVA collectée (sur la vente)", "tva_coll", c["tva_coll"], "€"),
                ("TVA à décaisser", "tva_decaisser", c["tva_decaisser"], "€"),
            ],
        },
        {  # 1
            "key": "e2", "titre": "Travaux d'inventaire", "pts": 18, "cible": 12, "bonus": False,
            "intro": f"""Au 31/12 :
- une **immobilisation de {c['immo_valeur']:.0f} €** amortie en **{c['immo_duree']} ans** (linéaire) ;
- une **créance client de {c['creance_ttc']:.0f} € TTC**, perte probable **{c['perte_taux']*100:.0f} % du HT** ;
- une **prime d'assurance de {c['prime']:.0f} €** payée le **1ᵉʳ octobre** pour 12 mois.""",
            "champs": [
                ("Dotation aux amortissements", "amort", c["amort"], "€"),
                ("Dotation à la dépréciation (créance)", "deprec", c["deprec"], "€"),
                ("Charge constatée d'avance", "cca", c["cca"], "€"),
            ],
        },
        {  # 2
            "key": "e3", "titre": "Documents de synthèse", "pts": 14, "cible": 7, "bonus": False,
            "intro": f"""La balance fait apparaître **{c['produits']:.0f} € de produits** et **{c['charges']:.0f} € de charges**.
Au bilan : **capital {c['capital']:.0f} €**, **dettes {c['dettes']:.0f} €**.""",
            "champs": [
                ("Résultat de l'exercice", "resultat", c["resultat"], "€"),
                ("Total du passif (capital + dettes + résultat)", "total_passif", c["total_passif"], "€"),
            ],
        },
        {  # 3
            "key": "e4", "titre": "Coût de revient (centres d'analyse)", "pts": 20, "cible": 14, "bonus": False,
            "intro": f"""Production du mois : **{c['q']} {c['produit']}**.
- Matières consommées : **{c['matieres']:.0f} €** · Main-d'œuvre directe : **{c['mod']:.0f} €**
- Centre Production : **{c['ci_prod']:.0f} €** pour **{c['heures_prod']} h machine**
- Centre Distribution : **{c['ci_distrib']:.0f} €** pour **{c['q']} unités vendues**
- Prix de vente unitaire : **{c['pv_unit']:.0f} €**""",
            "champs": [
                ("Coût de l'unité d'œuvre Production (€/h)", "uo_prod", c["uo_prod"], "€/h"),
                ("Coût de production unitaire", "cout_prod_unit", c["cout_prod_unit"], "€"),
                ("Coût de revient unitaire", "cout_revient_unit", c["cout_revient_unit"], "€"),
                ("Résultat analytique total", "resultat_analytique", c["resultat_analytique"], "€"),
            ],
        },
        {  # 4
            "key": "e5", "titre": "Seuil de rentabilité", "pts": 16, "cible": 8, "bonus": False,
            "intro": f"""Gamme phare : prix de vente **{c['pv']:.0f} €**, coût variable unitaire **{c['cvu']:.0f} €**,
charges fixes **{c['cf']:.0f} €**.""",
            "champs": [
                ("Seuil de rentabilité en quantité", "sr_q", c["sr_q"], "unités"),
                ("Seuil de rentabilité en valeur", "sr_v", c["sr_v"], "€"),
            ],
        },
        {  # 5
            "key": "e6", "titre": "Imputation rationnelle", "pts": 16, "cible": 10, "bonus": False,
            "intro": f"""Activité **normale = {c['act_normale']} unités**, activité **réelle = {c['act_reelle']} unités**.
Charges fixes **{c['cf6']:.0f} €**, charges variables **{c['cvu6']:.0f} € / unité**.""",
            "champs": [
                ("Coefficient d'imputation rationnelle", "coef", c["coef"], ""),
                ("Charges fixes imputées", "cf_imput", c["cf_imput"], "€"),
                ("Mali de sous-activité", "mali", c["mali"], "€"),
                ("Coût unitaire en imputation rationnelle", "cout_ir_unit", c["cout_ir_unit"], "€"),
            ],
        },
        {  # 6 — BONUS
            "key": "e7", "titre": "Coûts par activité — ABC", "pts": 15, "cible": 12, "bonus": True,
            "intro": f"""Deux activités indirectes :
- **Approvisionnement** : {c['cout_appro']:.0f} € pour **{c['nb_cmd_tot']} commandes**
- **Lancement** : {c['cout_lanc']:.0f} € pour **{c['nb_lot_tot']} lots**

| Produit | Unités | Commandes | Lots |
|---|--:|--:|--:|
| A (grande série) | {c['A_units']} | {c['A_cmd']} | {c['A_lot']} |
| B (petite série) | {c['B_units']} | {c['B_cmd']} | {c['B_lot']} |""",
            "champs": [
                ("Coût par commande", "cout_cmd", c["cout_cmd"], "€"),
                ("Coût par lot", "cout_lot", c["cout_lot"], "€"),
                ("Coût indirect unitaire A (ABC)", "abc_unit_A", c["abc_unit_A"], "€"),
                ("Coût indirect unitaire B (ABC)", "abc_unit_B", c["abc_unit_B"], "€"),
            ],
        },
    ]


def near(a, b) -> bool:
    """Tolérance : 3 % (ou 0,05) pour les petits nombres, 2 % au-delà."""
    try:
        a = float(a)
    except (TypeError, ValueError):
        return False
    if abs(b) <= 50:
        return abs(a - b) <= max(0.05, abs(b) * 0.03)
    return abs(a - b) <= abs(b) * 0.02


CORE_TOTAL = 100            # somme des points des 6 épreuves cœur
TARGET_MIN = 90             # objectif de temps (min) ; le reste des 2 h sert à l'oral


def grade_on_20(core_score: float) -> float:
    return round(core_score / CORE_TOTAL * 20, 2)


# ---- petite dose d'humour comptable ----
TAGLINES = {
    "e1": "La TVA, c'est pas de la tarte… mais presque.",
    "e2": "L'heure de l'inventaire a sonné — amortis le choc.",
    "e3": "Au bilan, faut que ça colle des deux côtés (sinon, bilan… de santé).",
    "e4": "Le coût de revient revient vite cher si on s'emmêle les centres.",
    "e5": "Franchis le seuil et passe (enfin) dans le vert.",
    "e6": "On impute, on ne dispute pas.",
    "e7": "L'ABC du coût : simple comme bonjour, cher comme un lot.",
}

QUIPS_FULL = [
    "Carton plein ! Des comptes équilibrés comme un funambule. 🎯",
    "Bilan béton. La cour des grands t'attend. 🏆",
    "Les doigts dans le grand-livre. Du grand art. ✨",
    "Sans faute — le fisc t'enverrait des fleurs. 🌸",
    "Tu gères ça comme un·e chef·fe… comptable. 👑",
]
QUIPS_PART = [
    "Pas mal, mais ça frôle le redressement… 😬",
    "Y'a comme un petit trou dans la caisse — recompte. 🔍",
    "Presque ! La calculette a dû filer en pause-café. ☕",
    "L'équilibre est un art ; là, t'as un peu vacillé. ⚖️",
]
QUIPS_ZERO = [
    "Houston, on a un déséquilibre. 🚨",
    "Là, c'est le grand écart… comptable. 🤸",
    "On efface tout et on rouvre le journal ! 📒",
]
PASSER_QUIP = "Tu sèches ? Le jury appréciera moyennement, mais on avance. 🏃"


def pick_quip(team_id, key, good, tot):
    rng = random.Random(f"{team_id}-{key}-{good}")
    if good == tot:
        return rng.choice(QUIPS_FULL)
    if good == 0:
        return rng.choice(QUIPS_ZERO)
    return rng.choice(QUIPS_PART)


# =====================================================================
#  3. CLASSEMENT PARTAGÉ (entre toutes les équipes de l'appli)
# =====================================================================

@st.cache_resource
def shared_board():
    return {"teams": {}, "lock": threading.Lock()}


def board_update(team_id, **fields):
    b = shared_board()
    with b["lock"]:
        b["teams"].setdefault(team_id, {})
        b["teams"][team_id].update(fields)


def board_snapshot():
    b = shared_board()
    with b["lock"]:
        return [dict(v) for v in b["teams"].values()]


# =====================================================================
#  4. INTERFACE
# =====================================================================

CSS = """
<style>
:root{--vf:#65508D;--vm:#8E7CC3;--rf:#B56F89;--vb:#F7F4FC;--rb:#FDF7FA;}
.stApp{background:linear-gradient(180deg,#FBF9FE 0%,#FDF7FA 100%);}
h1,h2,h3{color:#4A2C5A;font-family:Georgia,serif;}
.badge{display:inline-block;background:var(--vf);color:#fff;border-radius:6px;
  padding:2px 10px;font-size:.8rem;font-weight:700;margin-right:6px;}
.badge.rose{background:var(--rf);}
.card{background:#fff;border-radius:14px;padding:18px 20px;border:1px solid #EDE6F8;
  box-shadow:0 8px 24px rgba(101,80,141,.08);}
.stButton>button{background:var(--vf);color:#fff;border:none;border-radius:10px;
  padding:.5rem 1.1rem;font-weight:700;}
.stButton>button:hover{background:#523F73;color:#fff;}
.lead{color:#6b6577;}
</style>
"""


def fmt_time(sec: float) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60:02d}:{sec % 60:02d}"


def render_timer():
    ss = st.session_state
    if not ss.get("started_at"):
        return
    remaining = TARGET_MIN * 60 - (time.time() - ss["started_at"])
    label = "Temps restant (objectif)" if remaining >= 0 else "Temps dépassé"
    st.metric(label, fmt_time(abs(remaining)),
              delta=None if remaining >= 0 else "objectif atteint", delta_color="inverse")


def render_board():
    snap = board_snapshot()
    snap = [t for t in snap if t.get("name")]
    snap.sort(key=lambda t: (-(t.get("total", 0)), t.get("time_used", 1e9)))
    st.markdown("#### 🏆 Grand-livre des champions")
    if not snap:
        st.caption("Aucune équipe pour l'instant.")
        return
    for i, t in enumerate(snap[:15], 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
        fin = "✅" if t.get("done") else "⏳"
        st.markdown(
            f"{medal} **{t['name']}** — {t.get('total',0):.0f} pts {fin}  \n"
            f"<span class='lead' style='font-size:.8rem'>{t.get('company','')} · "
            f"{fmt_time(t.get('time_used',0)) if t.get('done') else 'en cours'}</span>",
            unsafe_allow_html=True)


# wrap en fragments auto-rafraîchis si dispo (Streamlit >= 1.33)
if hasattr(st, "fragment"):
    render_timer = st.fragment(run_every=1)(render_timer)
    render_board = st.fragment(run_every=4)(render_board)


def screen_setup():
    st.markdown("## 🕯️ Atelier Lilas — le défi comptable")
    st.markdown(
        "Sortez les calculettes : il est temps de **faire vos comptes** (et bonne impression). "
        "Vous allez **piloter une entreprise artisanale** à travers une série d'épreuves chronométrées. "
        "⏱️ *Le temps, c'est de l'argent* : visez la justesse **et** la vitesse. "
        "Chaque équipe a **sa propre entreprise** — pas de copie possible, vos chiffres sont uniques.")
    with st.form("setup"):
        name = st.text_input("Nom de votre équipe", max_chars=40, placeholder="Les Experts-Comptables")
        group = st.number_input("Numéro de groupe (donné par l'enseignant·e)",
                                min_value=1, max_value=40, step=1, value=1)
        ok = st.form_submit_button("🚀 Commencer le parcours")
    if ok:
        if not name.strip():
            st.error("Indiquez d'abord un nom d'équipe.")
            return
        c = generate_company(int(group))
        ss = st.session_state
        ss.team_id = f"g{int(group)}-{name.strip()}"
        ss.team_name = name.strip()
        ss.company = c
        ss.idx = 0
        ss.scores = {}
        ss.locked = {}
        ss.started_at = time.time()
        ss.epr_shown_at = time.time()
        ss.done = False
        board_update(ss.team_id, name=ss.team_name,
                     company=f"{c['emoji']} {c['name']}", total=0, done=False, time_used=0)
        st.rerun()
    st.info("L'enseignant·e attribue un **numéro de groupe différent à chaque équipe** : "
            "deux équipes n'ont jamais la même entreprise.")


def screen_play():
    ss = st.session_state
    c = ss.company
    eps = epreuves(c)
    epr = eps[ss.idx]

    st.markdown(f"### {c['emoji']} {c['name']} — épreuve {ss.idx + 1}/{len(eps)}")
    st.progress(ss.idx / len(eps))
    badge = "<span class='badge rose'>MISSION BONUS</span>" if epr["bonus"] else "<span class='badge'>ÉPREUVE</span>"
    st.markdown(f"{badge} **{epr['titre']}** · {epr['pts']} pts", unsafe_allow_html=True)
    st.caption("💬 " + TAGLINES.get(epr["key"], ""))

    with st.container():
        st.markdown(f"<div class='card'>{epr['intro']}</div>", unsafe_allow_html=True)

    st.write("")
    locked = ss.locked.get(epr["key"], False)

    if not locked:
        cols = st.columns(2)
        answers = {}
        for j, (label, key, exp, unit) in enumerate(epr["champs"]):
            with cols[j % 2]:
                answers[key] = st.number_input(f"{label} ({unit})" if unit else label,
                                               key=f"{epr['key']}_{key}", step=1.0)
        c1, c2, _ = st.columns([1, 1, 2])
        if c1.button("✅ Valider l'épreuve", use_container_width=True):
            good = sum(1 for (_, key, exp, _) in epr["champs"] if near(answers[key], exp))
            tot = len(epr["champs"])
            base = round(epr["pts"] * good / tot)
            ss.scores[epr["key"]] = {"pts": base, "good": good, "tot": tot, "bonus": epr["bonus"],
                                     "entered": {k: answers[k] for (_, k, _, _) in epr["champs"]}}
            ss.locked[epr["key"]] = True
            push_total()
            if good == tot:
                st.balloons()
            st.rerun()
        if c2.button("🤷 Passer (0 pt)", use_container_width=True):
            ss.scores[epr["key"]] = {"pts": 0, "good": 0, "tot": len(epr["champs"]),
                                     "bonus": epr["bonus"], "entered": {}}
            ss.locked[epr["key"]] = True
            push_total()
            st.toast(PASSER_QUIP)
            advance(eps)
            st.rerun()
    else:
        sc = ss.scores[epr["key"]]
        quip = pick_quip(ss.team_id, epr["key"], sc["good"], sc["tot"])
        line = f"**{sc['good']}/{sc['tot']}** bonnes réponses · **+{sc['pts']} pts** — {quip}"
        (st.success if sc["good"] == sc["tot"] else st.warning if sc["good"] else st.error)(line)
        # récap : ta réponse vs corrigé
        rows = "".join(
            f"<tr><td>{label}</td>"
            f"<td style='text-align:right'>{_g(sc['entered'].get(key))}</td>"
            f"<td style='text-align:right'><b>{exp:g}</b> {unit}</td>"
            f"<td style='text-align:center'>{'✅' if near(sc['entered'].get(key), exp) else '❌'}</td></tr>"
            for (label, key, exp, unit) in epr["champs"])
        st.markdown(
            "<div class='card'><table style='width:100%'>"
            "<tr style='color:#65508D;font-weight:700'><td>Indicateur</td>"
            "<td style='text-align:right'>Ta réponse</td><td style='text-align:right'>Corrigé</td>"
            "<td style='text-align:center'>✓</td></tr>" + rows + "</table></div>",
            unsafe_allow_html=True)
        nxt = "🏁 Clôturer l'exercice" if ss.idx == len(eps) - 1 else "➡️ Épreuve suivante"
        if st.button(nxt, use_container_width=True):
            advance(eps)
            st.rerun()


def _g(v):
    """Affiche proprement une valeur saisie (ou — si vide)."""
    if v is None:
        return "—"
    try:
        return f"{float(v):g}"
    except (TypeError, ValueError):
        return str(v)


def advance(eps):
    ss = st.session_state
    if ss.idx == len(eps) - 1:
        finish()
    else:
        ss.idx += 1
        ss.epr_shown_at = time.time()


def core_and_bonus():
    ss = st.session_state
    core = sum(s["pts"] for k, s in ss.scores.items() if not s["bonus"])
    abc_bonus = sum(s["pts"] for k, s in ss.scores.items() if s["bonus"])
    return core, abc_bonus


def push_total():
    ss = st.session_state
    core, abc_bonus = core_and_bonus()
    board_update(ss.team_id, total=core + abc_bonus,
                 time_used=int(time.time() - ss.started_at))


def finish():
    ss = st.session_state
    ss.done = True
    ss.time_used = int(time.time() - ss.started_at)
    core, abc_bonus = core_and_bonus()
    speed = 0
    if core >= 60 and ss.time_used <= TARGET_MIN * 60:
        speed = round(10 * (TARGET_MIN * 60 - ss.time_used) / (TARGET_MIN * 60))
        speed = max(0, min(10, speed))
    ss.speed_bonus = speed
    board_update(ss.team_id, total=core + abc_bonus + speed,
                 done=True, time_used=ss.time_used)


def screen_done():
    ss = st.session_state
    c = ss.company
    core, abc_bonus = core_and_bonus()
    total = core + abc_bonus + ss.get("speed_bonus", 0)
    if not ss.get("celebrated"):
        st.balloons()
        ss.celebrated = True
    st.markdown(f"## 🎉 Clôture de l'exercice — {c['emoji']} {c['name']}")
    m = st.columns(4)
    m[0].metric("Score cœur", f"{core}/100")
    m[1].metric("Bonus ABC", f"+{abc_bonus}")
    m[2].metric("Bonus rapidité", f"+{ss.get('speed_bonus',0)}")
    m[3].metric("Note /20", f"{grade_on_20(core):.1f}")
    st.caption(f"Temps utilisé : {fmt_time(ss.get('time_used',0))} · Total compétition : **{total} pts**")

    st.markdown("### 🪪 Fiche entreprise — support pour l'oral")
    st.markdown(
        "Voici les **chiffres clés de votre entreprise** (uniques à votre groupe). "
        "Servez-vous-en pour présenter votre atelier au jury.")
    fiche = f"""
<div class='card'>
<b>{c['emoji']} {c['name']}</b> — atelier de {c['produit']} (matière : {c['matiere']})<br><br>
<b>Activité &amp; résultat</b> : produits {c['produits']:.0f} € · charges {c['charges']:.0f} € →
résultat <b>{c['resultat']:.0f} €</b><br>
<b>Coûts</b> : coût de revient unitaire <b>{c['cout_revient_unit']:.2f} €</b> ·
prix de vente {c['pv_unit']:.0f} € · résultat analytique {c['resultat_analytique']:.0f} €<br>
<b>Seuil de rentabilité</b> : <b>{c['sr_q']:.0f} unités</b> ({c['sr_v']:.0f} €)<br>
<b>Imputation rationnelle</b> : coefficient {c['coef']:.2f} · mali de sous-activité {c['mali']:.0f} €<br>
<b>ABC</b> : coût indirect unitaire A {c['abc_unit_A']:.2f} € vs B {c['abc_unit_B']:.2f} €
(le petit produit coûte plus cher : subventionnement croisé)
</div>
"""
    st.markdown(fiche, unsafe_allow_html=True)
    st.markdown(
        "**Pistes pour l'oral :** Pourquoi votre coût de revient est-il à ce niveau ? "
        "Combien d'unités faut-il vendre pour être rentable ? Qu'a révélé l'ABC sur vos deux produits ?")
    st.info("💡 Faites une capture de cette page : c'est votre fiche de présentation.")


def main():
    st.set_page_config(page_title="Atelier Lilas — défi comptable", page_icon="🕯️", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    ss = st.session_state

    with st.sidebar:
        if ss.get("started_at") and not ss.get("done"):
            render_timer()
        render_board()
        with st.expander("⚙️ Enseignant·e"):
            code = st.text_input("Code", type="password")
            if st.button("Réinitialiser le classement"):
                if code == "prof":
                    shared_board()["teams"].clear()
                    st.success("Classement réinitialisé.")
                else:
                    st.error("Code incorrect.")

    if not ss.get("team_id"):
        screen_setup()
    elif not ss.get("done"):
        screen_play()
    else:
        screen_done()


if __name__ == "__main__":
    main()
