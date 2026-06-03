"""
Atelier Lilas — serious game « Techniques Comptables » (mode équipe, narratif)
=============================================================================
Une histoire chiffrée et COHÉRENTE : à partir des mêmes faits fondateurs,
chaque chapitre (journal → inventaire → états → coûts → seuil → imputation
rationnelle → ABC) découle des MÊMES données. Fil rouge : la banquière
Mme Ducrédit instruit le prêt de l'atelier. Une décision stratégique modifie
le résultat, puis un verdict final clôt l'histoire.

Chaque GROUPE a une entreprise différente (n° de groupe) → oraux tous différents.
Déploiement : Streamlit Community Cloud.  requirements.txt : streamlit
"""

import streamlit as st
import time, random, threading

TVA = 0.20
CORE_TOTAL = 100
TARGET_MIN = 90

ARTISANS = [
    ("Atelier Lilas", "🕯️", "bougies", "cire"),
    ("Savonnerie du Moulin", "🧼", "savons", "huiles"),
    ("Céramique Garance", "🏺", "céramiques", "argile"),
    ("Chocolaterie Praline", "🍫", "chocolats", "cacao"),
    ("Brasserie des Coteaux", "🍺", "bières", "malt"),
    ("Miellerie d'Azur", "🍯", "miels", "cire d'abeille"),
    ("Maroquinerie Tanin", "👜", "sacs", "cuir"),
    ("Torréfaction Mistral", "☕", "cafés", "café vert"),
    ("Confiturerie Sucrine", "🍓", "confitures", "fruits"),
    ("Papeterie Ramette", "📒", "carnets", "papier"),
    ("Cosmétiques Camélia", "💄", "crèmes", "actifs"),
    ("Verrerie Ondine", "🥃", "verrerie", "sable"),
    ("Fromagerie des Prés", "🧀", "fromages", "lait"),
    ("Distillerie Genêt", "🌿", "spiritueux", "plantes"),
    ("Bijouterie Filigrane", "💍", "bijoux", "métal"),
    ("Biscuiterie Sablé", "🍪", "biscuits", "farine"),
]

MACHINES = [(10000, 5), (12000, 4), (12000, 6), (15000, 5), (18000, 6),
            (24000, 8), (24000, 6), (16000, 8), (20000, 5)]


# =====================================================================
#  1. UN SEUL JEU DE DONNÉES COHÉRENT PAR ENTREPRISE
# =====================================================================

def build_company(group: int) -> dict:
    rng = random.Random(group * 7919 + 13)
    pick = rng.choice
    name, emoji, produit, matiere = ARTISANS[(group - 1) % len(ARTISANS)]
    if group > len(ARTISANS):
        name = f"{name} {group}"
    c = {"group": group, "name": name, "emoji": emoji, "produit": produit, "matiere": matiere}

    # --- Faits fondateurs (la SEULE source de vérité) ---
    c["q_normale"] = pick([800, 1000, 1200])
    c["coef"] = pick([0.70, 0.80, 0.90])
    c["q"] = int(round(c["coef"] * c["q_normale"]))          # production = ventes
    c["pv"] = float(pick([40, 50, 60, 80]))
    c["m_unit"] = float(pick([8, 10, 12, 15]))
    c["mod_unit"] = float(pick([5, 6, 8, 10]))
    c["distrib_unit"] = float(pick([2, 3, 4, 5]))
    c["cvu"] = c["m_unit"] + c["mod_unit"] + c["distrib_unit"]
    c["vmachine"], c["duree"] = pick(MACHINES)
    c["amort"] = round(c["vmachine"] / c["duree"], 2)
    c["atelier_fixe"] = float(pick([4000, 6000, 8000, 10000]))
    c["cf"] = round(c["amort"] + c["atelier_fixe"], 2)
    c["heures"] = pick([400, 500, 600, 800])
    c["creance_ht"] = float(pick([800, 1000, 1200, 1500]))
    c["creance_ttc"] = round(c["creance_ht"] * (1 + TVA), 2)
    c["perte"] = pick([0.30, 0.40, 0.50])
    c["deprec"] = round(c["creance_ht"] * c["perte"], 2)
    c["capital"] = float(pick([40000, 60000, 80000]))
    c["emprunt"] = float(pick([20000, 30000]))

    # --- TOUT EST DÉRIVÉ ---
    c["ca_ht"] = round(c["pv"] * c["q"], 2)
    c["matieres_tot"] = round(c["m_unit"] * c["q"], 2)
    c["mod_tot"] = round(c["mod_unit"] * c["q"], 2)
    c["ci_prod"] = c["cf"]
    c["ci_distrib"] = round(c["distrib_unit"] * c["q"], 2)

    c["tva_ded"] = round((c["matieres_tot"] + c["vmachine"]) * TVA, 2)
    c["tva_coll"] = round(c["ca_ht"] * TVA, 2)
    c["tva_decaisser"] = round(c["tva_coll"] - c["tva_ded"], 2)

    c["vnc"] = round(c["vmachine"] - c["amort"], 2)

    c["uo_prod"] = round(c["ci_prod"] / c["heures"], 4)
    c["cout_prod_unit"] = round((c["matieres_tot"] + c["mod_tot"] + c["ci_prod"]) / c["q"], 2)
    c["cout_revient_unit"] = round(c["cout_prod_unit"] + c["ci_distrib"] / c["q"], 2)
    c["mcv"] = round(c["pv"] - c["cvu"], 2)
    c["resultat_expl"] = round(c["mcv"] * c["q"] - c["cf"], 2)
    c["resultat_exercice"] = round(c["resultat_expl"] - c["deprec"], 2)
    c["total_passif"] = round(c["capital"] + c["emprunt"] + c["resultat_exercice"], 2)

    c["sr_q"] = round(c["cf"] / c["mcv"], 2)
    c["sr_v"] = round(c["sr_q"] * c["pv"], 2)
    c["marge_secu"] = round(c["q"] - c["sr_q"], 2)

    c["cf_imput"] = round(c["cf"] * c["coef"], 2)
    c["mali"] = round(c["cf"] - c["cf_imput"], 2)
    c["cout_ir_unit"] = round((c["cvu"] * c["q"] + c["cf_imput"]) / c["q"], 2)

    c["cout_appro"] = round(c["cf"] * 0.4, 2)
    c["cout_lanc"] = round(c["cf"] - c["cout_appro"], 2)
    c["A_cmd"], c["B_cmd"] = pick([(10, 30), (8, 32), (12, 28)])
    c["A_lot"], c["B_lot"] = pick([(5, 25), (4, 26), (6, 24)])
    c["nb_cmd"] = c["A_cmd"] + c["B_cmd"]
    c["nb_lot"] = c["A_lot"] + c["B_lot"]
    c["A_units"] = c["q"]
    c["B_units"] = pick([150, 200, 250])
    c["cout_cmd"] = round(c["cout_appro"] / c["nb_cmd"], 2)
    c["cout_lot"] = round(c["cout_lanc"] / c["nb_lot"], 2)
    c["abc_A"] = round((c["A_cmd"] * c["cout_cmd"] + c["A_lot"] * c["cout_lot"]) / c["A_units"], 2)
    c["abc_B"] = round((c["B_cmd"] * c["cout_cmd"] + c["B_lot"] * c["cout_lot"]) / c["B_units"], 2)
    return c


# =====================================================================
#  2. CHAPITRES (narration + énoncés DÉRIVÉS + corrigé)
# =====================================================================

def chapters(c: dict) -> list:
    p, m = c["produit"], c["matiere"]
    return [
        {"type": "epreuve", "key": "e1", "pts": 16, "bonus": False,
         "titre": "Le journal de l'exercice",
         "scene": f"Jour 1. La banquière **Mme Ducrédit** s'installe : « Montrez-moi vos comptes, "
                  f"on parlera du prêt après. » Vous reprenez l'atelier **{c['name']}**.",
         "tag": "La TVA, c'est pas de la tarte… mais presque.",
         "intro": f"""Sur l'exercice, **{c['name']}** a :
- **acheté** des {m} pour **{c['matieres_tot']:.0f} € HT** et **une machine** pour **{c['vmachine']:.0f} € HT** ;
- **vendu** ses {p} pour **{c['ca_ht']:.0f} € HT** (chiffre d'affaires).
TVA à **20 %**.""",
         "champs": [("TVA déductible (achats + machine)", "tva_ded", c["tva_ded"], "€"),
                    ("TVA collectée (ventes)", "tva_coll", c["tva_coll"], "€"),
                    ("TVA à décaisser", "tva_decaisser", c["tva_decaisser"], "€")]},

        {"type": "epreuve", "key": "e2", "pts": 18, "bonus": False,
         "titre": "L'heure de l'inventaire",
         "scene": "Clôture de l'exercice. Deux mauvaises nouvelles : un client tarde à payer, "
                  "et la machine a pris un an dans les engrenages.",
         "tag": "L'inventaire a sonné — amortis le choc.",
         "intro": f"""Au 31/12 :
- la **machine ({c['vmachine']:.0f} €)** s'amortit en **{c['duree']} ans** (linéaire) ;
- une **créance client de {c['creance_ttc']:.0f} € TTC** ({c['creance_ht']:.0f} € HT), perte probable **{c['perte']*100:.0f} %**.""",
         "champs": [("Dotation aux amortissements", "amort", c["amort"], "€"),
                    ("Dotation à la dépréciation", "deprec", c["deprec"], "€"),
                    ("Valeur nette comptable de la machine", "vnc", c["vnc"], "€")]},

        {"type": "epreuve", "key": "e3", "pts": 14, "bonus": False,
         "titre": "Les documents de synthèse",
         "scene": "Mme Ducrédit chausse ses lunettes : « Alors, ce **résultat** ? »",
         "tag": "Au bilan, ça doit coller des deux côtés.",
         "intro": f"""Tout vient des chapitres précédents :
- **Produits** = CA = **{c['ca_ht']:.0f} €**
- **Charges** = matières {c['matieres_tot']:.0f} + MOD {c['mod_tot']:.0f} + charges fixes {c['cf']:.0f}
  + distribution {c['ci_distrib']:.0f} + dépréciation {c['deprec']:.0f}
- Bilan : **capital {c['capital']:.0f} €**, **emprunt {c['emprunt']:.0f} €**""",
         "champs": [("Résultat d'exploitation (avant dépréciation)", "resultat_expl", c["resultat_expl"], "€"),
                    ("Résultat de l'exercice", "resultat_exercice", c["resultat_exercice"], "€"),
                    ("Total du passif (capital + emprunt + résultat)", "total_passif", c["total_passif"], "€")]},

        {"type": "epreuve", "key": "e4", "pts": 22, "bonus": False,
         "titre": "Le coût de revient",
         "scene": f"« Mais combien vous coûte *vraiment* un·e {p} ? » — Mme Ducrédit veut du concret.",
         "tag": "Le coût de revient revient cher si on s'emmêle les centres.",
         "intro": f"""Production = ventes = **{c['q']} {p}**.
- Directes : matières **{c['matieres_tot']:.0f} €**, main-d'œuvre **{c['mod_tot']:.0f} €**
- Centre Production (indirect) : **{c['ci_prod']:.0f} €** pour **{c['heures']} h machine**
- Centre Distribution (indirect) : **{c['ci_distrib']:.0f} €** pour **{c['q']} unités**
- Prix de vente : **{c['pv']:.0f} €**""",
         "champs": [("Coût de l'UO Production (€/h)", "uo_prod", c["uo_prod"], "€/h"),
                    ("Coût de production unitaire", "cout_prod_unit", c["cout_prod_unit"], "€"),
                    ("Coût de revient unitaire", "cout_revient_unit", c["cout_revient_unit"], "€"),
                    ("Résultat analytique total", "resultat_expl", c["resultat_expl"], "€")]},

        {"type": "epreuve", "key": "e5", "pts": 14, "bonus": False,
         "titre": "Le seuil de rentabilité",
         "scene": f"« À partir de combien de {p} vendus arrêtez-vous de perdre de l'argent ? » "
                  "La question qui fâche.",
         "tag": "Franchis le seuil et passe (enfin) dans le vert.",
         "intro": f"""Prix de vente **{c['pv']:.0f} €**, coût variable unitaire **{c['cvu']:.0f} €**,
charges fixes **{c['cf']:.0f} €** (les mêmes qu'au chapitre 4).""",
         "champs": [("Seuil de rentabilité en quantité", "sr_q", c["sr_q"], "unités"),
                    ("Seuil de rentabilité en valeur", "sr_v", c["sr_v"], "€")]},

        {"type": "epreuve", "key": "e6", "pts": 16, "bonus": False,
         "titre": "L'imputation rationnelle",
         "scene": f"Détail qui tue : l'atelier tourne en sous-régime "
                  f"(**{c['q']}** produits pour une capacité de **{c['q_normale']}**). "
                  "Une partie des coûts fixes part en fumée.",
         "tag": "On impute, on ne dispute pas.",
         "intro": f"""Activité **normale = {c['q_normale']} unités**, **réelle = {c['q']} unités**.
Charges fixes **{c['cf']:.0f} €**, coût variable **{c['cvu']:.0f} € / unité**.""",
         "champs": [("Coefficient d'imputation rationnelle", "coef", c["coef"], ""),
                    ("Charges fixes imputées", "cf_imput", c["cf_imput"], "€"),
                    ("Mali de sous-activité", "mali", c["mali"], "€"),
                    ("Coût unitaire en imputation rationnelle", "cout_ir_unit", c["cout_ir_unit"], "€")]},

        {"type": "decision", "key": "dec", "titre": "La stratégie de l'an prochain",
         "scene": "Mme Ducrédit pose son stylo : « Bien. Et maintenant, quelle **stratégie** "
                  "pour rembourser ce prêt ? » Tout le groupe en décide — ça pèsera sur le verdict."},

        {"type": "epreuve", "key": "e7", "pts": 15, "bonus": True,
         "titre": "Mission bonus — la méthode ABC",
         "scene": "Pour aller plus loin, vous imaginez lancer une **petite série B** à côté de "
                  "votre gamme phare A. L'ABC va révéler qui coûte vraiment cher.",
         "tag": "L'ABC du coût : simple comme bonjour, cher comme un lot.",
         "intro": f"""Charges indirectes ventilées en 2 activités :
- **Approvisionnement** : {c['cout_appro']:.0f} € pour **{c['nb_cmd']} commandes**
- **Lancement** : {c['cout_lanc']:.0f} € pour **{c['nb_lot']} lots**

| Produit | Unités | Commandes | Lots |
|---|--:|--:|--:|
| A (grande série) | {c['A_units']} | {c['A_cmd']} | {c['A_lot']} |
| B (petite série) | {c['B_units']} | {c['B_cmd']} | {c['B_lot']} |""",
         "champs": [("Coût par commande", "cout_cmd", c["cout_cmd"], "€"),
                    ("Coût par lot", "cout_lot", c["cout_lot"], "€"),
                    ("Coût indirect unitaire A (ABC)", "abc_A", c["abc_A"], "€"),
                    ("Coût indirect unitaire B (ABC)", "abc_B", c["abc_B"], "€")]},

        {"type": "verdict", "key": "fin", "titre": "Le verdict de Mme Ducrédit",
         "scene": "Mme Ducrédit referme le dossier, lève les yeux…"},
    ]


DECISIONS = [
    ("Monter en gamme", 1.10, 0.90, "Premium : prix +10 %, mais volume −10 %."),
    ("Jouer le volume", 0.95, 1.15, "Prix cassé : −5 %, mais +15 % de ventes (capacité max)."),
    ("Statu quo", 1.00, 1.00, "On ne change rien — prudence."),
]


def scenario_result(c, f_pv, f_q):
    pv = c["pv"] * f_pv
    q = min(int(round(c["q"] * f_q)), c["q_normale"])
    res = round((pv - c["cvu"]) * q - c["cf"], 2)
    return pv, q, res


def near(a, b) -> bool:
    try:
        a = float(a)
    except (TypeError, ValueError):
        return False
    if abs(b) <= 50:
        return abs(a - b) <= max(0.05, abs(b) * 0.03)
    return abs(a - b) <= abs(b) * 0.02


def grade_on_20(core): return round(core / CORE_TOTAL * 20, 2)


QUIPS_FULL = ["Carton plein ! Des comptes équilibrés comme un funambule. 🎯",
              "Bilan béton. La cour des grands t'attend. 🏆",
              "Les doigts dans le grand-livre. Du grand art. ✨",
              "Sans faute — le fisc t'enverrait des fleurs. 🌸"]
QUIPS_PART = ["Pas mal, mais ça frôle le redressement… 😬",
              "Y'a comme un petit trou dans la caisse — recompte. 🔍",
              "Presque ! La calculette a filé en pause-café. ☕"]
QUIPS_ZERO = ["Houston, on a un déséquilibre. 🚨",
              "Là, c'est le grand écart… comptable. 🤸",
              "On efface tout et on rouvre le journal ! 📒"]
PASSER_QUIP = "Tu sèches ? Le jury appréciera moyennement, mais on avance. 🏃"


def pick_quip(team_id, key, good, tot):
    rng = random.Random(f"{team_id}-{key}-{good}")
    return rng.choice(QUIPS_FULL if good == tot else QUIPS_ZERO if good == 0 else QUIPS_PART)


# =====================================================================
#  3. CLASSEMENT PARTAGÉ
# =====================================================================

@st.cache_resource
def shared_board():
    return {"teams": {}, "lock": threading.Lock()}


def board_update(tid, **f):
    b = shared_board()
    with b["lock"]:
        b["teams"].setdefault(tid, {}).update(f)


def board_snapshot():
    b = shared_board()
    with b["lock"]:
        return [dict(v) for v in b["teams"].values()]


# =====================================================================
#  4. INTERFACE
# =====================================================================

CSS = """
<style>
.stApp{background:linear-gradient(180deg,#FBF9FE 0%,#FDF7FA 100%);}
h1,h2,h3{color:#4A2C5A;font-family:Georgia,serif;}
.badge{display:inline-block;background:#65508D;color:#fff;border-radius:6px;
  padding:2px 10px;font-size:.8rem;font-weight:700;margin-right:6px;}
.badge.rose{background:#B56F89;}
.scene{background:#F3EEFB;border-left:4px solid #8E7CC3;border-radius:10px;
  padding:12px 16px;font-style:italic;color:#4A2C5A;margin:6px 0 14px;}
.card{background:#fff;border-radius:14px;padding:16px 18px;border:1px solid #EDE6F8;
  box-shadow:0 8px 24px rgba(101,80,141,.08);}
.stButton>button{background:#65508D;color:#fff;border:none;border-radius:10px;
  padding:.5rem 1.1rem;font-weight:700;}
.stButton>button:hover{background:#523F73;color:#fff;}
.lead{color:#6b6577;}
</style>
"""


def fmt_time(s):
    s = max(0, int(s))
    return f"{s//60:02d}:{s%60:02d}"


def _g(v):
    if v is None:
        return "—"
    try:
        return f"{float(v):g}"
    except (TypeError, ValueError):
        return str(v)


def render_timer():
    ss = st.session_state
    if not ss.get("started_at"):
        return
    rem = TARGET_MIN * 60 - (time.time() - ss["started_at"])
    st.metric("⏳ Temps restant" if rem >= 0 else "⏳ Temps dépassé", fmt_time(abs(rem)))


def render_board():
    snap = [t for t in board_snapshot() if t.get("name")]
    snap.sort(key=lambda t: (-(t.get("total", 0)), t.get("time_used", 1e9)))
    st.markdown("#### 🏆 Grand-livre des champions")
    if not snap:
        st.caption("Aucune équipe pour l'instant.")
        return
    for i, t in enumerate(snap[:15], 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
        fin = "✅" if t.get("done") else "⏳"
        st.markdown(f"{medal} **{t['name']}** — {t.get('total',0):.0f} pts {fin}  \n"
                    f"<span class='lead' style='font-size:.8rem'>{t.get('company','')}</span>",
                    unsafe_allow_html=True)


if hasattr(st, "fragment"):
    render_timer = st.fragment(run_every=1)(render_timer)
    render_board = st.fragment(run_every=4)(render_board)


def core_and_bonus():
    ss = st.session_state
    core = sum(s["pts"] for k, s in ss.scores.items() if not s["bonus"])
    bonus = sum(s["pts"] for k, s in ss.scores.items() if s["bonus"])
    return core, bonus


def push_total():
    ss = st.session_state
    core, bonus = core_and_bonus()
    board_update(ss.team_id, total=core + bonus, time_used=int(time.time() - ss.started_at))


def advance(chs):
    ss = st.session_state
    ss.idx = min(ss.idx + 1, len(chs) - 1)
    ss.epr_shown_at = time.time()


def screen_setup():
    st.markdown("## 🕯️ Atelier Lilas — le défi comptable")
    st.markdown("Vous reprenez un atelier artisanal et devez convaincre la banque. "
                "Une **histoire chiffrée** en plusieurs chapitres : chaque calcul découle du précédent. "
                "⏱️ *Le temps, c'est de l'argent.* Chaque équipe a **sa propre entreprise** — pas de copie possible.")
    with st.form("setup"):
        name = st.text_input("Nom de votre équipe", max_chars=40, placeholder="Les Experts-Comptables")
        group = st.number_input("Numéro de groupe (donné par l'enseignant·e)", 1, 40, 1)
        ok = st.form_submit_button("🚀 Ouvrir le dossier")
    if ok:
        if not name.strip():
            st.error("Indiquez un nom d'équipe.")
            return
        c = build_company(int(group))
        ss = st.session_state
        ss.team_id = f"g{int(group)}-{name.strip()}"
        ss.team_name = name.strip()
        ss.company = c
        ss.idx = 0
        ss.scores = {}
        ss.locked = {}
        ss.decision = None
        ss.started_at = time.time()
        ss.done = False
        board_update(ss.team_id, name=ss.team_name, company=f"{c['emoji']} {c['name']}",
                     total=0, done=False, time_used=0)
        st.rerun()


def header(c, ch, chs):
    ss = st.session_state
    st.markdown(f"### {c['emoji']} {c['name']} — chapitre {ss.idx+1}/{len(chs)}")
    st.progress(ss.idx / (len(chs) - 1))
    st.markdown(f"<div class='scene'>📋 {ch['scene']}</div>", unsafe_allow_html=True)


def screen_epreuve(c, ch, chs):
    ss = st.session_state
    badge = "<span class='badge rose'>MISSION BONUS</span>" if ch["bonus"] else "<span class='badge'>CHAPITRE</span>"
    st.markdown(f"{badge} **{ch['titre']}** · {ch['pts']} pts", unsafe_allow_html=True)
    st.caption("💬 " + ch.get("tag", ""))
    st.markdown(f"<div class='card'>{ch['intro']}</div>", unsafe_allow_html=True)
    st.write("")
    locked = ss.locked.get(ch["key"], False)

    if not locked:
        cols = st.columns(2)
        ans = {}
        for j, (label, key, exp, unit) in enumerate(ch["champs"]):
            with cols[j % 2]:
                ans[key] = st.number_input(f"{label} ({unit})" if unit else label,
                                           key=f"{ch['key']}_{key}", step=1.0)
        c1, c2, _ = st.columns([1, 1, 2])
        if c1.button("✅ Valider le chapitre", use_container_width=True):
            good = sum(1 for (_, k, exp, _) in ch["champs"] if near(ans[k], exp))
            tot = len(ch["champs"])
            base = round(ch["pts"] * good / tot)
            ss.scores[ch["key"]] = {"pts": base, "good": good, "tot": tot, "bonus": ch["bonus"],
                                    "entered": {k: ans[k] for (_, k, _, _) in ch["champs"]}}
            ss.locked[ch["key"]] = True
            push_total()
            if good == tot:
                st.balloons()
            st.rerun()
        if c2.button("🤷 Passer (0 pt)", use_container_width=True):
            ss.scores[ch["key"]] = {"pts": 0, "good": 0, "tot": len(ch["champs"]),
                                    "bonus": ch["bonus"], "entered": {}}
            ss.locked[ch["key"]] = True
            push_total()
            st.toast(PASSER_QUIP)
            advance(chs)
            st.rerun()
    else:
        sc = ss.scores[ch["key"]]
        quip = pick_quip(ss.team_id, ch["key"], sc["good"], sc["tot"])
        line = f"**{sc['good']}/{sc['tot']}** · **+{sc['pts']} pts** — {quip}"
        (st.success if sc["good"] == sc["tot"] else st.warning if sc["good"] else st.error)(line)
        rows = "".join(
            f"<tr><td>{label}</td><td style='text-align:right'>{_g(sc['entered'].get(key))}</td>"
            f"<td style='text-align:right'><b>{exp:g}</b> {unit}</td>"
            f"<td style='text-align:center'>{'✅' if near(sc['entered'].get(key), exp) else '❌'}</td></tr>"
            for (label, key, exp, unit) in ch["champs"])
        st.markdown("<div class='card'><table style='width:100%'>"
                    "<tr style='color:#65508D;font-weight:700'><td>Indicateur</td>"
                    "<td style='text-align:right'>Ta réponse</td><td style='text-align:right'>Corrigé</td>"
                    "<td style='text-align:center'>✓</td></tr>" + rows + "</table></div>",
                    unsafe_allow_html=True)
        if st.button("➡️ Chapitre suivant", use_container_width=True):
            advance(chs)
            st.rerun()


def screen_decision(c, ch, chs):
    ss = st.session_state
    st.markdown("<span class='badge'>DÉCISION</span> **" + ch["titre"] + "**", unsafe_allow_html=True)
    st.caption("Aucun point ici — mais votre choix décidera du verdict final.")
    labels = [f"{d[0]} — {d[3]}" for d in DECISIONS]
    choice = st.radio("Votre stratégie :", labels, index=2)
    di = labels.index(choice)
    name, f_pv, f_q, _ = DECISIONS[di]
    pv, q, res = scenario_result(c, f_pv, f_q)
    delta = res - c["resultat_expl"]
    st.markdown(f"<div class='card'>Avec « <b>{name}</b> » : prix <b>{pv:.1f} €</b>, "
                f"volume <b>{q} {c['produit']}</b> → résultat d'exploitation estimé "
                f"<b>{res:.0f} €</b> ({'+' if delta>=0 else ''}{delta:.0f} € vs aujourd'hui).</div>",
                unsafe_allow_html=True)
    if st.button("✅ Valider notre stratégie", use_container_width=True):
        ss.decision = {"name": name, "pv": pv, "q": q, "res": res}
        advance(chs)
        st.rerun()


def finish():
    ss = st.session_state
    if ss.done:
        return
    ss.done = True
    ss.time_used = int(time.time() - ss.started_at)
    core, bonus = core_and_bonus()
    speed = 0
    if core >= 60 and ss.time_used <= TARGET_MIN * 60:
        speed = max(0, min(10, round(10 * (TARGET_MIN * 60 - ss.time_used) / (TARGET_MIN * 60))))
    ss.speed_bonus = speed
    board_update(ss.team_id, total=core + bonus + speed, done=True, time_used=ss.time_used)


def screen_verdict(c, ch, chs):
    ss = st.session_state
    finish()
    dec = ss.decision or {"name": "Statu quo", "pv": c["pv"], "q": c["q"], "res": c["resultat_expl"]}
    res, q = dec["res"], dec["q"]
    rentable = res > 0
    seuil_ok = q >= c["sr_q"]
    if rentable and seuil_ok:
        verdict = (f"✅ « Dossier solide. Avec la stratégie « {dec['name']} », l'atelier dégage "
                   f"**{res:.0f} €** et dépasse son seuil. **Prêt accordé !** » 🎉")
        st.balloons()
    elif rentable:
        verdict = (f"🟡 « Vous êtes rentable ({res:.0f} €) mais la marge est mince. "
                   f"**Prêt accordé sous conditions.** »")
    else:
        verdict = (f"❌ « Avec « {dec['name']} », l'atelier reste déficitaire ({res:.0f} €). "
                   f"**Prêt refusé** pour l'instant — revoyez prix et volume. »")

    st.markdown(f"## 🎬 {ch['titre']}")
    st.markdown(f"<div class='scene'>🏦 {verdict}</div>", unsafe_allow_html=True)

    core, bonus = core_and_bonus()
    total = core + bonus + ss.get("speed_bonus", 0)
    cols = st.columns(4)
    cols[0].metric("Score cœur", f"{core}/100")
    cols[1].metric("Bonus ABC", f"+{bonus}")
    cols[2].metric("Bonus rapidité", f"+{ss.get('speed_bonus',0)}")
    cols[3].metric("Note /20", f"{grade_on_20(core):.1f}")
    st.caption(f"Temps : {fmt_time(ss.get('time_used',0))} · Total compétition : **{total} pts**")

    st.markdown("### 🪪 Fiche entreprise — pour l'oral")
    st.markdown(f"""<div class='card'>
<b>{c['emoji']} {c['name']}</b> — atelier de {c['produit']} (matière : {c['matiere']})<br><br>
<b>Activité</b> : {c['q']} {c['produit']} vendus à {c['pv']:.0f} € → CA {c['ca_ht']:.0f} €<br>
<b>Résultat d'exploitation</b> : {c['resultat_expl']:.0f} € · <b>résultat de l'exercice</b> : {c['resultat_exercice']:.0f} €<br>
<b>Coût de revient unitaire</b> : {c['cout_revient_unit']:.2f} € · <b>seuil</b> : {c['sr_q']:.0f} unités ({c['sr_v']:.0f} €)<br>
<b>Sous-activité</b> : coefficient {c['coef']:.2f}, mali {c['mali']:.0f} €<br>
<b>ABC</b> : coût indirect unitaire A {c['abc_A']:.2f} € vs B {c['abc_B']:.2f} € (la petite série coûte plus cher)<br>
<b>Stratégie retenue</b> : {dec['name']} → résultat projeté {res:.0f} €
</div>""", unsafe_allow_html=True)
    st.info("💡 Capturez cette fiche : c'est votre support de présentation au jury.")
    st.markdown("**Pistes d'oral :** Pourquoi ce coût de revient ? Êtes-vous au-dessus du seuil ? "
                "Qu'a coûté la sous-activité ? Pourquoi cette stratégie ?")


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
        return
    c = ss.company
    chs = chapters(c)
    ch = chs[ss.idx]
    header(c, ch, chs)
    if ch["type"] == "epreuve":
        screen_epreuve(c, ch, chs)
    elif ch["type"] == "decision":
        screen_decision(c, ch, chs)
    else:
        screen_verdict(c, ch, chs)


if __name__ == "__main__":
    main()
